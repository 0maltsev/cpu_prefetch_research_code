#include <bit>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <limits>

namespace {
auto load(const unsigned char* data) noexcept -> std::uint64_t {
  if constexpr (std::endian::native == std::endian::little) {
    std::uint64_t value;
    std::memcpy(&value, data, 8U);
    return value;
  } else {
    std::uint64_t value = 0U;
    for (unsigned int lane = 0U; lane < 8U; ++lane)
      value |= static_cast<std::uint64_t>(data[lane]) << (8U * lane);
    return value;
  }
}
void store(unsigned char* data, std::uint64_t value) noexcept {
  if constexpr (std::endian::native == std::endian::little) {
    std::memcpy(data, &value, 8U);
  } else {
    for (unsigned int lane = 0U; lane < 8U; ++lane)
      data[lane] = static_cast<unsigned char>(value >> (8U * lane));
  }
}
} // namespace

// Cold-only unsigned bijection and byte planes. The caller owns accessible,
// disjoint live buffers; integer range checks cannot establish their lifetime.
extern "C" int cpu_prefetch_stage18_zigzag_byteplanes_v1(
    const unsigned char* input, unsigned char* output, std::size_t size,
    std::size_t row_bytes, std::uint32_t inverse) noexcept {
  constexpr auto limit = std::size_t{4} * 1024U * 1024U;
  if (row_bytes == 0U || row_bytes % 8U != 0U || row_bytes > limit || size > limit ||
      size % row_bytes != 0U || size / row_bytes > 8192U || inverse > 1U)
    return 1;
  if (size == 0U)
    return 0;
  const auto a = reinterpret_cast<std::uintptr_t>(input);
  const auto b = reinterpret_cast<std::uintptr_t>(output);
  const auto maximum = std::numeric_limits<std::uintptr_t>::max();
  if (input == nullptr || output == nullptr || size > maximum - a ||
      size > maximum - b || (a < b + size && b < a + size))
    return 1;
  const auto rows = size / row_bytes;
  for (std::size_t column = 0U; column < row_bytes / 8U; ++column) {
    const auto base = column * rows * 8U;
    for (std::size_t row = 0U; row < rows; ++row) {
      if (inverse == 0U) {
        const auto value = load(input + base + row * 8U);
        const auto mapped = (value << 1U) ^ (std::uint64_t{0} - (value >> 63U));
        for (std::size_t lane = 0U; lane < 8U; ++lane)
          output[base + lane * rows + row] =
              static_cast<unsigned char>(mapped >> (8U * lane));
      } else {
        std::uint64_t value = 0U;
        for (std::size_t lane = 0U; lane < 8U; ++lane)
          value |= static_cast<std::uint64_t>(input[base + lane * rows + row])
                   << (8U * lane);
        const auto mapped = (value >> 1U) ^ (std::uint64_t{0} - (value & 1U));
        store(output + base + row * 8U, mapped);
      }
    }
  }
  return 0;
}
