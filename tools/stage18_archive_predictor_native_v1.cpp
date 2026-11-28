#include <array>
#include <bit>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <limits>

namespace {
constexpr auto maximum_bytes = std::size_t{4} * 1024U * 1024U;
constexpr std::size_t maximum_rows = 8192U;

auto geometry(std::size_t size, std::size_t width) noexcept -> bool {
  return width != 0U && width % 8U == 0U && width <= maximum_bytes &&
         size <= maximum_bytes && size % width == 0U && size / width <= maximum_rows;
}

auto range(const void* pointer, std::size_t size) noexcept -> bool {
  return pointer != nullptr && size <= std::numeric_limits<std::uintptr_t>::max() -
                                           reinterpret_cast<std::uintptr_t>(pointer);
}

auto overlap(const void* first, std::size_t first_size, const void* second,
             std::size_t second_size) noexcept -> bool {
  const auto a = reinterpret_cast<std::uintptr_t>(first);
  const auto b = reinterpret_cast<std::uintptr_t>(second);
  return a < b + second_size && b < a + first_size;
}

auto buffers(const void* input, void* output, std::size_t size) noexcept -> bool {
  return range(input, size) && range(output, size) &&
         !overlap(input, size, output, size);
}

auto load(const unsigned char* data) noexcept -> std::uint64_t {
  if constexpr (std::endian::native == std::endian::little) {
    std::uint64_t value;
    std::memcpy(&value, data, 8U);
    return value;
  } else {
    std::uint64_t value = 0U;
    for (unsigned int i = 0U; i < 8U; ++i)
      value |= static_cast<std::uint64_t>(data[i]) << (8U * i);
    return value;
  }
}

void store(unsigned char* data, std::uint64_t value) noexcept {
  if constexpr (std::endian::native == std::endian::little) {
    std::memcpy(data, &value, 8U);
  } else {
    for (unsigned int i = 0U; i < 8U; ++i)
      data[i] = static_cast<unsigned char>(value >> (8U * i));
  }
}
} // namespace

// Cold column/moddelta forward. Same input geometry as the unchanged D252
// inverse linked into this isolated image. Reject before touching buffers.
extern "C" int cpu_prefetch_stage18_columns_forward_v1(const unsigned char* input,
                                                       unsigned char* output,
                                                       std::size_t size,
                                                       std::size_t row_bytes) noexcept {
  if (!geometry(size, row_bytes))
    return 1;
  if (size == 0U)
    return 0;
  if (!buffers(input, output, size))
    return 1;
  const auto rows = size / row_bytes;
  for (std::size_t column = 0U; column < row_bytes / 8U; ++column) {
    std::uint64_t previous = 0U;
    for (std::size_t row = 0U; row < rows; ++row) {
      const auto current = load(input + row * row_bytes + column * 8U);
      store(output + (column * rows + row) * 8U, current - previous);
      previous = current;
    }
  }
  return 0;
}

// Worker: 0 producer, 1 consumer. Direction: 0 forward, 1 inverse.
// origin is separate aligned host-uint64 metadata, inferred by forward and
// supplied to inverse. Input/output and metadata must be accessible, disjoint
// live objects. Integer checks cannot establish accessibility/lifetime.
// Arbitrary inconsistent clocks and FULL sentinels remain exactly reversible.
extern "C" int
cpu_prefetch_stage18_predictor_v1(const unsigned char* input, unsigned char* output,
                                  std::size_t size, std::size_t row_bytes,
                                  std::uint32_t worker, std::uint32_t direction,
                                  std::uint64_t* origin) noexcept {
  if (!geometry(size, row_bytes) || size == 0U || worker > 1U || direction > 1U)
    return 1;
  const std::size_t logical = worker == 0U ? 15U : 10U;
  if (row_bytes / 8U < logical || !buffers(input, output, size) ||
      !range(origin, sizeof(*origin)) ||
      reinterpret_cast<std::uintptr_t>(origin) % alignof(std::uint64_t) != 0U ||
      overlap(input, size, origin, sizeof(*origin)) ||
      overlap(output, size, origin, sizeof(*origin)))
    return 1;
  const std::array<std::size_t, 5> positions =
      worker == 0U ? std::array<std::size_t, 5>{3U, 5U, 7U, 9U, 11U}
                   : std::array<std::size_t, 5>{2U, 4U, 6U, 8U, 0U};
  const std::size_t count = worker == 0U ? 5U : 4U;
  const auto prefix = row_bytes / 8U - logical;
  const auto first = (prefix + positions[0]) * 8U;
  const auto parameter = direction == 0U
                             ? load(input + first) - load(input + first + 8U) / 1000U
                             : *origin;
  std::memcpy(output, input, size);
  for (std::size_t row = 0U; row < size / row_bytes; ++row) {
    auto* data = output + row * row_bytes;
    const auto base = load(data + first);
    for (std::size_t pair = 0U; pair < count; ++pair) {
      auto* absolute = data + (prefix + positions[pair]) * 8U;
      auto raw = load(absolute);
      if (direction == 1U && pair != 0U) {
        raw += base;
        store(absolute, raw);
      }
      store(absolute + 8U, load(absolute + 8U) ^ ((raw - parameter) * 1000U));
      if (direction == 0U && pair != 0U)
        store(absolute, raw - base);
    }
  }
  if (direction == 0U)
    *origin = parameter;
  return 0;
}
