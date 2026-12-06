#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

extern "C" int cpu_prefetch_stage18_zigzag_byteplanes_v1(const unsigned char*,
                                                         unsigned char*, std::size_t,
                                                         std::size_t,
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
      require(cpu_prefetch_stage18_zigzag_byteplanes_v1(
                  input.data() + 3U, output.data() + 5U, size, width, 0U) == 0,
              "forward rejected");
      require(input == saved, "input changed");
      require(std::all_of(output.begin(), output.begin() + 5,
                          [](auto x) { return x == 0x37U; }) &&
                  std::all_of(output.end() - 8, output.end(),
                              [](auto x) { return x == 0x37U; }),
              "guards changed");
      // Scalar magnitude oracle, independent of the ABI's shift/XOR mapping.
      for (std::size_t column = 0U; column < width / 8U; ++column) {
        for (std::size_t row = 0U; row < rows; ++row) {
          std::uint64_t word = 0U;
          const auto offset = column * rows * 8U + row * 8U;
          for (std::size_t lane = 0U; lane < 8U; ++lane)
            word |= static_cast<std::uint64_t>(input[3U + offset + lane])
                    << (8U * lane);
          const auto expected =
              word >= (std::uint64_t{1} << 63U) ? (~word) * 2U + 1U : word * 2U;
          for (std::size_t lane = 0U; lane < 8U; ++lane)
            require(output[5U + column * rows * 8U + lane * rows + row] ==
                        static_cast<unsigned char>(expected >> (8U * lane)),
                    "zigzag byte differs");
        }
      }
      require(cpu_prefetch_stage18_zigzag_byteplanes_v1(output.data() + 5U, back.data(),
                                                        size, width, 1U) == 0,
              "inverse rejected");
      require(std::equal(back.begin(), back.end(), input.begin() + 3),
              "inverse differs");
    }
  }
  const auto maximum = std::numeric_limits<std::uint64_t>::max();
  const std::array<std::uint64_t, 8> values{0U,
                                            1U,
                                            maximum,
                                            2U,
                                            maximum - 1U,
                                            std::uint64_t{1} << 63U,
                                            (std::uint64_t{1} << 63U) - 1U,
                                            std::uint64_t{1} << 62U};
  const std::array<std::uint64_t, 8> mapped{
      0U, 2U, 1U, 4U, 3U, maximum, maximum - 1U, std::uint64_t{1} << 63U};
  Bytes input(64U), output(64U), expected(64U);
  for (std::size_t row = 0U; row < values.size(); ++row)
    for (std::size_t lane = 0U; lane < 8U; ++lane) {
      input[row * 8U + lane] = static_cast<unsigned char>(values[row] >> (8U * lane));
      expected[lane * 8U + row] =
          static_cast<unsigned char>(mapped[row] >> (8U * lane));
    }
  require(cpu_prefetch_stage18_zigzag_byteplanes_v1(input.data(), output.data(), 64U,
                                                    8U, 0U) == 0 &&
              output == expected,
          "extreme-word golden differs");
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
    require(cpu_prefetch_stage18_zigzag_byteplanes_v1(
                input.data(), output.data(), v[0], v[1],
                static_cast<std::uint32_t>(v[2])) != 0,
            "invalid geometry accepted");
  require(cpu_prefetch_stage18_zigzag_byteplanes_v1(nullptr, output.data(), 128U, 128U,
                                                    0U) != 0,
          "null input accepted");
  require(cpu_prefetch_stage18_zigzag_byteplanes_v1(input.data(), nullptr, 128U, 128U,
                                                    0U) != 0,
          "null output accepted");
  for (const auto direction : {0U, 1U}) {
    require(cpu_prefetch_stage18_zigzag_byteplanes_v1(input.data(), input.data(), 128U,
                                                      128U, direction) != 0,
            "alias accepted");
    require(cpu_prefetch_stage18_zigzag_byteplanes_v1(input.data() + 1U, input.data(),
                                                      128U, 128U, direction) != 0,
            "backward overlap accepted");
    require(cpu_prefetch_stage18_zigzag_byteplanes_v1(input.data(), input.data() + 1U,
                                                      128U, 128U, direction) != 0,
            "forward overlap accepted");
  }
  const auto high = std::numeric_limits<std::uintptr_t>::max() - 7U;
  // NOLINTBEGIN(performance-no-int-to-ptr)
  const auto* bad_input = reinterpret_cast<const unsigned char*>(high);
  auto* bad_output = reinterpret_cast<unsigned char*>(high);
  // NOLINTEND(performance-no-int-to-ptr)
  require(cpu_prefetch_stage18_zigzag_byteplanes_v1(bad_input, output.data(), 128U,
                                                    128U, 0U) != 0,
          "wrapping input accepted");
  require(cpu_prefetch_stage18_zigzag_byteplanes_v1(input.data(), bad_output, 128U,
                                                    128U, 0U) != 0,
          "wrapping output accepted");
  require(input == a && output == b, "rejection changed buffers");
  require(
      cpu_prefetch_stage18_zigzag_byteplanes_v1(nullptr, nullptr, 0U, 8U, 0U) == 0 &&
          cpu_prefetch_stage18_zigzag_byteplanes_v1(nullptr, nullptr, 0U, 8U, 1U) == 0,
      "empty valid geometry rejected");
}
} // namespace
int main() {
  try {
    roundtrips();
    rejections();
    std::cout << "stage18 zigzag byteplanes: PASS (" << checks << " checks)\n";
    return 0;
  } catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
  }
}
