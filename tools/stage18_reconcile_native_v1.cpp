#include "stage18_reconcile_native_v1.hpp"
#include <array>
#include <bit>
#include <cstring>
#include <limits>
#include <utility>

namespace {
using U = std::uint64_t;
constexpr U max = std::numeric_limits<U>::max();
auto range(const void* p, std::size_t n) noexcept -> bool {
  return n == 0U || (p && n <= std::numeric_limits<std::uintptr_t>::max() -
                                   reinterpret_cast<std::uintptr_t>(p));
}
auto overlap(const void* a, std::size_t an, const void* b, std::size_t bn) noexcept
    -> bool {
  if (!an || !bn)
    return false;
  const auto x = reinterpret_cast<std::uintptr_t>(a),
             y = reinterpret_cast<std::uintptr_t>(b);
  return x < y + bn && y < x + an;
}
auto word(const unsigned char* p) noexcept -> U {
  U v{};
  if constexpr (std::endian::native == std::endian::little)
    std::memcpy(&v, p, 8U);
  else
    for (std::size_t i = 0U; i < 8U; ++i)
      v |= static_cast<U>(p[i]) << (8U * i);
  return v;
}
auto clock(const unsigned char* p, std::size_t i,
           const CpuPrefetchRawBatchV1& context) noexcept -> bool {
  const auto origin = context.origin_ns;
  const auto absolute = word(p + i * 8U), relative = word(p + (i + 1U) * 8U);
  return absolute >= origin && absolute - origin <= max / 1000U &&
         (absolute - origin) * 1000U == relative;
}
auto native_word(const U* p, std::size_t i) noexcept -> U {
  U v{};
  std::memcpy(&v, p + i, 8U);
  return v;
}
struct Payload final {
  U index, value;
};
auto mix(U state, Payload payload) noexcept -> U {
  auto v = (state + UINT64_C(0x9e3779b97f4a7c15)) ^ payload.index;
  v = (v ^ (v >> 30U)) * UINT64_C(0xbf58476d1ce4e5b9);
  v ^= payload.value;
  v = (v ^ (v >> 27U)) * UINT64_C(0x94d049bb133111eb);
  return v ^ (v >> 31U);
}
} // namespace
extern "C" auto cpu_prefetch_stage18_reconcile_marker_v1() noexcept -> U {
  return UINT64_C(0x5331385241575631);
}
extern "C" auto cpu_prefetch_stage18_reconcile_abi_v1(std::size_t n) noexcept
    -> std::size_t {
  constexpr std::array offsets{sizeof(CpuPrefetchRawBatchV1),
                               offsetof(CpuPrefetchRawBatchV1, join),
                               offsetof(CpuPrefetchRawBatchV1, schedule),
                               offsetof(CpuPrefetchRawBatchV1, schedule_count),
                               offsetof(CpuPrefetchRawBatchV1, order),
                               offsetof(CpuPrefetchRawBatchV1, payloads),
                               offsetof(CpuPrefetchRawBatchV1, record_count),
                               offsetof(CpuPrefetchRawBatchV1, origin_ns),
                               offsetof(CpuPrefetchRawBatchV1, start),
                               offsetof(CpuPrefetchRawBatchV1, duration),
                               offsetof(CpuPrefetchRawBatchV1, drain),
                               offsetof(CpuPrefetchRawBatchV1, source_origin),
                               offsetof(CpuPrefetchRawBatchV1, previous_producer),
                               offsetof(CpuPrefetchRawBatchV1, previous_consumer),
                               offsetof(CpuPrefetchRawBatchV1, previous_due),
                               offsetof(CpuPrefetchRawBatchV1, full_count),
                               offsetof(CpuPrefetchRawBatchV1, checksum),
                               offsetof(CpuPrefetchRawBatchV1, latencies),
                               offsetof(CpuPrefetchRawBatchV1, latency_bytes),
                               offsetof(CpuPrefetchRawBatchV1, measurement)};
  return n < offsets.size() ? offsets[n] : std::numeric_limits<std::size_t>::max();
}
// Bounded cold reconciliation. Buffers must be live and accessible to the caller.
// Any output remains provisional until successful return and complete Python
// original-stream/footer/hash/epoch/candidate verification. No I/O or allocation.
extern "C" auto cpu_prefetch_stage18_reconcile_v1(CpuPrefetchRawBatchV1* b) noexcept
    -> int {
  if (!range(b, sizeof(*b)) ||
      reinterpret_cast<std::uintptr_t>(b) % alignof(CpuPrefetchRawBatchV1) != 0U)
    return 1;
  auto& j = b->join;
  if (b->schedule_count > std::numeric_limits<std::size_t>::max() / 8U ||
      b->record_count == 0U ||
      b->record_count > std::numeric_limits<std::size_t>::max() / 8U ||
      b->measurement > 1U || b->duration == 0U || b->start > max - b->duration ||
      b->source_origin > max - b->duration || b->start + b->duration >= b->drain ||
      j.first_offered > b->schedule_count || j.first_accepted > j.first_offered ||
      b->full_count != j.first_offered - j.first_accepted ||
      b->latency_bytes > std::size_t{4096U} * 8U)
    return 1;
  const std::array<std::pair<const void*, std::size_t>, 6> inputs{
      {{j.producer, j.producer_bytes},
       {j.consumer, j.consumer_bytes},
       {j.prefix, j.prefix_bytes},
       {b->schedule, b->schedule_count * 8U},
       {b->order, b->record_count * 8U},
       {b->payloads, b->record_count * 8U}}};
  if (!range(j.output, j.output_bytes) || !range(b->latencies, b->latency_bytes) ||
      overlap(j.output, j.output_bytes, b->latencies, b->latency_bytes) ||
      overlap(b, sizeof(*b), j.output, j.output_bytes) ||
      overlap(b, sizeof(*b), b->latencies, b->latency_bytes))
    return 1;
  for (const auto& [p, n] : inputs)
    if (!range(p, n) || overlap(p, n, j.output, j.output_bytes) ||
        overlap(p, n, b->latencies, b->latency_bytes) || overlap(p, n, b, sizeof(*b)))
      return 1;
  if (j.prefix_bytes < 8U || j.prefix_bytes > 4104U || j.prefix_bytes % 8U ||
      j.producer_bytes % (j.prefix_bytes + 120U) ||
      j.consumer_bytes % (j.prefix_bytes + 80U) ||
      j.output_bytes % (j.prefix_bytes + 192U))
    return 1;
  const auto pn = j.producer_bytes / (j.prefix_bytes + 120U),
             cn = j.consumer_bytes / (j.prefix_bytes + 80U),
             on = j.output_bytes / (j.prefix_bytes + 192U);
  if (pn > b->schedule_count - j.first_offered ||
      cn > b->schedule_count - j.first_accepted ||
      (b->measurement && b->latency_bytes / 8U < on))
    return 1;
  const int status = cpu_prefetch_stage18_join_v1(&j);
  if (status != 0)
    return status;
  auto pp = b->previous_producer, pc = b->previous_consumer,
       due_before = b->previous_due, full = b->full_count, checksum = b->checksum;
  if (pp < b->start || pc < b->start || due_before < b->start || pp >= b->drain ||
      pc >= b->drain || due_before >= b->start + b->duration)
    return 2;
  std::size_t accepted = 0U;
  for (std::size_t i = 0U; i < j.used_producer; ++i) {
    const auto* p = j.producer + i * (j.prefix_bytes + 120U) + j.prefix_bytes;
    const auto logical = j.first_offered + i,
               source = native_word(b->schedule, static_cast<std::size_t>(logical));
    if (source < b->source_origin || source - b->source_origin >= b->duration)
      return 2;
    const auto due = b->start + (source - b->source_origin), index = word(p + 8U);
    if (due < due_before || index >= b->record_count ||
        index != native_word(b->order,
                             static_cast<std::size_t>(logical % b->record_count)) ||
        word(p + 16U) != due)
      return 2;
    due_before = due;
    for (auto offset : std::array<std::size_t, 4>{3U, 5U, 7U, 11U})
      if (!clock(p, offset, *b))
        return 2;
    const auto p4 = word(p + std::size_t{4U} * 8U), p6 = word(p + std::size_t{6U} * 8U),
               p8 = word(p + std::size_t{8U} * 8U),
               p12 = word(p + std::size_t{12U} * 8U);
    if (!(due <= p4 && pp <= p4 && p4 <= p6 && p6 <= p8 && p8 <= p12 && p12 < b->drain))
      return 2;
    pp = p12;
    if (word(p + std::size_t{14U} * 8U) == 1U) {
      ++full;
      continue;
    }
    if (accepted >= j.used_consumer || !clock(p, 9U, *b))
      return 2;
    const auto publication = word(p + std::size_t{10U} * 8U);
    if (!(p8 <= publication && publication <= p12))
      return 2;
    const auto* q = j.consumer + accepted * (j.prefix_bytes + 80U) + j.prefix_bytes;
    for (auto offset : std::array<std::size_t, 4>{2U, 4U, 6U, 8U})
      if (!clock(q, offset, *b))
        return 2;
    const auto q3 = word(q + std::size_t{3U} * 8U), q5 = word(q + std::size_t{5U} * 8U),
               q7 = word(q + std::size_t{7U} * 8U), q9 = word(q + std::size_t{9U} * 8U);
    if (!(pc <= q3 && q3 <= q5 && q5 <= q7 && q7 <= q9 && q9 < b->drain &&
          publication <= q5))
      return 2;
    pc = q9;
    checksum = mix(checksum,
                   {index, native_word(b->payloads, static_cast<std::size_t>(index))});
    if (b->measurement) {
      const auto latency = q9 - due;
      std::memcpy(b->latencies + accepted * 8U, &latency, 8U);
    }
    ++accepted;
  }
  if (accepted != j.used_consumer || accepted != j.written)
    return 2;
  b->previous_producer = pp;
  b->previous_consumer = pc;
  b->previous_due = due_before;
  b->full_count = full;
  b->checksum = checksum;
  return 0;
}
