#include <cstddef>
#include <cstdint>
#include <limits>

// Independent cold inverse: gather zigzag byte lanes directly into running
// column sums, then restore the record's clock pairs. No existing inverse,
// predictor or zigzag source/function is linked or called by this image.
namespace {
auto word(const unsigned char* p) noexcept -> std::uint64_t {
  std::uint64_t out = 0U;
  for (unsigned int i = 0U; i != 8U; ++i)
    out += static_cast<std::uint64_t>(p[i]) << (i * 8U);
  return out;
}
void bytes(unsigned char* p, std::uint64_t value) noexcept {
  for (unsigned int i = 0U; i != 8U; ++i)
    p[i] = static_cast<unsigned char>(value >> (i * 8U));
}
} // namespace

// Fixed C ABI order; the public Python wrapper makes worker/origin keyword-only.
// NOLINTBEGIN(bugprone-easily-swappable-parameters)
extern "C" int cpu_prefetch_stage18_reference_decode_v1(
    const unsigned char* encoded, unsigned char* raw, std::size_t size,
    std::size_t row_bytes, std::uint32_t worker, std::uint64_t origin) noexcept {
  constexpr auto limit = std::size_t{4} * 1024U * 1024U;
  if (worker > 1U || row_bytes == 0U || row_bytes % 8U != 0U || row_bytes > limit ||
      size > limit || size % row_bytes != 0U || size / row_bytes > 8192U)
    return 1;
  const auto payload_words = worker == 0U ? std::size_t{15} : std::size_t{10};
  if (row_bytes / 8U < payload_words)
    return 1;
  if (size == 0U)
    return 0;
  const auto a = reinterpret_cast<std::uintptr_t>(encoded);
  const auto b = reinterpret_cast<std::uintptr_t>(raw);
  const auto maximum = std::numeric_limits<std::uintptr_t>::max();
  if (encoded == nullptr || raw == nullptr || size > maximum - a ||
      size > maximum - b || (a < b + size && b < a + size))
    return 1;
  const auto rows = size / row_bytes;
  for (std::size_t column = 0U; column < row_bytes / 8U; ++column) {
    std::uint64_t sum = 0U;
    const auto start = column * rows * 8U;
    for (std::size_t row = 0U; row < rows; ++row) {
      std::uint64_t zigzag = 0U;
      for (unsigned int lane = 0U; lane < 8U; ++lane)
        zigzag += static_cast<std::uint64_t>(encoded[start + lane * rows + row])
                  << (lane * 8U);
      // Even codes are positive magnitudes; odd codes complement the half.
      // Unsigned sums restore modulo-2**64 deltas, including arbitrary words.
      sum += zigzag % 2U == 0U ? zigzag / 2U : ~(zigzag / 2U);
      bytes(raw + row * row_bytes + column * 8U, sum);
    }
  }
  const auto prefix_bytes = row_bytes - payload_words * 8U;
  const auto first_pair = worker == 0U ? std::size_t{3} : std::size_t{2};
  const auto pair_count = worker == 0U ? std::size_t{5} : std::size_t{4};
  for (std::size_t row = 0U; row < rows; ++row) {
    auto* record = raw + row * row_bytes + prefix_bytes;
    const auto first_clock = word(record + first_pair * 8U);
    for (std::size_t pair = 0U; pair < pair_count; ++pair) {
      auto* field = record + (first_pair + 2U * pair) * 8U;
      const auto clock = pair == 0U ? first_clock : word(field) + first_clock;
      // 1000 is the archive's clock-pair unit conversion, not a hardware rate.
      const auto elapsed = word(field + 8U) ^ (UINT64_C(1000) * (clock - origin));
      bytes(field, clock);
      bytes(field + 8U, elapsed);
    }
  }
  return 0;
}
// NOLINTEND(bugprone-easily-swappable-parameters)
