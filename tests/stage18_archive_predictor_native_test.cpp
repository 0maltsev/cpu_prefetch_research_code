#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

extern "C" int cpu_prefetch_stage18_predictor_v1(const unsigned char*, unsigned char*,
                                                 std::size_t, std::size_t,
                                                 std::uint32_t, std::uint32_t,
                                                 std::uint64_t*) noexcept;
extern "C" int cpu_prefetch_stage18_columns_forward_v1(const unsigned char*,
                                                       unsigned char*, std::size_t,
                                                       std::size_t) noexcept;
extern "C" int cpu_prefetch_archive_inverse_v1(const unsigned char*, unsigned char*,
                                               std::size_t, std::size_t) noexcept;

namespace {
using Bytes = std::vector<unsigned char>;
std::size_t checks = 0U;
void require(bool value, const char* reason) {
  ++checks;
  if (!value)
    throw std::runtime_error(reason);
}
auto words(const std::vector<std::uint64_t>& values) -> Bytes {
  Bytes output;
  for (auto value : values)
    for (unsigned int i = 0U; i < 8U; ++i)
      output.push_back(static_cast<unsigned char>(value >> (8U * i)));
  return output;
}
auto random_bytes(std::size_t size) -> Bytes {
  static std::uint64_t state = UINT64_C(0xf11d543788b94029);
  Bytes output(size);
  for (auto& byte : output) {
    state ^= state << 13U;
    state ^= state >> 7U;
    state ^= state << 17U;
    byte = static_cast<unsigned char>(state);
  }
  return output;
}
void verify(const Bytes& raw, std::size_t width, std::uint32_t worker) {
  Bytes input(raw.size() + 32U, 0x6bU), output(raw.size() + 32U, 0xa5U),
      restored(raw.size());
  std::copy(raw.begin(), raw.end(), input.begin() + 9);
  const auto original = input;
  std::uint64_t origin = 0U;
  require(cpu_prefetch_stage18_predictor_v1(input.data() + 9, output.data() + 11,
                                            raw.size(), width, worker, 0U,
                                            &origin) == 0,
          "forward rejected");
  require(input == original, "input changed");
  require(std::all_of(output.begin(), output.begin() + 11,
                      [](auto x) { return x == 0xa5U; }),
          "prefix guard");
  require(std::all_of(output.begin() + static_cast<std::ptrdiff_t>(11U + raw.size()),
                      output.end(), [](auto x) { return x == 0xa5U; }),
          "suffix guard");
  const auto before = origin;
  require(cpu_prefetch_stage18_predictor_v1(output.data() + 11, restored.data(),
                                            raw.size(), width, worker, 1U,
                                            &origin) == 0,
          "inverse rejected");
  require(restored == raw && origin == before, "inverse bytes or metadata differ");
  Bytes columns(raw.size()), back(raw.size());
  require(cpu_prefetch_stage18_columns_forward_v1(output.data() + 11, columns.data(),
                                                  raw.size(), width) == 0,
          "columns rejected");
  require(cpu_prefetch_archive_inverse_v1(columns.data(), back.data(), raw.size(),
                                          width) == 0,
          "old inverse rejected");
  require(std::equal(back.begin(), back.end(), output.begin() + 11),
          "columns roundtrip");
}
void goldens() {
  const auto input = words(
      {4, 77, 9000, 110, 10000, 120, 20000, 130, 30000, 140, 40000, 150, 50000, 4, 1});
  const auto expected = words({4, 77, 9000, 110, 0, 10, 0, 20, 0, 30, 0, 40, 0, 4, 1});
  Bytes output(input.size());
  std::uint64_t origin = 0U;
  require(cpu_prefetch_stage18_predictor_v1(input.data(), output.data(), input.size(),
                                            120U, 0U, 0U, &origin) == 0,
          "producer golden call");
  require(output == expected && origin == 100U, "producer independent golden");
  const auto consumer = words({9, 888, 210, 10000, 212, 12000, 220, 20000, 230, 30000});
  const auto ce = words({9, 888, 210, 0, 2, 0, 10, 0, 20, 0});
  output.resize(consumer.size());
  require(cpu_prefetch_stage18_predictor_v1(consumer.data(), output.data(),
                                            consumer.size(), 80U, 1U, 0U, &origin) == 0,
          "consumer golden call");
  require(output == ce && origin == 200U, "consumer independent golden");
}
void roundtrips() {
  for (std::uint32_t worker = 0U; worker < 2U; ++worker) {
    for (const std::size_t rows : {1U, 2U, 17U, 257U, 8192U}) {
      for (const std::size_t prefix : {0U, 8U, 48U}) {
        const auto width = (worker == 0U ? 120U : 80U) + prefix;
        verify(random_bytes(width * rows), width, worker);
        verify(Bytes(width * rows, 0xffU), width, worker);
      }
    }
    verify(random_bytes(std::size_t{4} * 1024U * 1024U), 512U, worker);
  }
  verify(words({1, 2, 3, 110, 10000, 120, 20000, 130, 30000, 0, 0, 150, 50000, 0, 1}),
         120U, 0U);
}
void rejections() {
  Bytes input(512U, 0x53U), output(512U, 0x97U);
  const auto a = input, b = output;
  std::uint64_t origin = 77U;
  for (const auto& test : std::array<std::array<std::size_t, 4>, 8>{
           {{0U, 128U, 1U, 0U},
            {128U, 7U, 1U, 0U},
            {128U, 128U, 2U, 0U},
            {128U, 128U, 1U, 2U},
            {64U, 64U, 1U, 0U},
            {129U, 128U, 1U, 0U},
            {std::size_t{128} * 8193U, 128U, 1U, 0U},
            {std::size_t{4} * 1024U * 1024U + 128U, 128U, 1U, 0U}}}) {
    require(cpu_prefetch_stage18_predictor_v1(
                input.data(), output.data(), test[0], test[1],
                static_cast<std::uint32_t>(test[2]),
                static_cast<std::uint32_t>(test[3]), &origin) != 0,
            "bad geometry accepted");
  }
  require(cpu_prefetch_stage18_predictor_v1(nullptr, output.data(), 128U, 128U, 1U, 0U,
                                            &origin) != 0,
          "null source");
  require(cpu_prefetch_stage18_predictor_v1(input.data(), nullptr, 128U, 128U, 1U, 0U,
                                            &origin) != 0,
          "null output");
  require(cpu_prefetch_stage18_predictor_v1(input.data(), output.data(), 128U, 128U, 1U,
                                            0U, nullptr) != 0,
          "null metadata");
  require(cpu_prefetch_stage18_predictor_v1(input.data(), input.data() + 1, 128U, 128U,
                                            1U, 0U, &origin) != 0,
          "overlap source/output");
  require(cpu_prefetch_stage18_predictor_v1(
              input.data(), output.data(), 128U, 128U, 1U, 0U,
              reinterpret_cast<std::uint64_t*>(input.data())) != 0,
          "source metadata overlap");
  require(cpu_prefetch_stage18_predictor_v1(
              input.data(), output.data(), 128U, 128U, 1U, 0U,
              reinterpret_cast<std::uint64_t*>(output.data())) != 0,
          "output metadata overlap");
  require(cpu_prefetch_stage18_predictor_v1(
              input.data(), output.data(), 128U, 128U, 1U, 0U,
              reinterpret_cast<std::uint64_t*>(output.data() + 257U)) != 0,
          "unaligned metadata");
  const auto high = std::numeric_limits<std::uintptr_t>::max() - 7U;
  // Deliberately forged addresses test rejection before any memory access.
  // NOLINTBEGIN(performance-no-int-to-ptr)
  const auto* high_input = reinterpret_cast<const unsigned char*>(high);
  auto* high_output = reinterpret_cast<unsigned char*>(high);
  auto* high_metadata = reinterpret_cast<std::uint64_t*>(high);
  // NOLINTEND(performance-no-int-to-ptr)
  require(cpu_prefetch_stage18_predictor_v1(high_input, output.data(), 128U, 128U, 1U,
                                            0U, &origin) != 0,
          "wrapping source");
  require(cpu_prefetch_stage18_predictor_v1(input.data(), high_output, 128U, 128U, 1U,
                                            0U, &origin) != 0,
          "wrapping output");
  require(cpu_prefetch_stage18_predictor_v1(input.data(), output.data(), 128U, 128U, 1U,
                                            0U, high_metadata) != 0,
          "wrapping metadata");
  require(input == a && output == b && origin == 77U, "rejection modified buffers");
  require(cpu_prefetch_stage18_columns_forward_v1(input.data(), input.data() + 1, 128U,
                                                  128U) != 0,
          "columns overlap");
  require(cpu_prefetch_stage18_columns_forward_v1(nullptr, nullptr, 0U, 8U) == 0,
          "empty columns");
  require(input == a && output == b && origin == 77U,
          "column rejection modified buffers");
}
} // namespace
int main() {
  try {
    goldens();
    roundtrips();
    rejections();
    std::cout << "stage18 native predictor: PASS (" << checks << " checks)\n";
    return 0;
  } catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
  }
}
