#include "stage18_join_native_v1.hpp"

#include <array>
#include <bit>
#include <cstring>
#include <limits>
#include <utility>

namespace {
constexpr auto maximum_bytes = std::size_t{4} * 1024U * 1024U;
auto range(const void* p, std::size_t n) noexcept -> bool {
  return n == 0U || (p != nullptr && n <= std::numeric_limits<std::uintptr_t>::max() -
                                              reinterpret_cast<std::uintptr_t>(p));
}
auto overlap(const void* a, std::size_t an, const void* b, std::size_t bn) noexcept
    -> bool {
  if (an == 0U || bn == 0U)
    return false;
  const auto x = reinterpret_cast<std::uintptr_t>(a),
             y = reinterpret_cast<std::uintptr_t>(b);
  return x < y + bn && y < x + an;
}
auto load(const unsigned char* p) noexcept -> std::uint64_t {
  if constexpr (std::endian::native == std::endian::little) {
    std::uint64_t value;
    std::memcpy(&value, p, 8U);
    return value;
  } else {
    std::uint64_t value = 0U;
    for (unsigned int i = 0U; i < 8U; ++i)
      value |= static_cast<std::uint64_t>(p[i]) << (8U * i);
    return value;
  }
}
void store(unsigned char* p, std::uint64_t value) noexcept {
  if constexpr (std::endian::native == std::endian::little)
    std::memcpy(p, &value, 8U);
  else
    for (unsigned int i = 0U; i < 8U; ++i)
      p[i] = static_cast<unsigned char>(value >> (8U * i));
}
} // namespace

extern "C" std::size_t cpu_prefetch_stage18_join_abi_v1(std::size_t field) noexcept {
  constexpr std::array offsets{sizeof(CpuPrefetchJoinBatchV1),
                               offsetof(CpuPrefetchJoinBatchV1, producer),
                               offsetof(CpuPrefetchJoinBatchV1, producer_bytes),
                               offsetof(CpuPrefetchJoinBatchV1, consumer),
                               offsetof(CpuPrefetchJoinBatchV1, consumer_bytes),
                               offsetof(CpuPrefetchJoinBatchV1, prefix),
                               offsetof(CpuPrefetchJoinBatchV1, prefix_bytes),
                               offsetof(CpuPrefetchJoinBatchV1, output),
                               offsetof(CpuPrefetchJoinBatchV1, output_bytes),
                               offsetof(CpuPrefetchJoinBatchV1, first_offered),
                               offsetof(CpuPrefetchJoinBatchV1, first_accepted),
                               offsetof(CpuPrefetchJoinBatchV1, used_producer),
                               offsetof(CpuPrefetchJoinBatchV1, used_consumer),
                               offsetof(CpuPrefetchJoinBatchV1, written)};
  return field < offsets.size() ? offsets[field]
                                : std::numeric_limits<std::size_t>::max();
}

// Bounded cold merge only. Accessible live buffers are the caller's duty.
// Geometry errors touch nothing; record errors may leave provisional output.
extern "C" int cpu_prefetch_stage18_join_v1(CpuPrefetchJoinBatchV1* b) noexcept {
  if (!range(b, sizeof(*b)) ||
      reinterpret_cast<std::uintptr_t>(b) % alignof(CpuPrefetchJoinBatchV1) != 0U)
    return 1;
  if (b->prefix_bytes < 8U || b->prefix_bytes > 4104U || b->prefix_bytes % 8U != 0U ||
      b->producer_bytes > maximum_bytes || b->consumer_bytes > maximum_bytes ||
      b->output_bytes > maximum_bytes)
    return 1;
  const auto pw = b->prefix_bytes + 120U, cw = b->prefix_bytes + 80U,
             jw = b->prefix_bytes + 192U;
  if (b->producer_bytes % pw != 0U || b->consumer_bytes % cw != 0U ||
      b->output_bytes % jw != 0U)
    return 1;
  const auto pn = b->producer_bytes / pw, cn = b->consumer_bytes / cw,
             on = b->output_bytes / jw;
  if (pn > 8192U || cn > 8192U || on > 4096U ||
      b->first_offered > std::numeric_limits<std::uint64_t>::max() - pn ||
      b->first_accepted > std::numeric_limits<std::uint64_t>::max() - cn)
    return 1;
  if (!range(b->producer, b->producer_bytes) ||
      !range(b->consumer, b->consumer_bytes) || !range(b->prefix, b->prefix_bytes) ||
      !range(b->output, b->output_bytes))
    return 1;
  for (const auto& input : std::array<std::pair<const void*, std::size_t>, 3>{
           {{b->producer, b->producer_bytes},
            {b->consumer, b->consumer_bytes},
            {b->prefix, b->prefix_bytes}}})
    if (overlap(input.first, input.second, b, sizeof(*b)) ||
        overlap(input.first, input.second, b->output, b->output_bytes))
      return 1;
  if (overlap(b, sizeof(*b), b->output, b->output_bytes))
    return 1;
  const auto length = static_cast<std::uint32_t>(b->prefix[0]) |
                      static_cast<std::uint32_t>(b->prefix[1]) << 8U |
                      static_cast<std::uint32_t>(b->prefix[2]) << 16U |
                      static_cast<std::uint32_t>(b->prefix[3]) << 24U;
  if (length == 0U || length > 4096U ||
      ((std::size_t{4} + length + 7U) & ~std::size_t{7}) != b->prefix_bytes)
    return 1;
  for (std::size_t i = std::size_t{4} + length; i < b->prefix_bytes; ++i)
    if (b->prefix[i] != 0U)
      return 1;
  b->used_producer = b->used_consumer = b->written = 0U;
  while (b->used_producer < pn) {
    const auto* pr = b->producer + b->used_producer * pw;
    if (std::memcmp(pr, b->prefix, b->prefix_bytes) != 0)
      return 2;
    const auto* p = pr + b->prefix_bytes;
    const auto logical = b->first_offered + b->used_producer;
    const auto accepted = b->first_accepted + b->used_consumer;
    if (load(p) != logical)
      return 2;
    const auto flags = load(p + std::size_t{14} * 8U);
    if (flags == 1U) {
      if (load(p + std::size_t{9} * 8U) != 0U || load(p + std::size_t{10} * 8U) != 0U ||
          load(p + std::size_t{13} * 8U) != 0U)
        return 2;
      ++b->used_producer;
      continue;
    }
    if (flags != 15U)
      return 2;
    if (b->used_consumer == cn || b->written == on)
      break;
    const auto* cr = b->consumer + b->used_consumer * cw;
    if (std::memcmp(cr, b->prefix, b->prefix_bytes) != 0)
      return 2;
    const auto* q = cr + b->prefix_bytes;
    if (load(p + std::size_t{13} * 8U) != accepted || load(q) != accepted ||
        load(p + 8U) != load(q + 8U))
      return 2;
    std::array<std::uint64_t, 24> values{accepted,
                                         logical,
                                         load(p + 8U),
                                         logical,
                                         accepted,
                                         load(p + std::size_t{2} * 8U),
                                         load(p + std::size_t{4} * 8U),
                                         load(p + std::size_t{6} * 8U),
                                         load(p + std::size_t{8} * 8U),
                                         load(p + std::size_t{10} * 8U),
                                         load(p + std::size_t{12} * 8U),
                                         load(q + std::size_t{3} * 8U),
                                         load(q + std::size_t{5} * 8U),
                                         load(q + std::size_t{7} * 8U),
                                         load(q + std::size_t{9} * 8U),
                                         0U,
                                         0U,
                                         0U,
                                         0U,
                                         0U,
                                         0U,
                                         0U,
                                         0U,
                                         0U};
    constexpr std::array<std::array<std::size_t, 2>, 9> differences{{{6U, 5U},
                                                                     {7U, 6U},
                                                                     {10U, 8U},
                                                                     {9U, 5U},
                                                                     {12U, 9U},
                                                                     {13U, 11U},
                                                                     {14U, 12U},
                                                                     {14U, 13U},
                                                                     {14U, 5U}}};
    for (std::size_t i = 0U; i < differences.size(); ++i) {
      const auto a = values[differences[i][0]], z = values[differences[i][1]];
      if (a < z)
        return 2;
      values[15U + i] = a - z;
    }
    auto* out = b->output + b->written * jw;
    std::memcpy(out, b->prefix, b->prefix_bytes);
    for (std::size_t i = 0U; i < values.size(); ++i)
      store(out + b->prefix_bytes + i * 8U, values[i]);
    ++b->used_producer;
    ++b->used_consumer;
    ++b->written;
  }
  return 0;
}
