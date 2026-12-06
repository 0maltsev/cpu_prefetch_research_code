#include "cpu_prefetch/runner/stage18_pilot_session.hpp"
#include <algorithm>
#include <bit>
#include <cstdlib>
#include <fstream>
#include <functional>
#include <gtest/gtest.h>
#include <iterator>
#include <limits>

namespace {
namespace e = cpu_prefetch::runner::stage18;
namespace p = cpu_prefetch::protocol;
auto request() -> p::json::Value::Object {
  const auto* path = std::getenv("CPU_PREFETCH_STAGE18_SOFTWARE_SESSION_REQUEST");
  if (!path)
    throw std::runtime_error("test-linked SOFTWARE request path required");
  std::ifstream in(path, std::ios::binary | std::ios::ate);
  const auto length = in.tellg();
  if (!in || length <= 0 || length > std::streamoff{16} * 1024 * 1024)
    throw std::runtime_error("bounded SOFTWARE fixture required");
  in.seekg(0);
  const std::string raw{std::istreambuf_iterator<char>(in), {}};
  auto parsed = p::json::parse(raw);
  if (!parsed || !parsed.value().as_object())
    throw std::runtime_error("SOFTWARE fixture object required");
  return *parsed.value().as_object();
}
auto family() -> const e::ExactPilotFamily& {
  static const auto stored = [] {
    auto result = e::ExactPilotFamily::parse(request());
    if (!result)
      throw std::runtime_error(result.errors().front().message);
    return result.value();
  }();
  return *stored;
}
auto text(const p::json::Value::Object& doc, const std::string& key) -> std::string {
  return *doc.at(key).as_string();
}
auto window() -> e::PilotSessionWindow {
  return {"SOFTWARE-D427",
          text(family().report(), "declaration_sha256"),
          text(family().report(), "native_request_sha256"),
          1000U,
          1000U + e::kPilotOperationalCapNs,
          96'081'000'000'000U};
}
struct Operations final : e::PilotSessionOperations {
  mutable std::optional<std::uint64_t> clock{1000U};
  std::string fault;
  std::size_t fail_at{3U}, captures{0U}, archives{0U}, restores{0U}, releases{0U},
      finishes{0U};
  std::vector<std::string> events;
  std::vector<p::RequestedHardwareState> states;
  std::optional<e::PilotCaptureOutcome> archived_outcome;
  std::optional<e::PilotEffectiveGate> validated_gate{e::PilotEffectiveGate::pass};
  std::function<void()> during_prepare;
  bool restore_ok{true}, release_ok{true};
  auto now_monotonic_ns() const noexcept -> std::optional<std::uint64_t> override {
    return clock;
  }
  void clock_fault(const std::string& point) {
    if (fault == "expire-" + point)
      clock = e::kPilotOperationalCapNs + 1000U;
    if (fault == "regress-" + point)
      clock = 999U;
    if (fault == "missing-" + point)
      clock = std::nullopt;
  }
  auto prepare(const e::PilotSessionShape& shape) -> bool override {
    events.push_back("prepare");
    EXPECT_EQ(shape.windows_and_recovery_ns, 96'080'000'000'000U);
    if (during_prepare)
      during_prepare();
    clock_fault("prepare");
    if (fault == "throw-prepare")
      throw std::runtime_error("SOFTWARE prepare failure");
    return fault != "prepare";
  }
  auto begin_plot(std::size_t i, p::RequestedHardwareState state,
                  std::uint64_t recovery) -> bool override {
    EXPECT_EQ(recovery, 60'000'000'000U);
    EXPECT_EQ(i, states.size());
    states.push_back(state);
    events.push_back("plot-" + std::to_string(i));
    if (clock)
      *clock += recovery; // Scripted clock only; never sleep or touch hardware.
    clock_fault("plot");
    if (fault == "throw-plot")
      throw std::runtime_error("SOFTWARE partial transition");
    return fault != "plot";
  }
  auto mark_attempt(std::size_t i) -> bool override {
    events.push_back("marker-" + std::to_string(i));
    clock_fault("marker");
    return fault != "marker" || i != fail_at;
  }
  auto capture(std::size_t i, const e::PilotCaptureDefinition& d)
      -> e::PilotCaptureOutcome override {
    ++captures;
    events.push_back("capture-" + std::to_string(i));
    EXPECT_EQ(d.block_ordinal(), i / 180U);
    const auto plan = d.metadata_plan();
    if (clock)
      for (const auto& phase : plan.capture.scheduled.service.session.phases)
        *clock += phase.duration_ticks / 1000U;
    clock_fault("capture");
    if (fault == "throw-capture" && i == fail_at)
      throw std::runtime_error("SOFTWARE capture exception");
    const auto count = d.sources()[1U].offered_count;
    e::PilotCaptureOutcome o{true, count, count, 0U};
    if (i == fail_at) {
      if (fault == "native")
        o.native_complete = false;
      if (fault == "full" || fault == "full-no-feedback") {
        o.measurement_full = 1U;
        --o.measurement_accepted;
      }
      if (fault == "count")
        ++o.measurement_offered;
      if (fault == "accepted")
        --o.measurement_accepted;
      if (fault == "overflow") {
        o.measurement_offered = std::numeric_limits<std::uint64_t>::max();
        o.measurement_accepted = o.measurement_offered;
        o.measurement_full = 1U;
      }
    }
    return o;
  }
  auto archive(std::size_t i, const std::optional<e::PilotCaptureOutcome>& outcome)
      -> e::PilotArchiveOutcome override {
    ++archives;
    archived_outcome = outcome;
    events.push_back("archive-" + std::to_string(i));
    clock_fault("archive");
    validated_gate = e::PilotEffectiveGate::pass;
    if (i == fail_at) {
      if (fault == "late-low" || fault == "low" || fault == "unretained-low")
        validated_gate = e::PilotEffectiveGate::fail;
      if (fault == "unresolved")
        validated_gate = e::PilotEffectiveGate::unresolved;
      if (fault == "missing-feedback" || fault == "full-no-feedback")
        validated_gate.reset();
      if (fault == "gate")
        validated_gate = std::bit_cast<e::PilotEffectiveGate>(std::uint8_t{255U});
    }
    if (fault == "throw-archive" && i == fail_at)
      throw std::runtime_error("SOFTWARE custody exception");
    auto reconciled = outcome;
    if (i == fail_at && reconciled.has_value()) {
      if (fault == "feedback-count")
        ++reconciled->measurement_offered;
      if (fault == "feedback-incomplete")
        reconciled->native_complete = false;
      if (fault == "feedback-absent")
        reconciled.reset();
    }
    return {i != fail_at || (fault != "archive" && fault != "unretained-low"),
            validated_gate, reconciled};
  }
  auto restore_plot() noexcept -> bool override {
    ++restores;
    events.push_back("restore");
    clock_fault("restore");
    return restore_ok && fault != "restore";
  }
  auto release_contexts() noexcept -> bool override {
    ++releases;
    events.push_back("release");
    clock_fault("release");
    return release_ok && fault != "release";
  }
  auto finish(const e::PilotSessionResult& result) -> bool override {
    ++finishes;
    events.push_back("finish");
    EXPECT_TRUE(result.cleanup_attempted);
    clock_fault("finish");
    if (fault == "throw-finish")
      throw std::runtime_error("SOFTWARE final retention exception");
    return fault != "finish";
  }
};
auto run(Operations& ops) -> e::PilotSessionResult {
  const auto result = e::run_pilot_session(family(), window(), ops);
  if (!result)
    throw std::runtime_error(result.errors().front().message);
  return result.value();
}
TEST(Stage18Session, Full1440AndSixteenWholePlotsPreserveBothBlockOrders) {
  Operations ops;
  const auto r = run(ops);
  EXPECT_EQ(r.stop, e::PilotSessionStop::complete);
  EXPECT_EQ(r.completed, 1440U);
  EXPECT_EQ(r.attempted, 1440U);
  EXPECT_EQ(r.retained, 1440U);
  EXPECT_EQ(r.analyzed, 1440U);
  EXPECT_EQ(r.restoration_attempts, 16U);
  EXPECT_EQ(ops.states.size(), 16U);
  constexpr std::array<unsigned, 8U> first{0U, 1U, 1U, 0U, 1U, 0U, 0U, 1U};
  for (std::size_t i = 0U; i < 8U; ++i) {
    const auto expected =
        first[i] == 0U ? p::RequestedHardwareState::h0 : p::RequestedHardwareState::h1;
    EXPECT_EQ(ops.states[i * 2U], expected);
    EXPECT_NE(ops.states[i * 2U], ops.states[i * 2U + 1U]);
  }
  EXPECT_TRUE(r.restoration_verified && r.cleanup_verified &&
              r.final_publication_succeeded);
  EXPECT_FALSE(r.clock_or_deadline_failed || r.archive_failed);
  EXPECT_EQ(ops.events[1U], "plot-0");
  const auto boundary = std::find(ops.events.begin(), ops.events.end(), "plot-1");
  ASSERT_NE(boundary, ops.events.end());
  EXPECT_EQ(*(boundary - 1), "restore");
  EXPECT_EQ(*(boundary - 2), "archive-89");
  EXPECT_EQ(*(boundary + 1), "marker-90");
  EXPECT_EQ(ops.events[ops.events.size() - 3U], "restore");
  EXPECT_EQ(ops.events[ops.events.size() - 2U], "release");
  EXPECT_EQ(ops.events.back(), "finish");
}
TEST(Stage18Session, EverySharedContextHasThirtyPairedUsesAndFixedWindowFloor) {
  const auto shape = e::describe_pilot_session(family(), window());
  ASSERT_TRUE(shape);
  std::array<std::size_t, 48U> uses{};
  for (const auto i : shape.value().shared_contexts)
    ++uses[i];
  for (const auto n : uses)
    EXPECT_EQ(n, 30U);
  EXPECT_EQ(shape.value().windows_and_recovery_ns, 96'080'000'000'000U);
}
TEST(Stage18Session,
     MismatchedBindingsMissingBudgetOrShortWindowRejectBeforeCallbacks) {
  for (unsigned bad = 0U; bad < 7U; ++bad) {
    auto w = window();
    switch (bad) {
    case 0U:
      w.session_id.clear();
      break;
    case 1U:
      w.declaration_sha256.assign(64U, 'b');
      break;
    case 2U:
      w.exact_request_sha256.assign(64U, 'b');
      break;
    case 3U:
      --w.end_monotonic_ns;
      break;
    case 4U:
      w.prospective_runtime_ns = 0U;
      break;
    case 5U:
      w.prospective_runtime_ns = 96'080'000'000'000U - 1U;
      break;
    case 6U:
      w.prospective_runtime_ns = e::kPilotOperationalCapNs + 1U;
      break;
    default:
      break;
    }
    Operations ops;
    EXPECT_FALSE(e::run_pilot_session(family(), w, ops));
    EXPECT_TRUE(ops.events.empty());
  }
}
TEST(Stage18Session, ExpiredMissingRegressedAndInsufficientInitialWindowsDoNoWork) {
  for (unsigned bad = 0U; bad < 4U; ++bad) {
    Operations ops;
    if (bad == 0U)
      ops.clock = std::nullopt;
    if (bad == 1U)
      ops.clock = 999U;
    if (bad == 2U)
      ops.clock = window().end_monotonic_ns;
    if (bad == 3U)
      ops.clock = window().end_monotonic_ns - 1U;
    const auto r = run(ops);
    EXPECT_EQ(r.stop, e::PilotSessionStop::window_failed);
    EXPECT_TRUE(r.clock_or_deadline_failed);
    EXPECT_TRUE(ops.events.empty());
  }
}
TEST(Stage18Session, PreparationAndPartialPlotFailuresStillCleanAndRestoreOnce) {
  for (const auto* fault : {"prepare", "throw-prepare", "plot", "throw-plot"}) {
    Operations ops;
    ops.fault = fault;
    const auto r = run(ops);
    EXPECT_NE(r.stop, e::PilotSessionStop::complete);
    EXPECT_EQ(r.attempted, 0U);
    EXPECT_EQ(ops.releases, 1U);
    EXPECT_EQ(ops.finishes, 1U);
    EXPECT_EQ(ops.restores, std::string(fault).ends_with("plot") ? 1U : 0U);
  }
}
TEST(Stage18Session, FullKnownLowAndNativeFailureRetainFailedPrefixWithoutRetry) {
  for (const auto* fault : {"full", "low", "native"}) {
    Operations ops;
    ops.fault = fault;
    const auto r = run(ops);
    EXPECT_EQ(r.stop, ops.fault == "native"
                          ? e::PilotSessionStop::capture_failed
                          : e::PilotSessionStop::measurement_gate_failed);
    EXPECT_EQ(r.attempted, 4U);
    EXPECT_EQ(r.completed, 3U);
    EXPECT_EQ(r.retained, 4U);
    EXPECT_EQ(ops.archives, 4U);
    EXPECT_EQ(ops.restores, 1U);
    EXPECT_TRUE(r.cleanup_verified);
  }
}
TEST(Stage18Session, UndefinedEffectiveCountRemainsUnresolvedWithoutTopUp) {
  Operations ops;
  ops.fault = "unresolved";
  const auto r = run(ops);
  EXPECT_EQ(r.stop, e::PilotSessionStop::complete);
  EXPECT_EQ(r.attempted, 1440U);
  EXPECT_EQ(r.unresolved, 1U);
}
TEST(Stage18Session, InvalidCountsAndOverflowRetainThenStop) {
  for (const auto* fault : {"count", "accepted", "overflow"}) {
    Operations ops;
    ops.fault = fault;
    const auto r = run(ops);
    EXPECT_EQ(r.stop, e::PilotSessionStop::counts_invalid);
    EXPECT_EQ(r.retained, 4U);
    EXPECT_EQ(ops.captures, 4U);
  }
}
TEST(Stage18Session, CaptureExceptionsArchiveUnknownOnceThenRestore) {
  Operations ops;
  ops.fault = "throw-capture";
  const auto r = run(ops);
  EXPECT_EQ(r.stop, e::PilotSessionStop::exception);
  EXPECT_EQ(r.attempted, 4U);
  EXPECT_EQ(ops.archives, 4U);
  EXPECT_FALSE(ops.archived_outcome.has_value());
  EXPECT_EQ(ops.restores, 1U);
  EXPECT_TRUE(r.cleanup_verified);
}
TEST(Stage18Session, FailedOrThrowingArchivesNeverPermitAnotherCapture) {
  for (const auto* fault : {"archive", "throw-archive"}) {
    Operations ops;
    ops.fault = fault;
    const auto r = run(ops);
    EXPECT_EQ(r.stop, e::PilotSessionStop::archive_failed);
    EXPECT_EQ(ops.captures, 4U);
    EXPECT_EQ(ops.archives, 4U);
    EXPECT_EQ(r.retained, 3U);
    EXPECT_TRUE(r.archive_failed && r.cleanup_verified);
  }
}
TEST(Stage18Session, MarkerFailureDoesNotInventCaptureOrSkipRestoration) {
  Operations ops;
  ops.fault = "marker";
  const auto r = run(ops);
  EXPECT_EQ(r.stop, e::PilotSessionStop::marker_failed);
  EXPECT_EQ(ops.captures, 3U);
  EXPECT_EQ(ops.archives, 3U);
  EXPECT_EQ(ops.restores, 1U);
}
TEST(Stage18Session, RestoreCleanupAndFinalPublicationFailuresRemainExplicit) {
  for (const auto* fault : {"restore", "release", "finish", "throw-finish"}) {
    Operations ops;
    ops.fault = fault;
    const auto r = run(ops);
    EXPECT_NE(r.stop, e::PilotSessionStop::complete);
    EXPECT_EQ(ops.releases, 1U);
    EXPECT_EQ(ops.finishes, 1U);
    if (ops.fault == "restore") {
      EXPECT_EQ(r.stop, e::PilotSessionStop::restoration_failed);
      EXPECT_EQ(ops.captures, 90U);
      EXPECT_EQ(ops.restores, 1U);
      EXPECT_FALSE(r.restoration_verified);
    }
    if (ops.fault == "release") {
      EXPECT_FALSE(r.cleanup_verified);
    }
    if (ops.fault.ends_with("finish")) {
      EXPECT_FALSE(r.final_publication_succeeded);
    }
  }
}
TEST(Stage18Session, DeadlineAndClockFailureAtEveryBoundaryStopButKeepExitWork) {
  for (const auto* point : {"prepare", "plot", "marker", "capture", "archive",
                            "restore", "release", "finish"}) {
    for (const auto* kind : {"expire-", "regress-", "missing-"}) {
      Operations ops;
      ops.fault = std::string(kind) + point;
      const auto r = run(ops);
      EXPECT_EQ(r.stop, e::PilotSessionStop::window_failed) << ops.fault;
      EXPECT_TRUE(r.clock_or_deadline_failed) << ops.fault;
      EXPECT_EQ(ops.archives, ops.captures) << ops.fault;
      EXPECT_EQ(ops.releases, 1U);
      EXPECT_EQ(ops.finishes, 1U);
    }
  }
}
TEST(Stage18Session, CallerWindowMutationCannotResetValidatedDeadline) {
  auto w = window();
  Operations ops;
  ops.during_prepare = [&] {
    w.end_monotonic_ns = 0U;
    w.start_monotonic_ns = 0U;
  };
  const auto r = e::run_pilot_session(family(), w, ops);
  ASSERT_TRUE(r);
  EXPECT_EQ(r.value().stop, e::PilotSessionStop::complete);
  EXPECT_EQ(ops.captures, 1440U);
}
TEST(Stage18Session, PlotBlockAndTerminalGateFailuresKeepExactRetainedPrefix) {
  for (const auto ordinal : {89U, 90U, 179U, 180U, 1439U}) {
    Operations ops;
    ops.fault = "full";
    ops.fail_at = ordinal;
    const auto r = run(ops);
    EXPECT_EQ(r.stop, e::PilotSessionStop::measurement_gate_failed);
    EXPECT_EQ(r.completed, ordinal);
    EXPECT_EQ(r.attempted, ordinal + 1U);
    EXPECT_EQ(r.retained, ordinal + 1U);
    EXPECT_EQ(r.restoration_attempts, ordinal / 90U + 1U);
  }
}
TEST(Stage18Session, SecondaryExitFailuresDoNotHideTheOriginalMeasurementFailure) {
  Operations ops;
  ops.fault = "full";
  ops.restore_ok = false;
  ops.release_ok = false;
  const auto r = run(ops);
  EXPECT_EQ(r.stop, e::PilotSessionStop::measurement_gate_failed);
  EXPECT_EQ(r.retained, 4U);
  EXPECT_FALSE(r.restoration_verified);
  EXPECT_FALSE(r.cleanup_verified);
  EXPECT_EQ(ops.finishes, 1U);
}
TEST(Stage18Session, EmptyRequiredMeasurementRejectsBeforeAnySessionCallback) {
  auto input = request();
  auto sources = *input.at("source_bindings").as_array();
  auto row = *sources.at(1U).as_object();
  const p::json::Value zero(
      p::json::Number{p::json::Number::Kind::unsigned_integer, "0", std::uint64_t{0U}});
  row.at("offered_count") = zero;
  row.at("size_bytes") = zero;
  sources.at(1U) = p::json::Value(std::move(row));
  input.at("source_bindings") = p::json::Value(std::move(sources));
  const auto incompatible = e::ExactPilotFamily::parse(std::move(input));
  ASSERT_TRUE(incompatible);
  Operations ops;
  auto w = window();
  w.exact_request_sha256 =
      text(incompatible.value()->report(), "native_request_sha256");
  EXPECT_FALSE(e::run_pilot_session(*incompatible.value(), w, ops));
  EXPECT_TRUE(ops.events.empty());
}
TEST(Stage18Session, LowEffectiveCountDiscoveredInArchiveStopsBeforeNextCapture) {
  Operations ops;
  ops.fault = "late-low";
  const auto r = run(ops);
  EXPECT_EQ(r.stop, e::PilotSessionStop::measurement_gate_failed);
  EXPECT_EQ(r.completed, 3U);
  EXPECT_EQ(ops.captures, 4U);
  EXPECT_EQ(ops.archives, 4U);
  EXPECT_EQ(r.analyzed, 4U);
}
TEST(Stage18Session, MissingAndInvalidAnalysisAreNotUnresolvedEstimates) {
  for (const auto* fault : {"missing-feedback", "gate"}) {
    Operations ops;
    ops.fault = fault;
    const auto r = run(ops);
    EXPECT_EQ(r.stop, e::PilotSessionStop::validation_failed);
    EXPECT_TRUE(r.validation_failed);
    EXPECT_EQ(r.completed, 3U);
    EXPECT_EQ(r.analyzed, 3U);
    EXPECT_EQ(r.retained, 4U);
    EXPECT_EQ(r.unresolved, 0U);
    EXPECT_EQ(ops.captures, 4U);
    EXPECT_EQ(ops.archives, 4U);
    EXPECT_EQ(ops.restores, 1U);
  }
}
TEST(Stage18Session, UnretainedFeedbackCannotMasqueradeAsAValidatedLowCount) {
  Operations ops;
  ops.fault = "unretained-low";
  const auto r = run(ops);
  EXPECT_EQ(r.stop, e::PilotSessionStop::archive_failed);
  EXPECT_EQ(r.analyzed, 3U);
  EXPECT_EQ(r.retained, 3U);
  EXPECT_EQ(ops.captures, 4U);
  EXPECT_TRUE(r.archive_failed);
}
TEST(Stage18Session, KnownFullStopsEvenWhenValidationFeedbackIsMissing) {
  Operations ops;
  ops.fault = "full-no-feedback";
  const auto r = run(ops);
  EXPECT_EQ(r.stop, e::PilotSessionStop::measurement_gate_failed);
  EXPECT_TRUE(r.validation_failed);
  EXPECT_EQ(r.analyzed, 3U);
  EXPECT_EQ(r.retained, 4U);
  EXPECT_EQ(ops.captures, 4U);
}
TEST(Stage18Session, TerminalMissingFeedbackCannotCompleteTheFamily) {
  Operations ops;
  ops.fault = "missing-feedback";
  ops.fail_at = 1439U;
  const auto r = run(ops);
  EXPECT_EQ(r.stop, e::PilotSessionStop::validation_failed);
  EXPECT_EQ(r.completed, 1439U);
  EXPECT_EQ(r.analyzed, 1439U);
  EXPECT_EQ(r.retained, 1440U);
  EXPECT_EQ(ops.captures, 1440U);
  EXPECT_TRUE(r.restoration_verified && r.cleanup_verified);
}
TEST(Stage18Session, NativeFailureCannotBeValidatedByAPassingArchiveGate) {
  Operations ops;
  ops.fault = "native";
  const auto r = run(ops);
  EXPECT_EQ(r.stop, e::PilotSessionStop::capture_failed);
  EXPECT_EQ(r.analyzed, 3U);
  EXPECT_EQ(r.retained, 4U);
  EXPECT_EQ(ops.captures, 4U);
}
TEST(Stage18Session, AnalysisCountsMustMatchNativeFactsBeforeContinuation) {
  for (const auto* fault :
       {"feedback-count", "feedback-incomplete", "feedback-absent"}) {
    Operations ops;
    ops.fault = fault;
    const auto r = run(ops);
    EXPECT_EQ(r.stop, e::PilotSessionStop::validation_failed);
    EXPECT_TRUE(r.validation_failed);
    EXPECT_EQ(r.completed, 3U);
    EXPECT_EQ(r.analyzed, 3U);
    EXPECT_EQ(r.retained, 4U);
    EXPECT_EQ(ops.captures, 4U);
  }
}
} // namespace
