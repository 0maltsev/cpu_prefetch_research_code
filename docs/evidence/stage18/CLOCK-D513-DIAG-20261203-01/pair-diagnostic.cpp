#include "cpu_prefetch/qualification/q15_clock_pair_qualification.hpp"

#include "cpu_prefetch/platform/owner_mapping.hpp"
#include "cpu_prefetch/timing/clock.hpp"
#include "cpu_prefetch/timing/cross_core_exchange.hpp"

#include <chrono>
#include <sys/resource.h>
#include <sstream>
#include <iostream>
#include <array>
#include <thread>
#include <vector>

namespace cpu_prefetch::qualification {
std::array<std::string, 2> diagnostic_reports;
std::array<std::vector<std::uint64_t>, 2> diagnostic_window_starts;
namespace detail {

ClockCaptureParticipant::ClockCaptureParticipant(ClockCapturePhases& phases) noexcept
    : phases_(phases) {}

ClockCaptureParticipant::~ClockCaptureParticipant() {
  if (!prepared_) {
    phases_.preparation.arrive_and_drop();
  }
  if (!sampled_) {
    phases_.sampling.arrive_and_drop();
  }
}

void ClockCaptureParticipant::preparation_complete() {
  phases_.preparation.arrive_and_wait();
  prepared_ = true;
}

void ClockCaptureParticipant::sampling_complete() {
  phases_.sampling.arrive_and_wait();
  sampled_ = true;
}

auto relative_exchange_picoseconds(
    const std::optional<timing::CrossCoreExchangeSample>& sample,
    timing::ClockOrigin origin) noexcept
    -> std::optional<timing::CrossCoreExchangeSample> {
  if (!sample.has_value()) {
    return std::nullopt;
  }
  const auto request_send = timing::relative_clock_sample(origin, sample->request_send);
  const auto request_receive =
      timing::relative_clock_sample(origin, sample->request_receive);
  const auto response_send =
      timing::relative_clock_sample(origin, sample->response_send);
  const auto response_receive =
      timing::relative_clock_sample(origin, sample->response_receive);
  if (request_send.status != timing::ClockReadStatus::ok ||
      request_receive.status != timing::ClockReadStatus::ok ||
      response_send.status != timing::ClockReadStatus::ok ||
      response_receive.status != timing::ClockReadStatus::ok) {
    return std::nullopt;
  }
  return timing::CrossCoreExchangeSample{request_send.sample.relative_picoseconds,
                                         request_receive.sample.relative_picoseconds,
                                         response_send.sample.relative_picoseconds,
                                         response_receive.sample.relative_picoseconds};
}

void ClockDirectionCapture::record_exchange(
    const std::optional<timing::CrossCoreExchangeSample>& sample,
    timing::ClockOrigin origin, std::size_t window) {
  const auto converted = relative_exchange_picoseconds(sample, origin);
  if (!converted.has_value()) {
    valid = false;
    return;
  }
  exchanges[window].push_back(*converted);
}

auto ClockDirectionCapture::windows() const
    -> std::vector<timing::CrossCoreWindowInput> {
  std::vector<timing::CrossCoreWindowInput> result;
  result.reserve(starts.size());
  for (std::size_t window = 0U; window < starts.size(); ++window) {
    result.push_back(timing::CrossCoreWindowInput{starts[window], exchanges[window]});
  }
  return result;
}

auto evaluate_captured_clock_pair(const ClockDirectionCapture& producer_to_consumer,
                                  const ClockDirectionCapture& consumer_to_producer,
                                  bool producer_responses_complete,
                                  bool consumer_responses_complete)
    -> std::optional<timing::CrossCorePairEvidence> {
  if (!producer_to_consumer.valid || !consumer_to_producer.valid ||
      !producer_responses_complete || !consumer_responses_complete) {
    return std::nullopt;
  }
  diagnostic_window_starts[0] = producer_to_consumer.starts;
  diagnostic_window_starts[1] = consumer_to_producer.starts;
  const auto producer_windows = producer_to_consumer.windows();
  const auto consumer_windows = consumer_to_producer.windows();
  return timing::evaluate_cross_core_pair({producer_windows, consumer_windows});
}

}

namespace {

struct PerCoreCapture final {
  bool pinned;
  std::optional<timing::PerCoreQualificationEvidence> evidence;
};

// Pair authorization belongs to the caller. Preserve the clock qualification's
// affinity/actual-CPU checks without importing the probe's legacy CPU domain or
// adding the owner's unrelated thread-ID/fault acceptance requirements.
[[nodiscard]] auto affinity_matches(const platform::OwnerThreadObservation& observed,
                                    std::uint32_t cpu) noexcept -> bool {
  return observed.affinity.zero_return() && observed.affinity_cpu_count == 1 &&
         observed.requested_cpu_in_affinity &&
         observed.current_cpu.nonnegative_return() &&
         observed.current_cpu.return_value == static_cast<std::int64_t>(cpu);
}

[[nodiscard]] auto capture_per_core(std::uint32_t cpu,
                                    const ClockPairQualificationCounts& counts,
                                    detail::ClockCapturePhases& phases)
    -> PerCoreCapture {
  detail::ClockCaptureParticipant participant(phases);
  platform::LinuxOwnerMemoryOperations operations;
  const auto bound = operations.bind_current_thread(cpu);
  if (!bound.zero_return()) {
    return {false, std::nullopt};
  }
  const auto before = operations.observe_current_thread(cpu);
  if (!affinity_matches(before, cpu)) {
    return {true, std::nullopt};
  }

  std::size_t call_failures = 0U;
  std::size_t invalid_timespecs = 0U;
  for (std::size_t index = 0U; index < counts.prime_read_count; ++index) {
    if (timing::read_monotonic_raw_absolute().status != timing::ClockReadStatus::ok) {
      ++call_failures;
    }
  }

  const auto origin = timing::MonotonicRawClock::capture_origin();
  if (origin.status != timing::ClockReadStatus::ok) {
    return {true, std::nullopt};
  }
  timing::MonotonicRawClock clock({origin.absolute_nanoseconds});
  // Value-initialized (not reserve()+push_back()) so every page is really
  // written -- and so really faulted in -- before the timed loop starts,
  // rather than lazily on each element's first touch during it; a real
  // stand run found ~57,000 minor page faults during this loop, the same
  // order of magnitude as first-touching this vector's ~19,500 pages.
  std::vector<std::uint64_t> timestamps(counts.delta_count + 1U, 0U);
  participant.preparation_complete();
  rusage usage_before{};
  rusage usage_after{};
  const int usage_before_status = getrusage(RUSAGE_THREAD, &usage_before);
  for (std::size_t index = 0U; index <= counts.delta_count; ++index) {
    const auto reading = clock.read();
    switch (reading.status) {
    case timing::ClockReadStatus::ok:
      timestamps[index] = reading.sample.relative_picoseconds;
      break;
    case timing::ClockReadStatus::call_failed:
      ++call_failures;
      timestamps[index] = index == 0U ? 0U : timestamps[index - 1U];
      break;
    default:
      ++invalid_timespecs;
      timestamps[index] = index == 0U ? 0U : timestamps[index - 1U];
      break;
    }
  }

  const int usage_after_status = getrusage(RUSAGE_THREAD, &usage_after);
  participant.sampling_complete();
  std::ostringstream diagnostic;
  diagnostic << "{\"cpu\":" << cpu
             << ",\"diagnostic_only\":true,\"qualification_authority\":false"
             << ",\"rusage_before_status\":" << usage_before_status
             << ",\"rusage_after_status\":" << usage_after_status
             << ",\"minor_faults\":" << usage_after.ru_minflt - usage_before.ru_minflt
             << ",\"major_faults\":" << usage_after.ru_majflt - usage_before.ru_majflt
             << ",\"voluntary_switches\":" << usage_after.ru_nvcsw - usage_before.ru_nvcsw
             << ",\"involuntary_switches\":" << usage_after.ru_nivcsw - usage_before.ru_nivcsw
             << ",\"sampling_span_picoseconds\":" << timestamps.back() - timestamps.front()
             << ",\"first_large_gaps\":[";
  std::size_t large_count = 0;
  for (std::size_t gap_index = 1; gap_index < timestamps.size(); ++gap_index) {
    const auto gap = timestamps[gap_index] - timestamps[gap_index - 1];
    if (gap > 10'000'000) {
      if (large_count < 32) {
        if (large_count != 0) diagnostic << ',';
        diagnostic << "{\"index\":" << gap_index << ",\"gap_picoseconds\":" << gap
                   << ",\"page_offset\":" << (reinterpret_cast<std::uintptr_t>(timestamps.data() + gap_index) % 4096)
                   << ",\"relative_picoseconds\":" << timestamps[gap_index] << '}';
      }
      ++large_count;
    }
  }
  diagnostic << "],\"gaps_above_10us\":" << large_count << '}';
  diagnostic_reports[cpu] = diagnostic.str();
  const auto after = operations.observe_current_thread(cpu);
  const bool affinity_held = affinity_matches(after, cpu);

  const timing::PerCoreQualificationInput input{
      timestamps,        counts.prime_read_count, call_failures,
      invalid_timespecs, affinity_held,           true,
      affinity_held,     affinity_held,
  };
  return {true, timing::evaluate_per_core_qualification(input)};
}

[[nodiscard]] auto now_absolute_nanoseconds(bool& valid) -> std::uint64_t {
  const auto reading = timing::read_monotonic_raw_absolute();
  valid = valid && reading.status == timing::ClockReadStatus::ok;
  return reading.status == timing::ClockReadStatus::ok ? reading.absolute_nanoseconds
                                                       : 0U;
}

// One direction's windows: the initiator side of `channel`, paired with a
// concurrent run_direction_responder call on the other thread, coordinated
// only via the channel's atomics.
[[nodiscard]] auto run_direction_initiator(timing::CrossCoreExchangeChannel& channel,
                                           const ClockPairQualificationCounts& counts,
                                           timing::ClockOrigin origin)
    -> detail::ClockDirectionCapture {
  detail::ClockDirectionCapture capture{
      std::vector<std::uint64_t>(counts.window_count),
      std::vector<std::vector<timing::CrossCoreExchangeSample>>(counts.window_count)};
  bool clock_valid = true;
  const auto now = [&] { return now_absolute_nanoseconds(clock_valid); };
  const auto phase_start = now();
  if (!clock_valid) {
    capture.valid = false;
    return capture;
  }
  const auto spacing =
      counts.window_count > 1U
          ? counts.minimum_window_start_span_nanoseconds / (counts.window_count - 1U)
          : 0U;
  std::uint64_t sequence = 0U;
  for (std::size_t window = 0U; window < counts.window_count; ++window) {
    const auto target = phase_start + static_cast<std::uint64_t>(window) * spacing;
    while (true) {
      const auto observed = now();
      if (!clock_valid) {
        capture.valid = false;
        return capture;
      }
      if (observed >= target) {
        break;
      }
      std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
    capture.starts[window] = now();
    if (!clock_valid) {
      capture.valid = false;
      return capture;
    }
    capture.exchanges[window].reserve(counts.exchanges_per_window);
    for (std::size_t index = 0U; index < counts.exchanges_per_window; ++index) {
      ++sequence;
      // max_wait_ticks = the real span this same counts value paces windows
      // over: the initiator itself can legitimately be asleep, mid-pacing,
      // for close to that long between window starts, and the responder
      // side (below) must survive waiting through exactly that real gap
      // without desynchronizing -- see CrossCoreExchangeSlot::wait_for.
      const auto sample = timing::initiate_cross_core_round_trip(
          channel, sequence, now,
          timing::CrossCoreExchangeTimeoutPolicy{
              timing::kCrossCoreExchangeMaximumSpinIterations,
              counts.minimum_window_start_span_nanoseconds});
      capture.record_exchange(sample, origin, window);
      if (!capture.valid || !clock_valid) {
        capture.valid = false;
        return capture;
      }
    }
  }
  capture.valid = capture.valid && clock_valid;
  return capture;
}

[[nodiscard]] auto run_direction_responder(timing::CrossCoreExchangeChannel& channel,
                                           const ClockPairQualificationCounts& counts)
    -> bool {
  bool clock_valid = true;
  const auto now = [&] { return now_absolute_nanoseconds(clock_valid); };
  const auto total = counts.window_count * counts.exchanges_per_window;
  for (std::uint64_t sequence = 1U; sequence <= total; ++sequence) {
    // See the matching comment in run_direction_initiator: this side has no
    // pacing schedule of its own, so it must be able to wait out the
    // initiator's real inter-window sleeps too.
    const bool responded = timing::respond_to_cross_core_round_trip(
        channel, sequence, now,
        timing::CrossCoreExchangeTimeoutPolicy{
            timing::kCrossCoreExchangeMaximumSpinIterations,
            counts.minimum_window_start_span_nanoseconds});
    if (!responded || !clock_valid) {
      return false;
    }
  }
  return true;
}

} // namespace

auto run_clock_pair_qualification(runner::WorkerPair pair,
                                  const ClockPairQualificationCounts& counts)
    -> ClockPairQualificationResult {
  ClockPairQualificationResult result{};

  std::optional<PerCoreCapture> producer_capture;
  std::optional<PerCoreCapture> consumer_capture;
  detail::ClockCapturePhases per_core_phases;
  std::atomic<bool> per_core_start{false};
  std::thread producer_per_core([&] {
    while (!per_core_start.load(std::memory_order_acquire)) {
      std::this_thread::yield();
    }
    try {
      producer_capture = capture_per_core(pair.producer_cpu, counts, per_core_phases);
    } catch (...) {
      producer_capture = PerCoreCapture{false, std::nullopt};
    }
  });
  std::thread consumer_per_core([&] {
    while (!per_core_start.load(std::memory_order_acquire)) {
      std::this_thread::yield();
    }
    try {
      consumer_capture = capture_per_core(pair.consumer_cpu, counts, per_core_phases);
    } catch (...) {
      consumer_capture = PerCoreCapture{false, std::nullopt};
    }
  });
  per_core_start.store(true, std::memory_order_release);
  producer_per_core.join();
  consumer_per_core.join();

  result.producer_pinned = producer_capture.has_value() && producer_capture->pinned;
  result.consumer_pinned = consumer_capture.has_value() && consumer_capture->pinned;
  result.producer_per_core =
      producer_capture.has_value() ? producer_capture->evidence : std::nullopt;
  result.consumer_per_core =
      consumer_capture.has_value() ? consumer_capture->evidence : std::nullopt;
  if (!result.producer_pinned || !result.consumer_pinned ||
      !result.producer_per_core.has_value() || !result.consumer_per_core.has_value()) {
    result.complete = false;
    result.passes = false;
    return result;
  }

  const auto cross_core_origin = timing::MonotonicRawClock::capture_origin();
  if (cross_core_origin.status != timing::ClockReadStatus::ok) {
    return result;
  }
  const timing::ClockOrigin exchange_origin{cross_core_origin.absolute_nanoseconds};
  timing::CrossCoreExchangeChannel producer_to_consumer_channel;
  timing::CrossCoreExchangeChannel consumer_to_producer_channel;
  std::optional<detail::ClockDirectionCapture> producer_to_consumer_capture;
  std::optional<detail::ClockDirectionCapture> consumer_to_producer_capture;
  bool producer_responses_complete = false;
  bool consumer_responses_complete = false;
  std::atomic<bool> cross_core_start{false};

  std::thread producer_side([&] {
    while (!cross_core_start.load(std::memory_order_acquire)) {
      std::this_thread::yield();
    }
    platform::LinuxOwnerMemoryOperations operations;
    if (!operations.bind_current_thread(pair.producer_cpu).zero_return()) {
      return;
    }
    producer_to_consumer_capture =
        run_direction_initiator(producer_to_consumer_channel, counts, exchange_origin);
    if (!producer_to_consumer_capture->valid) {
      return;
    }
    producer_responses_complete =
        run_direction_responder(consumer_to_producer_channel, counts);
  });
  std::thread consumer_side([&] {
    while (!cross_core_start.load(std::memory_order_acquire)) {
      std::this_thread::yield();
    }
    platform::LinuxOwnerMemoryOperations operations;
    if (!operations.bind_current_thread(pair.consumer_cpu).zero_return()) {
      return;
    }
    consumer_responses_complete =
        run_direction_responder(producer_to_consumer_channel, counts);
    if (!consumer_responses_complete) {
      return;
    }
    consumer_to_producer_capture =
        run_direction_initiator(consumer_to_producer_channel, counts, exchange_origin);
  });
  cross_core_start.store(true, std::memory_order_release);
  producer_side.join();
  consumer_side.join();

  if (!producer_to_consumer_capture.has_value() ||
      !consumer_to_producer_capture.has_value()) {
    result.complete = false;
    result.passes = false;
    return result;
  }
  result.cross_core = detail::evaluate_captured_clock_pair(
      *producer_to_consumer_capture, *consumer_to_producer_capture,
      producer_responses_complete, consumer_responses_complete);
  result.complete = result.producer_per_core.has_value() &&
                    result.consumer_per_core.has_value() &&
                    result.cross_core.has_value();
  result.passes = result.complete && result.producer_per_core->passes &&
                  result.consumer_per_core->passes && result.cross_core->passes;
  return result;
}

} // namespace cpu_prefetch::qualification

void direction_report(const cpu_prefetch::timing::CrossCoreDirectionEvidence& direction, std::size_t side) {
  const auto& starts = cpu_prefetch::qualification::diagnostic_window_starts[side];
  std::cout << "{\"passes\":" << direction.passes
            << ",\"actual_window_span_ns\":" << starts.back() - starts.front()
            << ",\"span_passes\":" << direction.window_span_passes
            << ",\"interval_limits_pass\":" << direction.interval_limits_pass
            << ",\"midpoint_drift_passes\":" << direction.midpoint_drift_passes
            << ",\"midpoint_range_twice_picoseconds\":" << direction.midpoint_range_twice_picoseconds
            << ",\"causal_regressions\":" << direction.causal_regressions
            << ",\"windows\":[";
  bool first = true;
  for (const auto& window : direction.windows) {
    if (!first) std::cout << ',';
    first = false;
    std::cout << "{\"lower_ps\":" << window.lower_picoseconds
              << ",\"upper_ps\":" << window.upper_picoseconds
              << ",\"width_ps\":" << window.width_picoseconds
              << ",\"midpoint_twice_ps\":" << window.midpoint_twice_picoseconds
              << ",\"nonempty\":" << window.interval_nonempty
              << ",\"bounds_pass\":" << window.bounds_pass
              << ",\"width_pass\":" << window.width_pass << '}';
  }
  std::cout << "]}";
}
int main() {
  using namespace cpu_prefetch::qualification;
  const auto result = run_clock_pair_qualification({0, 1}, kAcceptedClockPairQualificationCounts);
  std::cout << "{\"diagnostic_only\":true,\"qualification_authority\":false,\"complete\":" << result.complete
            << ",\"per_core\":[" << diagnostic_reports[0] << ',' << diagnostic_reports[1] << ']';
  if (result.cross_core) {
    std::cout << ",\"forward\":";
    direction_report(result.cross_core->producer_to_consumer, 0);
    std::cout << ",\"reverse\":";
    direction_report(result.cross_core->consumer_to_producer, 1);
  }
  std::cout << "}\n";
  return result.complete ? 0 : 1;
}
