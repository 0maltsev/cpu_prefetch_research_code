#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

extern "C" int cpu_prefetch_stage18_reference_decode_v1(const unsigned char*,
                                                        unsigned char*, std::size_t,
                                                        std::size_t, std::uint32_t,
                                                        std::uint64_t) noexcept;
extern "C" int cpu_prefetch_stage18_predictor_v1(const unsigned char*, unsigned char*,
                                                 std::size_t, std::size_t,
                                                 std::uint32_t, std::uint32_t,
                                                 std::uint64_t*) noexcept;
extern "C" int cpu_prefetch_stage18_columns_forward_v1(const unsigned char*,
                                                       unsigned char*, std::size_t,
                                                       std::size_t) noexcept;
extern "C" int cpu_prefetch_stage18_zigzag_byteplanes_v1(const unsigned char*,
                                                         unsigned char*, std::size_t,
                                                         std::size_t,
                                                         std::uint32_t) noexcept;

namespace {
using Bytes = std::vector<unsigned char>;
std::size_t checks = 0U;
void require(bool value, const char* why) {
  ++checks;
  if (!value)
    throw std::runtime_error(why);
}
auto words(const std::vector<std::uint64_t>& input) -> Bytes {
  Bytes out;
  for (auto value : input)
    for (unsigned int i = 0U; i != 8U; ++i)
      out.push_back(static_cast<unsigned char>(value >> (8U * i)));
  return out;
}
void roundtrips() {
  std::uint64_t random = UINT64_C(0xd094e380a6626ed3);
  for (std::uint32_t worker = 0U; worker < 2U; ++worker) {
    for (const std::size_t rows : {1U, 2U, 7U, 8191U, 8192U}) {
      for (const std::size_t prefix : {0U, 8U, 48U, 392U}) {
        const auto width = prefix + (worker == 0U ? 120U : 80U);
        if (width * rows > std::size_t{4} * 1024U * 1024U)
          continue;
        Bytes raw(width * rows), predicted(raw.size()), columns(raw.size()),
            encoded(raw.size());
        for (auto& byte : raw) {
          random ^= random << 13U;
          random ^= random >> 7U;
          random ^= random << 17U;
          byte = static_cast<unsigned char>(random);
        }
        std::uint64_t origin = 0U;
        require(cpu_prefetch_stage18_predictor_v1(raw.data(), predicted.data(),
                                                  raw.size(), width, worker, 0U,
                                                  &origin) == 0,
                "original forward");
        require(cpu_prefetch_stage18_columns_forward_v1(
                    predicted.data(), columns.data(), raw.size(), width) == 0,
                "original columns");
        require(cpu_prefetch_stage18_zigzag_byteplanes_v1(
                    columns.data(), encoded.data(), raw.size(), width, 0U) == 0,
                "original zigzag");
        const auto saved = encoded;
        Bytes guarded(raw.size() + 17U, 0x97U);
        require(cpu_prefetch_stage18_reference_decode_v1(
                    encoded.data(), guarded.data() + 3U, encoded.size(), width, worker,
                    origin) == 0,
                "independent inverse");
        require(encoded == saved, "source changed");
        require(std::equal(raw.begin(), raw.end(), guarded.begin() + 3),
                "canonical bytes differ");
        require(std::all_of(guarded.begin(), guarded.begin() + 3,
                            [](auto x) { return x == 0x97U; }) &&
                    std::all_of(guarded.end() - 14, guarded.end(),
                                [](auto x) { return x == 0x97U; }),
                "guards changed");
      }
    }
  }
  const auto encoded = words({8, 154, 220, 0, 4, 0, 20, 0, 40, 0});
  const auto expected = words({4, 77, 110, 10000, 112, 12000, 120, 20000, 130, 30000});
  Bytes out(encoded.size());
  require(cpu_prefetch_stage18_reference_decode_v1(
              encoded.data(), out.data(), encoded.size(), 80U, 1U, 100U) == 0 &&
              out == expected,
          "independent consumer byte golden");
}
void invalid() {
  Bytes input(512U, 0x39U), output(512U, 0x74U);
  const auto saved = output;
  for (const auto& args : std::array<std::array<std::size_t, 3>, 8>{
           {{128U, 0U, 1U},
            {128U, 7U, 1U},
            {129U, 128U, 1U},
            {128U, 128U, 2U},
            {std::size_t{8193} * 128U, 128U, 1U},
            {0U, 64U, 1U},
            {std::size_t{4} * 1024U * 1024U + 128U, 128U, 1U},
            {0U, 128U, 2U}}})
    require(cpu_prefetch_stage18_reference_decode_v1(
                input.data(), output.data(), args[0], args[1],
                static_cast<std::uint32_t>(args[2]), 0U) != 0,
            "invalid geometry accepted");
  require(cpu_prefetch_stage18_reference_decode_v1(nullptr, output.data(), 128U, 128U,
                                                   1U, 0U) != 0,
          "null source");
  require(cpu_prefetch_stage18_reference_decode_v1(input.data(), nullptr, 128U, 128U,
                                                   1U, 0U) != 0,
          "null output");
  require(cpu_prefetch_stage18_reference_decode_v1(input.data(), input.data() + 1U,
                                                   128U, 128U, 1U, 0U) != 0,
          "overlap");
  const auto high = std::numeric_limits<std::uintptr_t>::max() - 7U;
  // NOLINTBEGIN(performance-no-int-to-ptr)
  const auto* bad_in = reinterpret_cast<const unsigned char*>(high);
  auto* bad_out = reinterpret_cast<unsigned char*>(high);
  // NOLINTEND(performance-no-int-to-ptr)
  require(cpu_prefetch_stage18_reference_decode_v1(bad_in, output.data(), 128U, 128U,
                                                   1U, 0U) != 0,
          "wrapping source");
  require(cpu_prefetch_stage18_reference_decode_v1(input.data(), bad_out, 128U, 128U,
                                                   1U, 0U) != 0,
          "wrapping output");
  require(output == saved, "rejection touched output");
  require(
      cpu_prefetch_stage18_reference_decode_v1(nullptr, nullptr, 0U, 128U, 1U, 0U) == 0,
      "empty valid block");
}
} // namespace
int main() {
  try {
    roundtrips();
    invalid();
    std::cout << "independent reference inverse: PASS (" << checks << " checks)\n";
    return 0;
  } catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
  }
}
