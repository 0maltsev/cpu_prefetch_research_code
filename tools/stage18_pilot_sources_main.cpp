#include "../src/runner/stage17_formal_input_detail.hpp"
#include "cpu_prefetch/runner/stage18_pilot_sources.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include <array>
#include <fcntl.h>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <sys/stat.h>
#include <unistd.h>

namespace {
constexpr std::size_t maximum_bytes = std::size_t{64U} * 1024U;
class Input final {
public:
  explicit Input(const char* path)
      : fd_(::open(path, O_RDONLY | O_CLOEXEC | O_NONBLOCK)) {
    if (fd_ < 0)
      throw std::runtime_error("metadata open failed");
  }
  ~Input() { ::close(fd_); }
  Input(const Input&) = delete;
  auto operator=(const Input&) -> Input& = delete;
  [[nodiscard]] auto descriptor() const noexcept -> int { return fd_; }
  [[nodiscard]] auto read() const -> std::string {
    struct stat info{};
    if (::fstat(fd_, &info) != 0 || !S_ISREG(info.st_mode) || info.st_size <= 0 ||
        static_cast<std::uint64_t>(info.st_size) > maximum_bytes)
      throw std::runtime_error("metadata must be a bounded regular file");
    std::string raw;
    std::array<char, 65536U> buffer{};
    for (;;) {
      const auto n = ::read(fd_, buffer.data(), buffer.size());
      if (n < 0)
        throw std::runtime_error("metadata read failed");
      if (n == 0)
        break;
      if (static_cast<std::size_t>(n) > maximum_bytes - raw.size())
        throw std::runtime_error("metadata byte bound");
      raw.append(buffer.data(), static_cast<std::size_t>(n));
    }
    // Protect the generic recursive JSON parser before it sees untrusted nesting.
    bool quoted = false, escaped = false;
    std::size_t depth = 0U;
    for (const auto ch : raw) {
      if (quoted) {
        if (escaped)
          escaped = false;
        else if (ch == '\\')
          escaped = true;
        else if (ch == '"')
          quoted = false;
      } else if (ch == '"')
        quoted = true;
      else if (ch == '[' || ch == '{') {
        if (++depth > 32U)
          throw std::runtime_error("metadata nesting bound");
      } else if (ch == ']' || ch == '}') {
        if (depth == 0U)
          throw std::runtime_error("metadata nesting invalid");
        --depth;
      }
    }
    return raw;
  }

private:
  int fd_;
};
} // namespace
auto main(int argc, char** argv) -> int {
  using namespace cpu_prefetch::runner::stage17::formal_input_detail;
  namespace source = cpu_prefetch::runner::stage18;
  namespace json = cpu_prefetch::protocol::json;
  try {
    if (argc != 2)
      throw std::runtime_error(
          "usage: cpu_prefetch_stage18_pilot_sources_tool METADATA_JSON");
    const Input input(argv[1]), executable("/proc/self/exe");
    auto parsed = json::parse(input.read());
    if (!parsed || !parsed.value().as_object())
      throw std::runtime_error("invalid source input JSON");
    const auto& doc = *parsed.value().as_object();
    fields(doc, {"schema_version", "approved_selector_sha256",
                 "approved_method_contract_sha256", "declaration_sha256",
                 "source_bank_report_sha256", "block_ordinal", "context_ordinal",
                 "maximum_vector_bytes", "deadline_monotonic_ns", "sources"});
    const bool demo = text(doc, "schema_version") ==
                      "cpu-prefetch-stage18-demo-source-pair-native-input/1";
    if (text(doc, "schema_version") !=
            (demo ? "cpu-prefetch-stage18-demo-source-pair-native-input/1"
                  : "cpu-prefetch-stage18-source-pair-native-input/1") ||
        text(doc, "approved_selector_sha256") !=
            (demo ? "e207aeea5826bab47edacd5168edd5195a7a5c3fe858d28445ef0956659212e7"
                  : "a46a8fee33d807a8836e827c82822a63e604305bca01ed71872590b382a5e2c"
                    "d") ||
        text(doc, "approved_method_contract_sha256") !=
            (demo ? "0838ca465808c909f6640b55731655754168d655ca1f23b53f37ce3a39ce276b"
                  : "bec6abcfe6316aad27297b7c64f669cd79f9d881b03eb87b076e9249333349a6"))
      throw std::runtime_error("Stage18 approved source method differs");
    for (auto key : {"declaration_sha256", "source_bank_report_sha256"}) {
      const auto& hash = text(doc, key);
      if (hash.size() != 64U || !std::all_of(hash.begin(), hash.end(), [](char ch) {
            return (ch >= '0' && ch <= '9') || (ch >= 'a' && ch <= 'f');
          }))
        throw std::runtime_error("source control digest invalid");
    }
    const auto block = size(doc, "block_ordinal"),
               context = size(doc, "context_ordinal");
    if (block >= (demo ? 2U : 8U) || context >= 18U)
      throw std::runtime_error("source pair context invalid");
    source::PilotSourcePairPlan plan{block,
                                     context,
                                     {},
                                     number(doc, "maximum_vector_bytes"),
                                     number(doc, "deadline_monotonic_ns")};
    plan.profile = demo ? source::PilotFamilyProfile::exploratory_demo360
                        : source::PilotFamilyProfile::full_qhcb8;
    std::array<off_t, 2U> offsets{};
    const auto& rows = array(doc, "sources", 2U);
    for (std::size_t i = 0U; i < 2U; ++i) {
      const auto* row = rows[i].as_object();
      if (!row)
        throw std::runtime_error("source phase object invalid");
      fields(*row, {"source_ordinal", "phase", "artifact_id", "canonical_sha256",
                    "offered_count", "origin_ticks", "horizon_ticks", "descriptor"});
      const auto fd = number(*row, "descriptor");
      if (fd <= 2U ||
          fd > static_cast<std::uint64_t>(std::numeric_limits<int>::max()) ||
          number(*row, "source_ordinal") != block * 36U + context * 2U + i ||
          text(*row, "phase") != (i == 0U ? "warmup" : "measurement"))
        throw std::runtime_error("source ordinal/phase/descriptor invalid");
      plan.phases[i] = {text(*row, "artifact_id"),     text(*row, "canonical_sha256"),
                        number(*row, "offered_count"), number(*row, "origin_ticks"),
                        number(*row, "horizon_ticks"), static_cast<int>(fd)};
      offsets[i] = ::lseek(static_cast<int>(fd), 0, SEEK_CUR);
      if (offsets[i] < 0)
        throw std::runtime_error("source borrowed offset unavailable");
    }
    const std::array reserved{0, 1, 2, input.descriptor(), executable.descriptor()};
    auto loaded = source::load_pilot_source_pair(plan, reserved);
    if (!loaded)
      throw std::runtime_error(loaded.errors().front().message);
    const auto numeric = [](std::uint64_t n) {
      return Value(
          json::Number{json::Number::Kind::unsigned_integer, std::to_string(n), n});
    };
    Value::Array phases;
    for (std::size_t i = 0U; i < 2U; ++i) {
      const auto& values = loaded.value()->deadlines[i];
      const auto end_offset = ::lseek(plan.phases[i].descriptor, 0, SEEK_CUR);
      if (end_offset != offsets[i])
        throw std::runtime_error("source borrowed offset changed");
      auto row = *rows[i].as_object();
      row.erase("descriptor");
      row.emplace("loaded_count", numeric(values.size()));
      row.emplace("first_deadline",
                  values.empty() ? Value(nullptr) : numeric(values.front()));
      row.emplace("last_deadline",
                  values.empty() ? Value(nullptr) : numeric(values.back()));
      row.emplace("original_descriptor_offset",
                  numeric(static_cast<std::uint64_t>(offsets[i])));
      phases.emplace_back(std::move(row));
    }
    const auto canonical = json::canonicalize(parsed.value());
    if (!canonical)
      throw std::runtime_error("source input canonicalization failed");
    const auto digest = cpu_prefetch::workload::sha256(
                            std::as_bytes(std::span(canonical.value().data(),
                                                    canonical.value().size())))
                            .hex();
    const auto output = json::canonicalize(Value(
        Object{{"schema_version",
                Value(std::string("cpu-prefetch-stage18-loaded-source-pair/1"))},
               {"native_request_sha256", Value(digest)},
               {"declaration_sha256", member(doc, "declaration_sha256")},
               {"source_bank_report_sha256", member(doc, "source_bank_report_sha256")},
               {"block_ordinal", numeric(block)},
               {"context_ordinal", numeric(context)},
               {"sources", Value(std::move(phases))},
               {"owned_deadline_vectors_created", Value(true)},
               {"accepted_generation_verified", Value(false)},
               {"native_capture_plan_prepared", Value(false)},
               {"hardware_access_performed", Value(false)},
               {"execution_authority", Value(false)},
               {"phase18_authority", Value(false)}}));
    if (!output || output.value().size() > maximum_bytes)
      throw std::runtime_error("source output byte bound");
    std::cout << output.value() << '\n';
    return std::cout ? 0 : 1;
  } catch (const std::exception& e) {
    std::cerr << "Stage18 cold sources: " << e.what() << '\n';
    return 1;
  }
}
