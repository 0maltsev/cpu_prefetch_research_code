#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

extern "C" int cpu_prefetch_stage18_byteplanes_v1(const unsigned char*, unsigned char*,
                                                  std::size_t, std::size_t,
                                                  std::uint32_t) noexcept;
namespace {
using Bytes = std::vector<unsigned char>;
std::size_t checks = 0U;
void require(bool value, const char* reason) {
  ++checks;
  if (!value)
    throw std::runtime_error(reason);
}
void roundtrips() {
  std::uint64_t state = UINT64_C(0x629557bd70f39c14);
  for (const std::size_t width : {8U, 128U, 168U, 512U}) {
    for (const std::size_t rows : {1U, 2U, 19U, 8192U}) {
      const auto size = rows * width;
      Bytes input(size + 9U, 0x91U), output(size + 13U, 0x37U), back(size);
      for (std::size_t i = 0U; i < size; ++i) {
        state ^= state << 13U;
        state ^= state >> 7U;
        state ^= state << 17U;
        input[3U + i] = static_cast<unsigned char>(state);
      }
      const auto saved = input;
      require(cpu_prefetch_stage18_byteplanes_v1(input.data() + 3U, output.data() + 5U,
                                                 size, width, 0U) == 0,
              "forward rejected");
      require(input == saved, "input changed");
      require(std::all_of(output.begin(), output.begin() + 5,
                          [](auto x) { return x == 0x37U; }) &&
                  std::all_of(output.end() - 8, output.end(),
                              [](auto x) { return x == 0x37U; }),
              "guards changed");
      // Independent offset oracle: each uint64 byte maps to its lane.
      for (std::size_t i = 0U; i < size; ++i) {
        const auto column = i / (8U * rows);
        const auto remainder = i % (8U * rows);
        const auto plane = column * rows * 8U + remainder % 8U * rows + remainder / 8U;
        require(output[5U + plane] == input[3U + i], "permutation differs");
      }
      require(cpu_prefetch_stage18_byteplanes_v1(output.data() + 5U, back.data(), size,
                                                 width, 1U) == 0,
              "inverse rejected");
      require(std::equal(back.begin(), back.end(), input.begin() + 3),
              "inverse differs");
    }
  }
  // Explicit non-self-inverse golden with two independent columns.
  Bytes input(48U), output(48U), expected;
  for (std::size_t i = 0U; i < input.size(); ++i)
    input[i] = static_cast<unsigned char>(i);
  for (const unsigned int base : {0U, 24U})
    for (unsigned int lane = 0U; lane < 8U; ++lane)
      for (const unsigned int row : {0U, 8U, 16U})
        expected.push_back(static_cast<unsigned char>(base + lane + row));
  require(cpu_prefetch_stage18_byteplanes_v1(input.data(), output.data(), 48U, 16U,
                                             0U) == 0 &&
              output == expected,
          "golden differs");
}
void rejections() {
  Bytes input(512U, 0x29U), output(512U, 0x81U);
  const auto a = input, b = output;
  for (const auto& v :
       std::array<std::array<std::size_t, 3>, 8>{{{128U, 0U, 0U},
                                                  {128U, 7U, 0U},
                                                  {129U, 128U, 0U},
                                                  {128U, 128U, 2U},
                                                  {std::size_t{8193} * 8U, 8U, 0U},
                                                  {4U * 1024U * 1024U + 8U, 8U, 0U},
                                                  {0U, 4U * 1024U * 1024U + 8U, 0U},
                                                  {0U, 8U, 2U}}})
    require(cpu_prefetch_stage18_byteplanes_v1(input.data(), output.data(), v[0], v[1],
                                               static_cast<std::uint32_t>(v[2])) != 0,
            "invalid geometry accepted");
  require(cpu_prefetch_stage18_byteplanes_v1(nullptr, output.data(), 128U, 128U, 0U) !=
              0,
          "null input accepted");
  require(cpu_prefetch_stage18_byteplanes_v1(input.data(), nullptr, 128U, 128U, 0U) !=
              0,
          "null output accepted");
  for (const auto direction : {0U, 1U}) {
    require(cpu_prefetch_stage18_byteplanes_v1(input.data(), input.data(), 128U, 128U,
                                               direction) != 0,
            "alias accepted");
    require(cpu_prefetch_stage18_byteplanes_v1(input.data() + 1U, input.data(), 128U,
                                               128U, direction) != 0,
            "backward overlap accepted");
    require(cpu_prefetch_stage18_byteplanes_v1(input.data(), input.data() + 1U, 128U,
                                               128U, direction) != 0,
            "forward overlap accepted");
  }
  const auto high = std::numeric_limits<std::uintptr_t>::max() - 7U;
  // NOLINTBEGIN(performance-no-int-to-ptr)
  const auto* bad_input = reinterpret_cast<const unsigned char*>(high);
  auto* bad_output = reinterpret_cast<unsigned char*>(high);
  // NOLINTEND(performance-no-int-to-ptr)
  require(
      cpu_prefetch_stage18_byteplanes_v1(bad_input, output.data(), 128U, 128U, 0U) != 0,
      "wrapping input accepted");
  require(
      cpu_prefetch_stage18_byteplanes_v1(input.data(), bad_output, 128U, 128U, 0U) != 0,
      "wrapping output accepted");
  require(input == a && output == b, "rejection changed buffers");
  require(cpu_prefetch_stage18_byteplanes_v1(nullptr, nullptr, 0U, 8U, 0U) == 0 &&
              cpu_prefetch_stage18_byteplanes_v1(nullptr, nullptr, 0U, 8U, 1U) == 0,
          "empty valid geometry rejected");
}
} // namespace
int main() {
  try {
    roundtrips();
    rejections();
    std::cout << "stage18 byteplanes: PASS (" << checks << " checks)\n";
    return 0;
  } catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
  }
}
