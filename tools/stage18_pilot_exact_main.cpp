#include "../src/runner/stage17_formal_input_detail.hpp"
#include "cpu_prefetch/runner/stage18_pilot_layout.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include <array>
#include <fcntl.h>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <sys/stat.h>
#include <unistd.h>

namespace {
constexpr std::size_t maximum_bytes = std::size_t{16U} * 1024U * 1024U;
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
  namespace s = cpu_prefetch::runner::stage18;
  namespace json = cpu_prefetch::protocol::json;
  try {
    if (argc != 2)
      throw std::runtime_error(
          "usage: cpu_prefetch_stage18_pilot_exact_tool METADATA_JSON");
    const Input input(argv[1]), executable("/proc/self/exe");
    const auto parsed = json::parse(input.read());
    if (!parsed || !parsed.value().as_object())
      throw std::runtime_error("exact capture JSON object required");
    const auto& doc = *parsed.value().as_object();
    const bool capture =
        text(doc, "schema_version") == "cpu-prefetch-stage18-capture-templates-input/1";
    if (capture)
      fields(doc, {"schema_version", "family_input", "source_pair"});
    auto family =
        s::ExactPilotFamily::parse(capture ? object(doc, "family_input") : doc);
    if (!family)
      throw std::runtime_error(family.errors().front().message);
    const auto& report = family.value()->report();
    const bool demo =
        family.value()->profile() == s::PilotFamilyProfile::exploratory_demo360;
    Value output(report);
    if (capture) {
      const auto& pair = object(doc, "source_pair");
      fields(pair, {"schema_version", "approved_selector_sha256",
                    "approved_method_contract_sha256", "declaration_sha256",
                    "source_bank_report_sha256", "block_ordinal", "context_ordinal",
                    "maximum_vector_bytes", "deadline_monotonic_ns", "sources"});
      const auto& ceiling = object(object(doc, "family_input"), "ceiling_request");
      if (text(pair, "schema_version") !=
              (demo ? "cpu-prefetch-stage18-demo-source-pair-native-input/1"
                    : "cpu-prefetch-stage18-source-pair-native-input/1") ||
          text(pair, "approved_selector_sha256") !=
              text(ceiling, "approved_selector_sha256") ||
          text(pair, "approved_method_contract_sha256") !=
              text(ceiling, "approved_method_contract_sha256") ||
          text(pair, "declaration_sha256") != text(report, "declaration_sha256") ||
          text(pair, "source_bank_report_sha256") !=
              text(report, "source_bank_report_sha256"))
        throw std::runtime_error("exact family and live source pair bindings differ");
      const auto block = size(pair, "block_ordinal"),
                 context = size(pair, "context_ordinal");
      if (block >= family.value()->shape().blocks || context >= 18U)
        throw std::runtime_error("exact source context invalid");
      s::PilotSourcePairPlan plan{block,
                                  context,
                                  {},
                                  number(pair, "maximum_vector_bytes"),
                                  number(pair, "deadline_monotonic_ns")};
      plan.profile = family.value()->profile();
      const auto& sources = array(pair, "sources", 2U);
      for (std::size_t i = 0U; i < 2U; ++i) {
        const auto* row = sources[i].as_object();
        if (!row)
          throw std::runtime_error("exact source binding object required");
        fields(*row, {"source_ordinal", "phase", "artifact_id", "canonical_sha256",
                      "offered_count", "origin_ticks", "horizon_ticks", "descriptor"});
        const auto fd = number(*row, "descriptor");
        if (fd <= 2U ||
            fd > static_cast<std::uint64_t>(std::numeric_limits<int>::max()) ||
            number(*row, "source_ordinal") != block * 36U + context * 2U + i ||
            text(*row, "phase") != (i == 0U ? "warmup" : "measurement"))
          throw std::runtime_error("exact source ordinal/phase/descriptor invalid");
        plan.phases[i] = {text(*row, "artifact_id"),     text(*row, "canonical_sha256"),
                          number(*row, "offered_count"), number(*row, "origin_ticks"),
                          number(*row, "horizon_ticks"), static_cast<int>(fd)};
      }
      const std::array reserved{0, 1, 2, input.descriptor(), executable.descriptor()};
      const auto& captures =
          array(report, "captures", family.value()->shape().captures);
      Value::Array templates;
      for (std::size_t ordinal = 0U; ordinal < captures.size(); ++ordinal) {
        const auto& row = *captures[ordinal].as_object();
        if (number(array(row, "source_ordinals", 2U)[0U]) != block * 36U + context * 2U)
          continue;
        const auto definition = family.value()->definition(ordinal);
        if (!definition)
          throw std::runtime_error(definition.errors().front().message);
        // Each iteration releases the prior template/vector owner. No whole-bank
        // vector retention or shared data mappings are introduced by this CLI.
        const auto prepared =
            s::prepare_pilot_capture(definition.value(), plan, reserved);
        if (!prepared)
          throw std::runtime_error(prepared.errors().front().message);
        const auto incomplete = prepared.value().bind({});
        if (incomplete)
          throw std::runtime_error("empty shared view incorrectly admitted");
        templates.emplace_back(
            Object{{"execution_ordinal", member(row, "execution_ordinal")},
                   {"cell_ordinal", member(row, "cell_ordinal")},
                   {"offered_counts", member(row, "offered_counts")},
                   {"expected_layout", member(row, "expected_layout")},
                   {"source_bound_template_prepared", Value(true)},
                   {"shared_arena_bound", Value(false)},
                   {"empty_shared_view_rejected", Value(true)}});
      }
      if (templates.size() != 10U)
        throw std::runtime_error("exact source pair must serve ten retained settings");
      const auto canonical = json::canonicalize(parsed.value());
      if (!canonical)
        throw std::runtime_error("exact capture input cannot be canonicalized");
      output = Value(Object{
          {"schema_version",
           Value(std::string("cpu-prefetch-stage18-source-bound-capture-templates/1"))},
          {"native_request_sha256",
           Value(cpu_prefetch::workload::sha256(
                     std::as_bytes(
                         std::span(canonical.value().data(), canonical.value().size())))
                     .hex())},
          {"exact_family_request_sha256", member(report, "native_request_sha256")},
          {"declaration_sha256", member(report, "declaration_sha256")},
          {"source_bank_report_sha256", member(report, "source_bank_report_sha256")},
          {"capacity_policy", member(report, "capacity_policy")},
          {"captures", Value(std::move(templates))},
          {"accepted_generation_verified", Value(false)},
          {"hardware_state_verified", Value(false)},
          {"native_capture_ready", Value(false)},
          {"session_admission_performed", Value(false)},
          {"whole_process_memory_qualified", Value(false)},
          {"execution_authority", Value(false)},
          {"phase18_authority", Value(false)}});
    }
    const auto encoded = json::canonicalize(output);
    if (!encoded || encoded.value().size() > maximum_bytes)
      throw std::runtime_error("exact capture output byte bound");
    std::cout << encoded.value() << '\n';
    return std::cout ? 0 : 1;
  } catch (const std::exception& e) {
    std::cerr << "Stage18 cold exact capture: " << e.what() << '\n';
    return 1;
  }
}
