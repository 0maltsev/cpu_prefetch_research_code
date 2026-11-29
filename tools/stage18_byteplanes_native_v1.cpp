#include <cstddef>
#include <cstdint>
#include <limits>

// Cold-only byte permutation after column/moddelta. One group is a column of
// rows little-endian uint64 words. No data interpretation, allocation or I/O.
// Accessible, disjoint live buffers are the caller's responsibility.
extern "C" int cpu_prefetch_stage18_byteplanes_v1(const unsigned char* input,
                                                  unsigned char* output,
                                                  std::size_t size,
                                                  std::size_t row_bytes,
                                                  std::uint32_t inverse) noexcept {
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
    for (std::size_t lane = 0U; lane < 8U; ++lane) {
      for (std::size_t row = 0U; row < rows; ++row) {
        const auto word_offset = base + row * 8U + lane;
        const auto plane_offset = base + lane * rows + row;
        if (inverse == 0U)
          output[plane_offset] = input[word_offset];
        else
          output[word_offset] = input[plane_offset];
      }
    }
  }
  return 0;
}
