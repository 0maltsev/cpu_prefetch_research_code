#include "cpu_prefetch/platform/q15_runtime.hpp"
#include "cpu_prefetch/protocol/json.hpp"
#include "cpu_prefetch/runner/stage17_fixed_action.hpp"

#include <gtest/gtest.h>

#include <array>
#include <string>
#include <string_view>

namespace {

using cpu_prefetch::runner::stage17::FixedAction;
using cpu_prefetch::runner::stage17::LinuxFixedActionOperations;

class UnusedSink final : public cpu_prefetch::runner::stage17::ArtifactSink {
public:
  [[nodiscard]] auto publish(cpu_prefetch::runner::stage17::ArtifactPayload)
      -> cpu_prefetch::protocol::Result<
          cpu_prefetch::runner::stage17::ArtifactBinding> override {
    return cpu_prefetch::protocol::
        Result<cpu_prefetch::runner::stage17::ArtifactBinding>::failure(
            cpu_prefetch::protocol::ValidationError{
                cpu_prefetch::protocol::ErrorCategory::cross_field, "$/test",
                "UNUSED-SINK", "negative test unexpectedly published an artifact"});
  }
};

[[nodiscard]] auto object(std::string_view text)
    -> cpu_prefetch::protocol::json::Value::Object {
  const auto parsed = cpu_prefetch::protocol::json::parse(text);
  EXPECT_TRUE(parsed.has_value());
  EXPECT_NE(parsed.value().as_object(), nullptr);
  return *parsed.value().as_object();
}

TEST(Stage17FixedAction, RingDistanceCaptureRequiresSealedRunnerAdmission) {
  LinuxFixedActionOperations operations;
  UnusedSink sink;
  const auto result = operations.execute(
      FixedAction::q16a,
      object(
          R"({"base_page_bytes":4096,"cache_line_bytes":64,"calibration_plan_sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","capacity":8,"sample_count":4,"seed_hex":"0000000000000000000000000000000000000000000000000000000000000000","seed_id":"SYNTHETIC-Q16A-SEED"})"),
      sink);
  ASSERT_FALSE(result.has_value());
  ASSERT_FALSE(result.errors().empty());
  EXPECT_EQ(result.errors().front().rule_id, "S17-Q16A-PLAN-FAMILY");
}

TEST(Stage17FixedAction, CalibrationAndPilotRejectPathWithoutTicketAndSchedule) {
  constexpr std::array packages{"R0", "R1", "R2", "L0", "L1"};
  constexpr std::array actions{FixedAction::q16b, FixedAction::q16c,
                               FixedAction::blinded_pilot};
  LinuxFixedActionOperations operations;
  UnusedSink sink;
  for (const auto action : actions) {
    for (const auto* package : packages) {
      const std::string input =
          std::string(
              R"({"base_page_bytes":4096,"cache_line_bytes":64,"capacity":64,"d2_cache_lines":2,"offered_count":16,"package":")") +
          package +
          R"(","plan_sha256":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb","run_id":"synthetic-stage17-fixed-run","runner_admission_sha256":"cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc","schedule_sha256":"dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd","seed_hex":"0000000000000000000000000000000000000000000000000000000000000000","seed_id":"SYNTHETIC-STAGE17-SEED"})";
      const auto result = operations.execute(action, object(input), sink);
      ASSERT_FALSE(result.has_value()) << package;
      ASSERT_FALSE(result.errors().empty());
      EXPECT_EQ(result.errors().front().rule_id, action == FixedAction::blinded_pilot
                                                     ? "S17-PILOT-SESSION-REQUIRED"
                                                     : "S17-Q16-PLAN-FAMILY");
    }
  }
}

TEST(Stage17FixedAction, CalibrationPrestateMatchesNamedMapping) {
  LinuxFixedActionOperations operations;
  UnusedSink sink;
  for (const auto* mapping : {"INTEL-06_55H-MSR-1A4-DISABLE-0_3-v1",
                              "INTEL-06_3EH-MSR-1A4-DISABLE-0_3-v1", "UNKNOWN"}) {
    for (const auto last_cpu : {8U, 26U}) {
      const std::string input =
          std::string(
              R"({"plan_sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","hardware_control":{"mapping_id":")") +
          mapping +
          R"(","q15_w_result_sha256":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb","prestate":[{"cpu":0,"complete_value_hex":"0000000000000000"},{"cpu":1,"complete_value_hex":"0000000000000000"},{"cpu":)" +
          std::to_string(last_cpu) +
          R"(,"complete_value_hex":"0000000000000000"}]},"captures":[{}]})";
      const bool matched =
          (std::string_view(mapping) == "INTEL-06_55H-MSR-1A4-DISABLE-0_3-v1" &&
           last_cpu == 26U) ||
          (std::string_view(mapping) == "INTEL-06_3EH-MSR-1A4-DISABLE-0_3-v1" &&
           last_cpu == 8U);
      for (const auto action :
           {FixedAction::q16a, FixedAction::q16b, FixedAction::q16c}) {
        auto document = object(input);
        if (action != FixedAction::q16a) {
          document.erase("captures");
          document.emplace("runs", object(R"({"runs":[{}]})").at("runs"));
          document.emplace("q16a_result_sha256", std::string(64U, 'a'));
          if (action == FixedAction::q16c) {
            document.emplace("q16b_result_sha256", std::string(64U, 'b'));
          }
        }
        const auto result = operations.execute(action, document, sink);
        ASSERT_FALSE(result.has_value());
        ASSERT_FALSE(result.errors().empty());
        const auto* expected =
            action == FixedAction::q16a
                ? (matched ? "S17-Q16A-CAPTURE-FAMILY" : "S17-Q16A-PLAN-FAMILY")
                : (matched ? "S17-Q16-RUN-FAMILY" : "S17-Q16-PLAN-FAMILY");
        EXPECT_EQ(result.errors().front().rule_id, expected)
            << mapping << " CPU " << last_cpu;
      }
    }
  }
}

TEST(Stage17FixedAction, ExpandedOrMalformedScientificInputFailsClosed) {
  LinuxFixedActionOperations operations;
  UnusedSink sink;
  const auto result = operations.execute(
      FixedAction::blinded_pilot,
      object(
          R"({"base_page_bytes":4096,"cache_line_bytes":64,"capacity":8,"command":"forbidden","d2_cache_lines":2,"offered_count":1,"package":"R0","plan_sha256":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb","run_id":"synthetic-stage17-fixed-run","runner_admission_sha256":"cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc","schedule_sha256":"dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd","seed_hex":"0000000000000000000000000000000000000000000000000000000000000000","seed_id":"SYNTHETIC-STAGE17-SEED"})"),
      sink);
  EXPECT_FALSE(result.has_value());
}

TEST(Stage17FixedAction, Q15OneShotDispatcherIsUnconditionallyRejected) {
  LinuxFixedActionOperations operations;
  UnusedSink sink;
  for (const auto action : {FixedAction::q15_r, FixedAction::q15_w}) {
    const auto result = operations.execute(action, object(R"({})"), sink);
    ASSERT_FALSE(result.has_value());
    ASSERT_FALSE(result.errors().empty());
    EXPECT_EQ(result.errors().front().rule_id, "S17-Q15-PHASE-SESSION-REQUIRED");
  }
}

} // namespace

TEST(Stage17FixedAction, Q15ProbeRejectionRetainsOriginalGatesAndMeasuredReasons) {
  using cpu_prefetch::platform::Q15ProbeKind;
  using cpu_prefetch::platform::Q15ProbePassObservation;
  using cpu_prefetch::runner::stage17::validate_q15_r_probe_evidence;
  const auto hash = cpu_prefetch::workload::sha256({});
  Q15ProbePassObservation regular{Q15ProbeKind::regular_stream,
                                  {},
                                  {hash, hash, 0, 0, 0, false},
                                  {},
                                  {},
                                  {},
                                  0,
                                  0,
                                  false,
                                  0,
                                  0,
                                  0};
  regular.kind = Q15ProbeKind::regular_stream;
  regular.before_residency.page_nodes = {0};
  regular.during_residency.page_nodes = {0};
  regular.after_residency.page_nodes = {0};
  regular.entry_cpu = regular.exit_cpu = 1;
  regular.singleton_affinity = true;
  auto pointer = regular;
  pointer.kind = Q15ProbeKind::pointer_dependent;
  pointer.integrity.exact_cycle_before_counted_pass = true;
  pointer.integrity.counted_load_count = 64;
  EXPECT_TRUE(validate_q15_r_probe_evidence(regular, pointer, 1, 0, 1, 64));
  // Each mutation violates a distinct existing acceptance condition.
  for (unsigned mutation = 0; mutation < 10; ++mutation) {
    auto rejected = pointer;
    switch (mutation) {
    case 0:
      rejected.counted.minor_faults = 3;
      break;
    case 1:
      rejected.counted.major_faults = 1;
      break;
    case 2:
      rejected.singleton_affinity = false;
      break;
    case 3:
      rejected.exit_cpu = 8;
      break;
    case 4:
      rejected.before_residency.page_nodes = {-1};
      break;
    case 5:
      rejected.during_residency.page_nodes = {1};
      break;
    case 6:
      rejected.after_residency.page_nodes.clear();
      break;
    case 7:
      rejected.integrity.final_index = 1;
      break;
    case 8:
      rejected.integrity.post_sha256 =
          cpu_prefetch::workload::sha256(std::as_bytes(std::span("changed", 7)));
      break;
    case 9:
      rejected.integrity.counted_load_count = 63;
      break;
    default:
      FAIL();
    }
    const auto result = validate_q15_r_probe_evidence(regular, rejected, 1, 0, 1, 64);
    ASSERT_FALSE(result) << mutation;
    EXPECT_EQ(result.errors().front().rule_id, "S17-Q15R-PROBE-EVIDENCE");
    const auto& message = result.errors().front().message;
    EXPECT_NE(message.find("regular_stream"), std::string::npos);
    EXPECT_NE(message.find("pointer_dependent"), std::string::npos);
    EXPECT_NE(message.find("residency_passed="), std::string::npos);
    if (mutation == 0) {
      EXPECT_NE(message.find("minor_faults=3"), std::string::npos);
    }
    if (mutation == 1) {
      EXPECT_NE(message.find("major_faults=1"), std::string::npos);
    }
  }
  regular.counted.minor_faults = 2;
  EXPECT_FALSE(validate_q15_r_probe_evidence(regular, pointer, 1, 0, 1, 64));
}
