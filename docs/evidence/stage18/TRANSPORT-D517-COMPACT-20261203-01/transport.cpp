#include "cpu_prefetch/timing/clock.hpp"
#include "cpu_prefetch/timing/cross_core_exchange.hpp"

#include <algorithm>
#include <array>
#include <barrier>
#include <cerrno>
#include <cstdint>
#include <fcntl.h>
#include <iostream>
#include <limits>
#include <sched.h>
#include <stdexcept>
#include <thread>
#include <unistd.h>
#include <vector>

namespace timing = cpu_prefetch::timing;
constexpr std::size_t count = 100000;

bool pin(int cpu) {
  cpu_set_t mask;
  CPU_ZERO(&mask);
  CPU_SET(cpu, &mask);
  return sched_setaffinity(0, sizeof(mask), &mask) == 0 && sched_getcpu() == cpu;
}

void report(const std::vector<timing::CrossCoreExchangeSample>& samples) {
  auto lower = std::numeric_limits<std::int64_t>::min();
  auto upper = std::numeric_limits<std::int64_t>::max();
  std::size_t causal = 0;
  for (const auto& s : samples) {
    lower = std::max(lower, static_cast<std::int64_t>(s.response_send) -
                                static_cast<std::int64_t>(s.response_receive));
    upper = std::min(upper, static_cast<std::int64_t>(s.request_receive) -
                                static_cast<std::int64_t>(s.request_send));
    causal += s.request_receive < s.request_send ? 1U : 0U;
    causal += s.response_receive < s.response_send ? 1U : 0U;
  }
  std::cout << "{\"count\":" << samples.size() << ",\"lower_ns\":" << lower
            << ",\"upper_ns\":" << upper << ",\"width_ns\":" << upper - lower
            << ",\"causal_regressions\":" << causal << '}';
}

int main(int argc, char** argv) {
  if (argc != 2) return 2;
  static_assert(sizeof(timing::CrossCoreExchangeSample) == 32);
  std::array<std::vector<timing::CrossCoreExchangeSample>, 2> samples{
      std::vector<timing::CrossCoreExchangeSample>(count),
      std::vector<timing::CrossCoreExchangeSample>(count)};
  timing::CrossCoreExchangeChannel forward, reverse;
  std::barrier ready(2);
  std::array<bool, 2> valid{true, true};
  std::array<bool, 2> pinned{false, false};
  constexpr timing::CrossCoreExchangeTimeoutPolicy policy{
      .fast_spin_iterations = timing::kCrossCoreExchangeMaximumSpinIterations,
      .max_wait_ticks = 1000000000, .active_wait = true};
  auto worker = [&](std::size_t side, int cpu) {
    pinned[side] = pin(cpu);
    ready.arrive_and_wait();
    if (!pinned[side]) return;
    const auto now = [&] {
      const auto reading = timing::read_monotonic_raw_absolute();
      valid[side] = valid[side] && reading.status == timing::ClockReadStatus::ok;
      return reading.absolute_nanoseconds;
    };
    for (std::size_t direction = 0; direction < 2; ++direction) {
      auto& channel = direction == 0 ? forward : reverse;
      for (std::size_t index = 0; index < count; ++index) {
        const auto sequence = static_cast<std::uint64_t>(index + 1);
        if (side == direction) {
          const auto sample = timing::initiate_cross_core_round_trip(channel, sequence, now, policy);
          if (!sample || !valid[side]) { valid[side] = false; return; }
          samples[direction][index] = *sample;
        } else if (!timing::respond_to_cross_core_round_trip(channel, sequence, now, policy) || !valid[side]) {
          valid[side] = false; return;
        }
      }
    }
  };
  std::thread producer(worker, 0, 0);
  std::thread consumer(worker, 1, 8);
  producer.join(); consumer.join();
  if (!pinned[0] || !pinned[1] || !valid[0] || !valid[1]) return 3;
  const int fd = open(argv[1], O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC, 0600);
  if (fd < 0) return 4;
  for (const auto& direction : samples) {
    const auto* cursor = reinterpret_cast<const char*>(direction.data());
    auto remaining = direction.size() * sizeof(direction.front());
    while (remaining > 0) {
      const auto written = write(fd, cursor, remaining);
      if (written < 0 && errno == EINTR) continue;
      if (written <= 0) { close(fd); return 5; }
      cursor += written;
      remaining -= static_cast<std::size_t>(written);
    }
  }
  if (fsync(fd) != 0 || close(fd) != 0) return 6;
  std::cout << "{\"diagnostic_only\":true,\"qualification_authority\":false,\"forward\":";
  report(samples[0]); std::cout << ",\"reverse\":"; report(samples[1]);
  std::cout << "}\n";
}
