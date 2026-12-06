#include "stage18_reference_join_v1.hpp"

#include <algorithm>
#include <array>
#include <cstring>
#include <limits>
#include <type_traits>

namespace {
using Batch = CpuPrefetchReferenceJoinBatchV1;
constexpr std::size_t kBlockBytes = std::size_t{4U} * 1024U * 1024U;
constexpr std::size_t kRows = 8192U;
constexpr std::uint64_t kFull = 1U, kAccepted = 15U;
struct Range final {
  std::uintptr_t begin, end;
};
auto range(const void* pointer, std::size_t bytes, Range& out) noexcept -> bool {
  const auto address = reinterpret_cast<std::uintptr_t>(pointer);
  if ((bytes != 0U && address == 0U) ||
      bytes > std::numeric_limits<std::uintptr_t>::max() - address)
    return false;
  out = {address, address + bytes};
  return true;
}
auto overlap(Range a, Range b) noexcept -> bool {
  return a.begin < a.end && b.begin < b.end && a.begin < b.end && b.begin < a.end;
}
auto word(const unsigned char* bytes) noexcept -> std::uint64_t {
  std::uint64_t result = 0U;
  for (std::size_t i = 0U; i < 8U; ++i)
    result |= static_cast<std::uint64_t>(bytes[i]) << (8U * i);
  return result;
}
void encode(unsigned char* bytes, std::uint64_t value) noexcept {
  for (std::size_t i = 0U; i < 8U; ++i)
    bytes[i] = static_cast<unsigned char>((value >> (8U * i)) & 255U);
}
auto prefix_valid(const Batch& b) noexcept -> bool {
  std::uint64_t length = 0U;
  for (std::size_t i = 0U; i < 4U; ++i)
    length |= static_cast<std::uint64_t>(b.prefix[i]) << (8U * i);
  if (length == 0U || length > 4096U ||
      ((length + 4U + 7U) & ~UINT64_C(7)) != b.prefix_bytes)
    return false;
  for (auto i = static_cast<std::size_t>(length) + 4U; i < b.prefix_bytes; ++i)
    if (b.prefix[i] != 0U)
      return false;
  return true;
}
// This table describes the canonical joined format, not a row-loop shared with
// the native implementation. Columns 0..14 are identities/clock observations;
// columns 15..23 are independently checked unsigned elapsed-time expressions.
struct JoinFields final {
  const unsigned char* producer;
  const unsigned char* consumer;
  std::uint64_t accepted;
};
auto joined(JoinFields input, std::array<std::uint64_t, 24U>& result) noexcept -> bool {
  const auto p = [&](std::size_t column) { return word(input.producer + column * 8U); };
  const auto c = [&](std::size_t column) { return word(input.consumer + column * 8U); };
  const auto accepted = input.accepted;
  if (p(13U) != accepted || c(0U) != accepted || p(1U) != c(1U))
    return false;
  result = {accepted, p(0U),  p(1U),  p(0U), accepted, p(2U), p(4U), p(6U),
            p(8U),    p(10U), p(12U), c(3U), c(5U),    c(7U), c(9U), 0U,
            0U,       0U,     0U,     0U,    0U,       0U,    0U,    0U};
  constexpr std::array<std::array<std::size_t, 2U>, 9U> elapsed{{{{6U, 5U}},
                                                                 {{7U, 6U}},
                                                                 {{10U, 8U}},
                                                                 {{9U, 5U}},
                                                                 {{12U, 9U}},
                                                                 {{13U, 11U}},
                                                                 {{14U, 12U}},
                                                                 {{14U, 13U}},
                                                                 {{14U, 5U}}}};
  for (std::size_t i = 0U; i < elapsed.size(); ++i) {
    const auto later = result[elapsed[i][0U]], earlier = result[elapsed[i][1U]];
    if (later < earlier)
      return false;
    result[15U + i] = later - earlier;
  }
  return true;
}
} // namespace

extern "C" auto cpu_prefetch_stage18_reference_join_marker_v1() noexcept
    -> std::uint64_t {
  return kStage18ReferenceJoinMarkerV1;
}
extern "C" auto cpu_prefetch_stage18_reference_join_abi_v1(std::size_t field) noexcept
    -> std::size_t {
  static_assert(std::is_standard_layout_v<Batch> &&
                std::is_trivially_copyable_v<Batch>);
  constexpr std::array<std::size_t, 14U> layout{sizeof(Batch),
                                                offsetof(Batch, producer),
                                                offsetof(Batch, producer_bytes),
                                                offsetof(Batch, consumer),
                                                offsetof(Batch, consumer_bytes),
                                                offsetof(Batch, prefix),
                                                offsetof(Batch, prefix_bytes),
                                                offsetof(Batch, output),
                                                offsetof(Batch, output_bytes),
                                                offsetof(Batch, first_offered),
                                                offsetof(Batch, first_accepted),
                                                offsetof(Batch, used_producer),
                                                offsetof(Batch, used_consumer),
                                                offsetof(Batch, written)};
  return field < layout.size() ? layout[field]
                               : std::numeric_limits<std::size_t>::max();
}
extern "C" auto cpu_prefetch_stage18_reference_join_v1(Batch* b) noexcept -> int {
  Range context{}, producers{}, consumers{}, prefix{}, output{};
  if (!b || !range(b, sizeof(Batch), context) || context.begin % alignof(Batch) != 0U)
    return 1;
  if (b->prefix_bytes < 8U || b->prefix_bytes > 4104U || b->prefix_bytes % 8U != 0U ||
      b->producer_bytes > kBlockBytes || b->consumer_bytes > kBlockBytes ||
      b->output_bytes > kBlockBytes ||
      !range(b->producer, b->producer_bytes, producers) ||
      !range(b->consumer, b->consumer_bytes, consumers) ||
      !range(b->prefix, b->prefix_bytes, prefix) ||
      !range(b->output, b->output_bytes, output) || overlap(context, producers) ||
      overlap(context, consumers) || overlap(context, prefix) ||
      overlap(context, output) || overlap(output, producers) ||
      overlap(output, consumers) || overlap(output, prefix))
    return 1;
  const auto pw = b->prefix_bytes + 15U * sizeof(std::uint64_t);
  const auto cw = b->prefix_bytes + 10U * sizeof(std::uint64_t);
  const auto jw = b->prefix_bytes + 24U * sizeof(std::uint64_t);
  if (b->producer_bytes % pw != 0U || b->consumer_bytes % cw != 0U ||
      b->output_bytes % jw != 0U || b->producer_bytes / pw > kRows ||
      b->consumer_bytes / cw > kRows || !prefix_valid(*b))
    return 1;
  const auto producer_rows = b->producer_bytes / pw;
  const auto consumer_rows = b->consumer_bytes / cw;
  if (producer_rows > std::numeric_limits<std::uint64_t>::max() - b->first_offered ||
      consumer_rows > std::numeric_limits<std::uint64_t>::max() - b->first_accepted)
    return 1;

  // Pass one indexes accepted producer positions. FULL rows are observations in
  // the offered stream, never consumer identities. Record indices may repeat.
  std::array<std::uint16_t, kRows> positions{};
  std::size_t count = 0U;
  for (std::size_t row = 0U; row < producer_rows; ++row) {
    const auto* start = b->producer + row * pw;
    const auto* fields = start + b->prefix_bytes;
    if (std::memcmp(start, b->prefix, b->prefix_bytes) != 0 ||
        word(fields) != b->first_offered + row)
      return 2;
    const auto flags = word(fields + 14U * sizeof(std::uint64_t));
    if (flags == kFull) {
      if (word(fields + 9U * sizeof(std::uint64_t)) != 0U ||
          word(fields + 10U * sizeof(std::uint64_t)) != 0U ||
          word(fields + 13U * sizeof(std::uint64_t)) != 0U)
        return 2;
    } else if (flags == kAccepted) {
      if (count >= std::numeric_limits<std::uint64_t>::max() - b->first_accepted ||
          word(fields + 13U * sizeof(std::uint64_t)) != b->first_accepted + count)
        return 2;
      positions[count++] = static_cast<std::uint16_t>(row);
    } else {
      return 2;
    }
  }
  const auto selected = std::min({count, consumer_rows, b->output_bytes / jw});
  // Validate the selected consumer range before touching output/progress. This
  // keeps failures transactional without allocating a joined-row array.
  std::array<std::uint64_t, 24U> columns{};
  for (std::size_t i = 0U; i < selected; ++i) {
    const auto* consumer = b->consumer + i * cw;
    if (std::memcmp(consumer, b->prefix, b->prefix_bytes) != 0 ||
        !joined({b->producer + positions[i] * pw + b->prefix_bytes,
                 consumer + b->prefix_bytes, b->first_accepted + i},
                columns))
      return 2;
  }
  for (std::size_t i = 0U; i < selected; ++i) {
    static_cast<void>(
        joined({b->producer + positions[i] * pw + b->prefix_bytes,
                b->consumer + i * cw + b->prefix_bytes, b->first_accepted + i},
               columns));
    auto* destination = b->output + i * jw;
    std::memcpy(destination, b->prefix, b->prefix_bytes);
    for (std::size_t column = 0U; column < columns.size(); ++column)
      encode(destination + b->prefix_bytes + column * 8U, columns[column]);
  }
  b->used_producer = selected == count ? producer_rows : positions[selected];
  b->used_consumer = b->written = selected;
  return 0;
}
