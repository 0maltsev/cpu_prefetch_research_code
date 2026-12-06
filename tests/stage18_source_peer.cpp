#include "cpu_prefetch/protocol/json.hpp"
#include "cpu_prefetch/runner/stage18_source_channel.hpp"

#include <charconv>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string_view>

namespace {
namespace s = cpu_prefetch::runner::stage18;
namespace json = cpu_prefetch::protocol::json;
using V = json::Value;
using O = V::Object;

void require(bool condition, const char* message) {
  if (!condition)
    throw std::invalid_argument(message);
}
auto object(const V& value) -> const O& {
  require(value.as_object() != nullptr, "expected fixture object");
  return *value.as_object();
}
void fields(const O& value, std::initializer_list<std::string_view> expected) {
  require(value.size() == expected.size(), "unexpected fixture fields");
  for (const auto key : expected)
    require(value.contains(key), "missing fixture field");
}
auto member(const O& value, std::string_view key) -> const V& {
  const auto found = value.find(key);
  require(found != value.end(), "missing fixture field");
  return found->second;
}
auto text(const O& value, std::string_view key) -> std::string {
  const auto* result = member(value, key).as_string();
  require(result != nullptr, "expected fixture string");
  return *result;
}
auto integer(const O& value, std::string_view key) -> std::uint64_t {
  const auto* number = member(value, key).as_number();
  require(number != nullptr && number->kind != json::Number::Kind::binary64,
          "expected unsigned fixture integer");
  std::uint64_t result{};
  const auto& lexical = number->lexical;
  const auto parsed =
      std::from_chars(lexical.data(), lexical.data() + lexical.size(), result);
  require(parsed.ec == std::errc{} && parsed.ptr == lexical.data() + lexical.size(),
          "fixture integer outside uint64 range");
  return result;
}
auto argument(const char* raw) -> int {
  const std::string_view value(raw);
  int result{};
  const auto parsed =
      std::from_chars(value.data(), value.data() + value.size(), result);
  require(parsed.ec == std::errc{} && parsed.ptr == value.data() + value.size() &&
              result > 0,
          "descriptor/controller argument outside positive int range");
  return result;
}
auto number(std::uint64_t n) -> V {
  return V(json::Number{json::Number::Kind::unsigned_integer, std::to_string(n), n});
}
auto canonical(const V& value) -> std::string {
  auto result = json::canonicalize(value);
  require(result.has_value(), "JSON canonicalization failed");
  return result.value();
}
template <class T> void checked(const cpu_prefetch::protocol::Result<T>& result) {
  if (!result) {
    std::string diagnostic = "Stage18 source channel rejected exchange";
    if (!result.errors().empty())
      diagnostic += ": " + result.errors().front().message;
    throw std::runtime_error(diagnostic);
  }
}
} // namespace

// Test-only original SOFTWARE bytes, fixed native source loader. No native
// dispatch, mappings, capture envelope, hardware operation or admission.
auto main(int argc, char** argv) -> int {
  try {
    require(argc == 4,
            "usage: stage18_source_peer DESCRIPTOR CONTROLLER_PID FIXTURE_PATH");
    const int descriptor = argument(argv[1]);
    require(descriptor > 2, "descriptor must exceed standard descriptors");
    const int controller = argument(argv[2]);
    std::ifstream input(argv[3], std::ios::binary);
    require(input.is_open(), "cannot open SOFTWARE fixture");
    constexpr auto bound = std::size_t{16U} * 1024U * 1024U;
    std::string raw(bound + 1U, '\0');
    input.read(raw.data(), static_cast<std::streamsize>(raw.size()));
    require(!input.bad(), "fixture read failed");
    raw.resize(static_cast<std::size_t>(input.gcount()));
    require(!raw.empty() && raw.size() <= bound, "fixture exceeds 16MiB bound");
    auto parsed = json::parse(raw);
    require(parsed.has_value(), "fixture JSON parse failed");
    require(canonical(parsed.value()) == raw, "fixture JSON must be canonical");
    const auto& root = object(parsed.value());
    fields(root, {"data_kind", "scope", "identity", "family", "maximum_vector_bytes",
                  "deadline_monotonic_ns"});
    require(text(root, "data_kind") == "SOFTWARE_STAGE18_SOURCE_PEER",
            "fixture data_kind differs");
    const auto& scope = object(member(root, "scope"));
    fields(scope, {"session_id", "declaration_sha256", "exact_request_sha256",
                   "program_scope_sha256", "source_bank_report_sha256",
                   "window_start_monotonic_ns", "window_end_monotonic_ns"});
    s::PilotCheckpointChannelContext context{
        descriptor,
        controller,
        {text(scope, "session_id"), text(scope, "declaration_sha256"),
         text(scope, "exact_request_sha256"), text(scope, "program_scope_sha256"),
         text(scope, "source_bank_report_sha256"),
         integer(scope, "window_start_monotonic_ns"),
         integer(scope, "window_end_monotonic_ns")}};
    const auto& identity = object(member(root, "identity"));
    fields(identity, {"execution_ordinal", "run_id", "warmup_run_id",
                      "prospective_capture_sha256"});
    s::PilotCheckpointIdentity id{
        integer(identity, "execution_ordinal"), text(identity, "run_id"),
        text(identity, "warmup_run_id"), text(identity, "prospective_capture_sha256")};
    require(id.execution_ordinal < 1440U, "capture ordinal outside fixed stream");
    auto family = s::ExactPilotFamily::parse(object(member(root, "family")));
    checked(family);
    auto definition =
        family.value()->definition(static_cast<std::size_t>(id.execution_ordinal));
    checked(definition);
#ifdef CPU_PREFETCH_TEST_DEMO_SOURCE
    require(family.value()->profile() == s::PilotFamilyProfile::exploratory_demo360,
            "demo peer requires exact demo family");
    auto channel = s::PilotSourceChannel::create_demo(std::move(context));
#else
    require(family.value()->profile() == s::PilotFamilyProfile::full_qhcb8,
            "full peer requires exact full family");
    auto channel = s::PilotSourceChannel::create(std::move(context));
#endif
    checked(channel);
    auto transfer = channel.value()->acquire(
        definition.value(), std::move(id),
        {integer(root, "maximum_vector_bytes"), integer(root, "deadline_monotonic_ns")},
        {});
    checked(transfer);
    // Keep transfer.capture alive until the report has been serialized/written.
    auto output = transfer.value().report;
    output.insert_or_assign("stopped", V(channel.value()->stopped()));
    output.insert_or_assign("failed", V(channel.value()->failed()));
    output.insert_or_assign("next_ordinal", number(channel.value()->next_ordinal()));
    output.insert_or_assign("native_capture_executed", V(false));
    output.insert_or_assign("execution_authority", V(false));
    std::cout << canonical(V(std::move(output))) << '\n';
    require(static_cast<bool>(std::cout), "peer output failed");
    return 0;
  } catch (const std::exception& error) {
    std::cerr << "SOFTWARE Stage18 source peer: "
              << std::string_view(error.what()).substr(0U, 1024U) << '\n';
    return 1;
  }
}
