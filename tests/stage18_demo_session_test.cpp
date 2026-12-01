#include "cpu_prefetch/runner/stage18_pilot_session.hpp"
#include <cstdlib>
#include <fstream>
#include <gtest/gtest.h>
#include <iterator>

namespace {
namespace s = cpu_prefetch::runner::stage18;
namespace p = cpu_prefetch::protocol;
auto family() -> const s::ExactPilotFamily& {
  static const auto stored = [] {
    const auto* path = std::getenv("CPU_PREFETCH_STAGE18_DEMO_SOFTWARE_REQUEST");
    if (!path)
      throw std::runtime_error("SOFTWARE request path required");
    std::ifstream in(path, std::ios::binary);
    const std::string raw{std::istreambuf_iterator<char>(in), {}};
    auto parsed = p::json::parse(raw);
    if (!parsed || !parsed.value().as_object())
      throw std::runtime_error("SOFTWARE request object required");
    auto result = s::ExactPilotFamily::parse(*parsed.value().as_object());
    if (!result)
      throw std::runtime_error(result.errors().front().message);
    return result.value();
  }();
  return *stored;
}
auto window() -> s::PilotSessionWindow {
  const auto& r = family().report();
  return {"SOFTWARE-DEMO-SESSION",
          *r.at("declaration_sha256").as_string(),
          *r.at("native_request_sha256").as_string(),
          1000U,
          1000U + family().shape().operational_cap_ns,
          2500'000'000'000U};
}
struct Operations final : s::PilotSessionOperations {
  std::size_t captures{0U}, archives{0U}, plots{0U}, restores{0U}, cleanup{0U};
  std::size_t fault_at{7U};
  bool full{false}, native_failure{false}, bad_counts{false}, custody_failure{false},
      malformed_analysis{false}, missing_gate{false}, restore_failure{false};
  s::PilotEffectiveGate gate{s::PilotEffectiveGate::fail};
  std::vector<s::PilotEffectiveGate> retained_gates;
  std::vector<p::RequestedHardwareState> states;
  auto now_monotonic_ns() const noexcept -> std::optional<std::uint64_t> override {
    return 1000U;
  }
  auto prepare(const s::PilotSessionShape& shape) -> bool override {
    EXPECT_EQ(shape.windows_and_recovery_ns, 2400'000'000'000U);
    return true;
  }
  auto begin_plot(std::size_t ordinal, p::RequestedHardwareState state,
                  std::uint64_t recovery) -> bool override {
    EXPECT_EQ(ordinal, plots++);
    EXPECT_EQ(recovery, 60'000'000'000U);
    states.push_back(state);
    return true;
  }
  auto mark_attempt(std::size_t ordinal) -> bool override {
    EXPECT_EQ(ordinal, captures);
    return true;
  }
  auto capture(std::size_t ordinal, const s::PilotCaptureDefinition& d)
      -> s::PilotCaptureOutcome override {
    ++captures;
    const auto offered = d.sources()[1U].offered_count;
    const auto lost = full && ordinal == fault_at ? 1U : 0U;
    return {!(native_failure && ordinal == fault_at), offered,
            offered - lost + (bad_counts && ordinal == fault_at ? 1U : 0U), lost};
  }
  auto archive(std::size_t ordinal, const std::optional<s::PilotCaptureOutcome>& o)
      -> s::PilotArchiveOutcome override {
    ++archives;
    retained_gates.push_back(gate); // Preserve FAIL/UNRESOLVED; never promote to PASS.
    if (custody_failure && ordinal == fault_at)
      return {};
    auto analyzed = o;
    if (analyzed.has_value() && malformed_analysis && ordinal == fault_at)
      ++analyzed->measurement_accepted;
    return {true,
            missing_gate && ordinal == fault_at
                ? std::optional<s::PilotEffectiveGate>{}
                : std::optional{s::PilotEffectiveGate{gate}},
            analyzed};
  }
  auto restore_plot() noexcept -> bool override {
    ++restores;
    return !restore_failure;
  }
  auto release_contexts() noexcept -> bool override {
    ++cleanup;
    return true;
  }
  auto finish(const s::PilotSessionResult&) -> bool override { return true; }
};
TEST(Stage18DemoSession, ExactShapeAndFourDayWindowWithoutExecutionAuthority) {
  EXPECT_EQ(family().profile(), s::PilotFamilyProfile::exploratory_demo360);
  const auto shape = family().shape();
  EXPECT_EQ(shape.blocks, 2U);
  EXPECT_EQ(shape.captures, 360U);
  EXPECT_EQ(shape.sources, 72U);
  EXPECT_EQ(shape.contexts, 12U);
  EXPECT_EQ(shape.plots, 4U);
  EXPECT_FALSE(shape.primary_effective_count_is_stopping);
  EXPECT_FALSE(family().definition(360U));
  EXPECT_FALSE(*family().report().at("execution_authority").as_bool());
  EXPECT_TRUE(s::describe_pilot_session(family(), window()));
  auto wrong = window();
  wrong.end_monotonic_ns = wrong.start_monotonic_ns + s::kPilotOperationalCapNs;
  EXPECT_FALSE(s::describe_pilot_session(family(), wrong));
  wrong = window();
  wrong.prospective_runtime_ns = 2399'000'000'000U;
  EXPECT_FALSE(s::describe_pilot_session(family(), wrong));
}
TEST(Stage18DemoSession, LowEffectiveCountsRetainedWithoutStoppingOrRelabelling) {
  Operations ops;
  const auto result = s::run_pilot_session(family(), window(), ops);
  ASSERT_TRUE(result);
  EXPECT_EQ(result.value().stop, s::PilotSessionStop::complete);
  EXPECT_EQ(result.value().completed, 360U);
  EXPECT_EQ(result.value().retained, 360U);
  EXPECT_EQ(result.value().analyzed, 360U);
  EXPECT_EQ(ops.captures, 360U);
  EXPECT_EQ(ops.retained_gates, std::vector(360U, s::PilotEffectiveGate::fail));
  EXPECT_EQ(ops.plots, 4U);
  EXPECT_EQ(ops.restores, 4U);
  EXPECT_EQ(ops.cleanup, 1U);
  ASSERT_EQ(ops.states.size(), 4U);
  EXPECT_EQ(ops.states[0U], ops.states[3U]);
  EXPECT_EQ(ops.states[1U], ops.states[2U]);
  EXPECT_NE(ops.states[0U], ops.states[1U]);
}
TEST(Stage18DemoSession, UndefinedEffectiveCountsRetainedWithoutRetry) {
  Operations ops;
  ops.gate = s::PilotEffectiveGate::unresolved;
  const auto result = s::run_pilot_session(family(), window(), ops);
  ASSERT_TRUE(result);
  EXPECT_EQ(result.value().stop, s::PilotSessionStop::complete);
  EXPECT_EQ(result.value().unresolved, 360U);
  EXPECT_EQ(ops.captures, 360U);
}
TEST(Stage18DemoSession, MeasurementLossStillStopsAtFirstFailureAndRestores) {
  Operations ops;
  ops.full = true;
  const auto result = s::run_pilot_session(family(), window(), ops);
  ASSERT_TRUE(result);
  EXPECT_EQ(result.value().stop, s::PilotSessionStop::measurement_gate_failed);
  EXPECT_EQ(result.value().completed, 7U);
  EXPECT_EQ(ops.captures, 8U);
  EXPECT_EQ(ops.archives, 8U);
  EXPECT_EQ(ops.restores, 1U);
  EXPECT_EQ(ops.cleanup, 1U);
}
TEST(Stage18DemoSession, CorrectnessCustodyAndAnalysisFailuresStillStop) {
  for (const auto kind : {0, 1, 2, 3, 4}) {
    Operations ops;
    ops.native_failure = kind == 0;
    ops.bad_counts = kind == 1;
    ops.custody_failure = kind == 2;
    ops.malformed_analysis = kind == 3;
    ops.missing_gate = kind == 4;
    const auto result = s::run_pilot_session(family(), window(), ops);
    ASSERT_TRUE(result);
    EXPECT_NE(result.value().stop, s::PilotSessionStop::complete);
    EXPECT_EQ(result.value().completed, 7U);
    EXPECT_EQ(ops.captures, 8U);
    EXPECT_EQ(ops.archives, 8U);
    EXPECT_EQ(ops.restores, 1U);
    EXPECT_EQ(ops.cleanup, 1U);
  }
}
TEST(Stage18DemoSession, FailedRestorationPreventsNextPlot) {
  Operations ops;
  ops.restore_failure = true;
  const auto result = s::run_pilot_session(family(), window(), ops);
  ASSERT_TRUE(result);
  EXPECT_EQ(result.value().stop, s::PilotSessionStop::restoration_failed);
  EXPECT_EQ(ops.captures, 90U);
  EXPECT_EQ(ops.plots, 1U);
  EXPECT_EQ(ops.restores, 1U);
  EXPECT_EQ(ops.cleanup, 1U);
}
} // namespace
