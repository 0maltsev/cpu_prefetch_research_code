#include "../tools/stage18_reference_join_v1.hpp"

#include <algorithm>
#include <array>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

namespace {
using Bytes = std::vector<unsigned char>;
using Producer = std::array<std::uint64_t, 15U>;
using Consumer = std::array<std::uint64_t, 10U>;
using Batch = CpuPrefetchReferenceJoinBatchV1;
std::size_t checks = 0U;
constexpr Producer kP0{0, 11, 5, 100, 10, 101, 12, 102, 14, 103, 16, 104, 18, 0, 15};
constexpr Producer kFull{1, 77, 30, 110, 32, 111, 34, 112, 36, 0, 0, 114, 38, 0, 1};
constexpr Producer kP1{2, 11, 40, 120, 45, 121, 47, 122, 49, 123, 51, 124, 53, 1, 15};
constexpr Consumer kQ0{0, 11, 200, 15, 201, 20, 202, 22, 203, 25};
constexpr Consumer kQ1{1, 11, 210, 50, 211, 55, 212, 57, 213, 60};
void require(bool ok, const char* message) {
  ++checks;
  if (!ok)
    throw std::runtime_error(message);
}
template <std::size_t N>
auto row(const Bytes& prefix, const std::array<std::uint64_t, N>& fields) -> Bytes {
  Bytes result = prefix;
  for (const auto value : fields)
    for (unsigned shift = 0U; shift < 64U; shift += 8U)
      result.push_back(static_cast<unsigned char>((value >> shift) & 255U));
  return result;
}
void append(Bytes& to, const Bytes& from) {
  to.insert(to.end(), from.begin(), from.end());
}
struct Buffers final {
  Bytes prefix{1, 0, 0, 0, 'r', 0, 0, 0};
  Bytes producer{row(prefix, kP0)}, consumer{row(prefix, kQ0)};
  Bytes output = Bytes(402U, 0x97U);
  auto batch() -> Batch {
    return {producer.data(),
            producer.size(),
            consumer.data(),
            consumer.size(),
            prefix.data(),
            prefix.size(),
            output.data() + 1U,
            400U,
            0U,
            0U,
            71U,
            72U,
            73U};
  }
};
void identities_and_golden() {
  require(cpu_prefetch_stage18_reference_join_marker_v1() ==
              kStage18ReferenceJoinMarkerV1,
          "reference image marker");
  require(cpu_prefetch_stage18_reference_join_abi_v1(0U) == sizeof(Batch) &&
              cpu_prefetch_stage18_reference_join_abi_v1(13U) ==
                  offsetof(Batch, written) &&
              cpu_prefetch_stage18_reference_join_abi_v1(99U) ==
                  std::numeric_limits<std::size_t>::max(),
          "reference ABI offsets/version bound");
  Buffers f;
  append(f.producer, row(f.prefix, kFull));
  append(f.producer, row(f.prefix, kP1));
  append(f.consumer, row(f.prefix, kQ1));
  const std::array<std::uint64_t, 24U> first{0,  0,  11, 0,  0,  5,  10, 12,
                                             14, 16, 18, 15, 20, 22, 25, 5,
                                             2,  4,  11, 4,  7,  5,  3,  20};
  const std::array<std::uint64_t, 24U> last{1,  2,  11, 2,  1,  40, 45, 47,
                                            49, 51, 53, 50, 55, 57, 60, 5,
                                            2,  4,  11, 4,  7,  5,  3,  20};
  auto expected = row(f.prefix, first);
  append(expected, row(f.prefix, last));
  auto b = f.batch();
  require(cpu_prefetch_stage18_reference_join_v1(&b) == 0 && b.used_producer == 3U &&
              b.used_consumer == 2U && b.written == 2U,
          "reference golden offered/accepted progress");
  require(Bytes(f.output.begin() + 1, f.output.end() - 1) == expected &&
              f.output.front() == 0x97U && f.output.back() == 0x97U,
          "24-word goldens with repeating record index and unaligned guarded output");
  b = f.batch();
  b.consumer_bytes = 88U;
  b.output_bytes = 200U;
  require(cpu_prefetch_stage18_reference_join_v1(&b) == 0 && b.used_producer == 2U &&
              b.used_consumer == 1U && b.written == 1U,
          "consumer/output credit preserves intervening FULL rows");
  b.producer += 256U;
  b.producer_bytes = 128U;
  b.consumer += 88U;
  b.consumer_bytes = 88U;
  b.output += 200U;
  b.first_offered = 2U;
  b.first_accepted = 1U;
  require(cpu_prefetch_stage18_reference_join_v1(&b) == 0 && b.written == 1U &&
              Bytes(f.output.begin() + 1, f.output.end() - 1) == expected,
          "reference resumes offered/accepted ordinals independently");
}
void full_and_bounds() {
  Buffers f;
  f.producer.clear();
  f.consumer.clear();
  for (std::size_t i = 0U; i < 8192U; ++i) {
    auto full = kFull;
    full[0U] = i;
    append(f.producer, row(f.prefix, full));
  }
  auto b = f.batch();
  b.output = nullptr;
  b.output_bytes = 0U;
  require(cpu_prefetch_stage18_reference_join_v1(&b) == 0 && b.used_producer == 8192U &&
              b.used_consumer == 0U && b.written == 0U,
          "maximum FULL-only block needs no consumer/output storage");
  b.producer = nullptr;
  b.producer_bytes = 0U;
  require(cpu_prefetch_stage18_reference_join_v1(&b) == 0 && b.used_producer == 0U &&
              b.written == 0U,
          "empty ABI batch");
  Bytes long_prefix(4104U, 0U);
  long_prefix[1U] = 16U;
  std::fill(long_prefix.begin() + 4, long_prefix.begin() + 4100,
            static_cast<unsigned char>('x'));
  f.prefix = long_prefix;
  f.producer = row(f.prefix, kP0);
  f.consumer = row(f.prefix, kQ0);
  f.output.resize(4298U, 0x97U);
  b = f.batch();
  b.output_bytes = 4296U;
  require(cpu_prefetch_stage18_reference_join_v1(&b) == 0 && b.written == 1U,
          "4096-byte run identity");
}
void malformed_rows() {
  for (unsigned choice = 0U; choice < 12U; ++choice) {
    Buffers f;
    auto p = kP0;
    auto c = kQ0;
    if (choice == 0U)
      p[0U] = 1U;
    if (choice == 1U)
      p[13U] = 1U;
    if (choice == 2U)
      c[0U] = 1U;
    if (choice == 3U)
      c[1U] = 12U;
    if (choice == 4U)
      p[14U] = 255U;
    if (choice == 5U)
      p[4U] = p[2U] - 1U;
    if (choice == 6U)
      c[5U] = p[10U] - 1U;
    if (choice >= 7U && choice <= 9U) {
      p = kFull;
      p[0U] = 0U;
      p[9U] = p[10U] = p[13U] = 0U;
      p[choice == 7U ? 9U : choice == 8U ? 10U : 13U] = 1U;
    }
    f.producer = row(f.prefix, p);
    f.consumer = row(f.prefix, c);
    if (choice == 10U)
      f.producer[7U] = 1U;
    if (choice == 11U)
      f.consumer[4U] = 's';
    const auto saved = f.output;
    auto b = f.batch();
    require(cpu_prefetch_stage18_reference_join_v1(&b) != 0 && b.used_producer == 71U &&
                b.used_consumer == 72U && b.written == 73U && f.output == saved,
            "malformed primary must not publish bytes or progress");
  }
  Buffers f;
  append(f.producer, row(f.prefix, kFull));
  append(f.producer, row(f.prefix, kP1));
  auto wrong = kQ1;
  wrong[1U] = 12U;
  append(f.consumer, row(f.prefix, wrong));
  const auto saved = f.output;
  auto b = f.batch();
  require(cpu_prefetch_stage18_reference_join_v1(&b) != 0 && f.output == saved,
          "late consumer failure cannot leave a partially written batch");
}
void uint64_edges() {
  Buffers f;
  constexpr auto maximum = std::numeric_limits<std::uint64_t>::max();
  auto p = kP0;
  auto c = kQ0;
  p[0U] = p[13U] = c[0U] = maximum - 1U;
  for (const auto i : {2U, 4U, 6U, 8U, 10U})
    p[i] = 0U;
  p[12U] = maximum;
  for (const auto i : {3U, 5U, 7U, 9U})
    c[i] = maximum;
  f.producer = row(f.prefix, p);
  f.consumer = row(f.prefix, c);
  auto b = f.batch();
  b.first_offered = b.first_accepted = maximum - 1U;
  b.output_bytes = 200U;
  require(cpu_prefetch_stage18_reference_join_v1(&b) == 0 && b.used_producer == 1U &&
              b.used_consumer == 1U && b.written == 1U,
          "valid terminal uint64 counter increments do not wrap");
  const std::array<std::uint64_t, 24U> expected{
      maximum - 1U, maximum - 1U, 11U,     maximum - 1U, maximum - 1U, 0U,
      0U,           0U,           0U,      0U,           maximum,      maximum,
      maximum,      maximum,      maximum, 0U,           0U,           maximum,
      0U,           maximum,      0U,      0U,           0U,           maximum};
  require(Bytes(f.output.begin() + 1, f.output.begin() + 201) ==
              row(f.prefix, expected),
          "uint64 maximum observations and deltas remain exact");
}
void geometry() {
  require(cpu_prefetch_stage18_reference_join_v1(nullptr) != 0, "null batch");
  for (unsigned choice = 0U; choice < 10U; ++choice) {
    Buffers f;
    auto b = f.batch();
    const auto saved = f.output;
    if (choice == 0U)
      b.prefix_bytes = 7U;
    if (choice == 1U)
      b.producer_bytes = 129U;
    if (choice == 2U)
      b.consumer_bytes = 89U;
    if (choice == 3U)
      b.output_bytes = 201U;
    if (choice == 4U)
      b.consumer = nullptr;
    if (choice == 5U)
      b.output = const_cast<unsigned char*>(b.producer);
    if (choice == 6U)
      b.first_offered = std::numeric_limits<std::uint64_t>::max();
    if (choice == 7U)
      b.first_accepted = std::numeric_limits<std::uint64_t>::max();
    if (choice == 8U)
      b.producer_bytes = std::size_t{4U} * 1024U * 1024U + 1U;
    if (choice == 9U) {
      f.producer.resize(std::size_t{8193U} * 128U);
      b.producer = f.producer.data();
      b.producer_bytes = f.producer.size();
    }
    require(cpu_prefetch_stage18_reference_join_v1(&b) != 0 && f.output == saved &&
                b.written == 73U,
            "geometry/overflow must reject before touching output/progress");
  }
  Buffers f;
  auto b = f.batch();
  const auto high = std::numeric_limits<std::uintptr_t>::max() - 7U;
  // NOLINTBEGIN(performance-no-int-to-ptr)
  b.producer = reinterpret_cast<const unsigned char*>(high);
  require(cpu_prefetch_stage18_reference_join_v1(&b) != 0, "wrapping producer range");
  require(cpu_prefetch_stage18_reference_join_v1(reinterpret_cast<Batch*>(high)) != 0,
          "wrapping batch range");
  // NOLINTEND(performance-no-int-to-ptr)
}
} // namespace

auto main() -> int {
  try {
    identities_and_golden();
    full_and_bounds();
    malformed_rows();
    uint64_edges();
    geometry();
    std::cout << "independent reference joined reconstruction: PASS (" << checks
              << " checks)\n";
    return 0;
  } catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
  }
}
