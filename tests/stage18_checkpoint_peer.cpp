#include "cpu_prefetch/protocol/json.hpp"
#include "cpu_prefetch/runner/stage18_checkpoint_channel.hpp"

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
  require(value.as_object() != nullptr, "expected JSON object");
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
    std::string diagnostic = "Stage18 checkpoint channel rejected exchange";
    if (!result.errors().empty())
      diagnostic += ": " + result.errors().front().message;
    throw std::runtime_error(diagnostic);
  }
}
auto outcome(const s::PilotCaptureOutcome& value) -> V {
  return V(O{{"native_complete", V(value.native_complete)},
             {"measurement_offered", number(value.measurement_offered)},
             {"measurement_accepted", number(value.measurement_accepted)},
             {"measurement_full", number(value.measurement_full)}});
}
auto gate(s::PilotEffectiveGate value) -> std::string {
  switch (value) {
  case s::PilotEffectiveGate::pass:
    return "PASS";
  case s::PilotEffectiveGate::fail:
    return "FAIL";
  case s::PilotEffectiveGate::unresolved:
    return "UNRESOLVED";
  }
  throw std::invalid_argument("unknown primary gate");
}
} // namespace

// Test-only, constructed SOFTWARE observations. No capture or runner dispatch.
auto main(int argc, char** argv) -> int {
  try {
    require(argc == 4,
            "usage: stage18_checkpoint_peer DESCRIPTOR CONTROLLER_PID FIXTURE_PATH");
    const int descriptor = argument(argv[1]);
    require(descriptor > 2, "descriptor must exceed standard descriptors");
    const int controller = argument(argv[2]);
    std::ifstream input(argv[3], std::ios::binary);
    require(input.is_open(), "cannot open SOFTWARE fixture");
    // Read one byte past the fixed bound to detect oversized input without an
    // unbounded allocation, including files that grow after open.
    std::string raw(16385U, '\0');
    input.read(raw.data(), static_cast<std::streamsize>(raw.size()));
    require(!input.bad(), "fixture read failed");
    raw.resize(static_cast<std::size_t>(input.gcount()));
    require(!raw.empty() && raw.size() <= 16384U, "fixture exceeds 16384-byte bound");
    auto parsed = json::parse(raw);
    require(parsed.has_value(), "fixture JSON parse failed");
    require(canonical(parsed.value()) == raw, "fixture JSON must be canonical");
    const auto& root = object(parsed.value());
#ifdef CPU_PREFETCH_TEST_ENCODED_CHECKPOINT
    fields(root, {"data_kind", "scope", "identity", "checkpoint", "native_outcome",
                  "deadline_monotonic_ns", "store_scope_sha256",
                  "execution_admission_sha256"});
#else
    fields(root, {"data_kind", "scope", "identity", "checkpoint", "native_outcome",
                  "deadline_monotonic_ns"});
#endif
    require(text(root, "data_kind") == "SOFTWARE_STAGE18_CHECKPOINT_PEER",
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
    const auto& checkpoint = object(member(root, "checkpoint"));
    fields(checkpoint, {"role", "schema_identity", "media_type", "file_name",
                        "size_bytes", "sha256"});
    cpu_prefetch::runner::stage17::ArtifactBinding binding{
        text(checkpoint, "role"),          text(checkpoint, "schema_identity"),
        text(checkpoint, "media_type"),    text(checkpoint, "file_name"),
        integer(checkpoint, "size_bytes"), text(checkpoint, "sha256")};
    const auto& native = object(member(root, "native_outcome"));
    fields(native, {"native_complete", "measurement_offered", "measurement_accepted",
                    "measurement_full"});
    const auto* complete = member(native, "native_complete").as_bool();
    require(complete != nullptr, "native_complete must be boolean");
    s::PilotCaptureOutcome capture{*complete, integer(native, "measurement_offered"),
                                   integer(native, "measurement_accepted"),
                                   integer(native, "measurement_full")};
    const auto deadline = integer(root, "deadline_monotonic_ns");
#ifdef CPU_PREFETCH_TEST_ENCODED_CHECKPOINT
#ifdef CPU_PREFETCH_TEST_DEMO_CHECKPOINT
    auto channel = s::PilotCheckpointChannel::create_encoded_demo(
#else
    auto channel = s::PilotCheckpointChannel::create_encoded(
#endif
        {std::move(context), text(root, "store_scope_sha256"),
         text(root, "execution_admission_sha256")});
#else
    auto channel = s::PilotCheckpointChannel::create(std::move(context));
#endif
    checked(channel);
    auto result =
        channel.value()->exchange(std::move(id), std::move(binding), capture, deadline);
    checked(result);
    const auto& ack = result.value();
    if (!ack.feedback.primary_gate.has_value() ||
        !ack.feedback.analyzed_capture.has_value())
      throw std::invalid_argument("acknowledgement has no analysis");
    const auto output =
        canonical(V(O{{"retained", V(ack.feedback.retained)},
                      {"primary_gate", V(gate(*ack.feedback.primary_gate))},
                      {"analyzed_capture", outcome(*ack.feedback.analyzed_capture)},
                      {"receipt", V(O{{"file_name", V(ack.receipt.file_name)},
                                      {"size_bytes", number(ack.receipt.size_bytes)},
                                      {"sha256", V(ack.receipt.sha256)}})},
                      {"receipt_schema_identity", V(ack.receipt.schema_identity)},
                      {"receipt_role", V(ack.receipt.role)},
                      {"receipt_media_type", V(ack.receipt.media_type)},
                      {"stopped", V(channel.value()->stopped())},
                      {"failed", V(channel.value()->failed())},
                      {"next_ordinal", number(channel.value()->next_ordinal())},
                      {"native_capture_executed", V(false)},
                      {"execution_authority", V(false)}}));
    std::cout << output << '\n';
    require(static_cast<bool>(std::cout), "peer output failed");
    return 0;
  } catch (const std::exception& error) {
    std::cerr << "SOFTWARE Stage18 checkpoint peer: "
              << std::string_view(error.what()).substr(0U, 1024U) << '\n';
    return 1;
  }
}
