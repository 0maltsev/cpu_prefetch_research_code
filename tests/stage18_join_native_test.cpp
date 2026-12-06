#include "../tools/stage18_join_native_v1.hpp"

#include <algorithm>
#include <array>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

namespace {
using Bytes = std::vector<unsigned char>;
std::size_t checks = 0U;
void require(bool value, const char* why) {
  ++checks;
  if (!value)
    throw std::runtime_error(why);
}
auto record(const Bytes& prefix, const std::vector<std::uint64_t>& words) -> Bytes {
  auto out = prefix;
  for (auto value : words)
    for (unsigned int i = 0U; i < 8U; ++i)
      out.push_back(static_cast<unsigned char>(value >> (8U * i)));
  return out;
}
void golden() {
  const Bytes prefix{1U, 0U, 0U, 0U, 'r', 0U, 0U, 0U};
  const auto p0 =
      record(prefix, {0, 11, 5, 100, 10, 101, 12, 102, 14, 103, 16, 104, 18, 0, 15});
  auto full =
      record(prefix, {1, 77, 30, 110, 32, 111, 34, 112, 36, 0, 0, 114, 38, 0, 1});
  const auto p1 =
      record(prefix, {2, 11, 40, 120, 45, 121, 47, 122, 49, 123, 51, 124, 53, 1, 15});
  const auto q0 = record(prefix, {0, 11, 200, 15, 201, 20, 202, 22, 203, 25});
  const auto q1 = record(prefix, {1, 11, 210, 50, 211, 55, 212, 57, 213, 60});
  auto producer = p0;
  producer.insert(producer.end(), full.begin(), full.end());
  producer.insert(producer.end(), p1.begin(), p1.end());
  auto consumer = q0;
  consumer.insert(consumer.end(), q1.begin(), q1.end());
  auto expected = record(prefix, {0,  0,  11, 0, 0, 5, 10, 12, 14, 16, 18, 15,
                                  20, 22, 25, 5, 2, 4, 11, 4,  7,  5,  3,  20});
  const auto last = record(prefix, {1,  2,  11, 2, 1, 40, 45, 47, 49, 51, 53, 50,
                                    55, 57, 60, 5, 2, 4,  11, 4,  7,  5,  3,  20});
  expected.insert(expected.end(), last.begin(), last.end());
  Bytes output(400U);
  auto b = CpuPrefetchJoinBatchV1{producer.data(),
                                  producer.size(),
                                  consumer.data(),
                                  consumer.size(),
                                  prefix.data(),
                                  prefix.size(),
                                  output.data(),
                                  output.size(),
                                  0,
                                  0,
                                  0,
                                  0,
                                  0};
  require(cpu_prefetch_stage18_join_v1(&b) == 0 && b.used_producer == 3U &&
              b.used_consumer == 2U && b.written == 2U,
          "golden counts");
  require(output == expected, "golden bytes/repeating index");
  b.output_bytes = 200U;
  require(cpu_prefetch_stage18_join_v1(&b) == 0 && b.used_producer == 2U &&
              b.used_consumer == 1U && b.written == 1U,
          "output backpressure with FULL");
  b.producer = producer.data() + 256U;
  b.producer_bytes = 128U;
  b.consumer = consumer.data() + 88U;
  b.consumer_bytes = 88U;
  b.first_offered = 2U;
  b.first_accepted = 1U;
  b.output = output.data() + 200U;
  require(cpu_prefetch_stage18_join_v1(&b) == 0 && b.used_producer == 1U &&
              b.written == 1U && output == expected,
          "resume accepted ordinal");
  full[8] = 0U;
  b = {full.data(), full.size(), nullptr, 0U, prefix.data(), 8U, output.data(), 200U, 0,
       0,           0,           0,       0};
  require(cpu_prefetch_stage18_join_v1(&b) == 0 && b.used_producer == 1U &&
              b.written == 0U,
          "all FULL");
  for (const auto offset : {8U, 8U + 13U * 8U, 8U + 14U * 8U, 0U, 8U + 4U * 8U}) {
    auto bad = p0;
    bad.at(offset) = offset == 8U + 4U * 8U ? 0U : 255U;
    b = {bad.data(),
         bad.size(),
         q0.data(),
         q0.size(),
         prefix.data(),
         8U,
         output.data(),
         200U,
         0,
         0,
         0,
         0,
         0};
    require(cpu_prefetch_stage18_join_v1(&b) != 0, "malformed record accepted");
  }
  Bytes long_prefix(4104U, 0U);
  long_prefix[1] = 16U;
  std::fill(long_prefix.begin() + 4, long_prefix.begin() + 4100,
            static_cast<unsigned char>('x'));
  const auto lp = record(
      long_prefix, {0, 11, 5, 100, 10, 101, 12, 102, 14, 103, 16, 104, 18, 0, 15});
  const auto lq = record(long_prefix, {0, 11, 200, 15, 201, 20, 202, 22, 203, 25});
  Bytes lo(4296U);
  b = {lp.data(),
       lp.size(),
       lq.data(),
       lq.size(),
       long_prefix.data(),
       long_prefix.size(),
       lo.data(),
       lo.size(),
       0,
       0,
       0,
       0,
       0};
  require(cpu_prefetch_stage18_join_v1(&b) == 0 && b.written == 1U &&
              std::equal(long_prefix.begin(), long_prefix.end(), lo.begin()),
          "maximum prefix");
}
void reject() {
  const Bytes prefix{1, 0, 0, 0, 'r', 0, 0, 0};
  Bytes p(128U), c(88U), out(200U, 0x97U);
  const auto saved = out;
  const auto initial = CpuPrefetchJoinBatchV1{
      p.data(), p.size(), c.data(), c.size(), prefix.data(), 8U, out.data(), 200U, 0,
      0,        71,       72,       73};
  require(cpu_prefetch_stage18_join_v1(nullptr) != 0, "null context");
  for (const auto choice : {0U, 1U, 2U, 3U, 4U, 5U}) {
    auto b = initial;
    if (choice == 0U)
      b.producer_bytes = 129U;
    if (choice == 1U)
      b.consumer = nullptr;
    if (choice == 2U)
      b.output = const_cast<unsigned char*>(b.producer);
    if (choice == 3U)
      b.first_offered = std::numeric_limits<std::uint64_t>::max();
    if (choice == 4U)
      b.prefix_bytes = 7U;
    if (choice == 5U)
      b.output_bytes = 201U;
    require(cpu_prefetch_stage18_join_v1(&b) != 0 && b.used_producer == 71U &&
                out == saved,
            "geometry touched output/context");
  }
  const auto high = std::numeric_limits<std::uintptr_t>::max() - 7U;
  // NOLINTBEGIN(performance-no-int-to-ptr)
  auto b = initial;
  b.producer = reinterpret_cast<const unsigned char*>(high);
  require(cpu_prefetch_stage18_join_v1(&b) != 0, "wrapping producer");
  require(cpu_prefetch_stage18_join_v1(
              reinterpret_cast<CpuPrefetchJoinBatchV1*>(high)) != 0,
          "wrapping context");
  // NOLINTEND(performance-no-int-to-ptr)
  require(cpu_prefetch_stage18_join_abi_v1(0U) == sizeof(CpuPrefetchJoinBatchV1) &&
              cpu_prefetch_stage18_join_abi_v1(13U) ==
                  offsetof(CpuPrefetchJoinBatchV1, written),
          "ABI");
}

void full_batch() {
  const Bytes prefix{1, 0, 0, 0, 'r', 0, 0, 0};
  Bytes p, c;
  std::uint64_t accepted = 0U;
  for (std::uint64_t i = 0U; i < 8192U; ++i) {
    const bool full = i % 5U == 0U;
    const auto pr = record(prefix, {i, i % 13U, 5, 100, 10, 101, 12, 102, 14,
                                    full ? 0U : 103U, full ? 0U : 16U, 104, 18,
                                    full ? 0U : accepted, full ? 1U : 15U});
    p.insert(p.end(), pr.begin(), pr.end());
    if (!full) {
      const auto cr =
          record(prefix, {accepted, i % 13U, 200, 15, 201, 20, 202, 22, 203, 25});
      c.insert(c.end(), cr.begin(), cr.end());
      ++accepted;
    }
  }
  Bytes out(std::size_t{4096} * 200U + 2U, 0x97U);
  std::uint64_t pi = 0U, ci = 0U;
  while (pi < 8192U) {
    auto b = CpuPrefetchJoinBatchV1{p.data() + pi * 128U,
                                    p.size() - pi * 128U,
                                    c.data() + ci * 88U,
                                    c.size() - ci * 88U,
                                    prefix.data(),
                                    8U,
                                    out.data() + 1U,
                                    std::size_t{4096} * 200U,
                                    pi,
                                    ci,
                                    0,
                                    0,
                                    0};
    require(cpu_prefetch_stage18_join_v1(&b) == 0 && b.used_producer > 0U &&
                b.used_consumer == b.written,
            "full batch progress");
    pi += b.used_producer;
    ci += b.used_consumer;
    require(out.front() == 0x97U && out.back() == 0x97U, "full batch guards");
  }
  require(ci == accepted, "full batch accepted count");
}
} // namespace
int main() {
  try {
    golden();
    full_batch();
    reject();
    std::cout << "native joined reconstruction: PASS (" << checks << " checks)\n";
    return 0;
  } catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
  }
}
