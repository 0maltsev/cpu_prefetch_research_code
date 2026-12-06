#include <gtest/gtest.h>

#include "cpu_prefetch/protocol/json.hpp"
#include "cpu_prefetch/qualification/q15_clock_pair_qualification.hpp"
#include "cpu_prefetch/timing/cross_core_exchange.hpp"

#include <algorithm>
#include <array>
#include <chrono>
#include <future>
#include <latch>
#include <limits>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

namespace {

using cpu_prefetch::qualification::ClockPairQualificationCounts;
using cpu_prefetch::qualification::ClockPairQualificationResult;
using cpu_prefetch::qualification::run_clock_pair_qualification;
using cpu_prefetch::qualification::write_clock_pair_cross_core_diagnostics;
using cpu_prefetch::runner::WorkerPair;
namespace detail = cpu_prefetch::qualification::detail;
namespace timing = cpu_prefetch::timing;
namespace json = cpu_prefetch::protocol::json;

template <typename Value>
[[nodiscard]] auto require_optional(const std::optional<Value>& value) -> const Value& {
  if (!value.has_value()) {
    throw std::logic_error("required clock qualification observation is absent");
  }
  return value.value();
}

// These local integration tests require CPUs 0, 1 and 8 in the allowed affinity
// set. CPU availability alone supplies no stand or scientific qualification.
// kQualificationPrimeReadCount/kQualificationDeltaCount/
// kCrossCoreExchangeCountPerWindow/kMinimumCrossCoreWindowStartSpanNanoseconds
// are frozen constants baked directly into evaluate_clock_sequence/
// evaluate_cross_core_direction's own sample-count and window-span checks
// (not parameterized by ClockPairQualificationCounts), so a reduced scale
// here can never make `.passes`, `.prime_count_passes`,
// `.accepted_policy_sample_count`, or `.window_span_passes` true -- this
// test verifies the real, concurrent, real-clock mechanism is correct (zero
// call/timespec failures, zero causal regressions, affinity held throughout,
// and a genuinely bracketed, nonempty clock-offset interval per window),
// not that reduced-scale evidence would satisfy the accepted production
// thresholds. Only a run at kAcceptedClockPairQualificationCounts on the
// accepted stand can do that.
constexpr ClockPairQualificationCounts kReducedCounts{
    /*prime_read_count=*/1'000U,
    /*delta_count=*/5'000U,
    /*window_count=*/3U,
    /*exchanges_per_window=*/200U,
    /*minimum_window_start_span_nanoseconds=*/200'000'000U,
};

TEST(Q15ClockPairQualification, ExchangeConversionUsesSharedOriginAndPicoseconds) {
  constexpr auto origin = std::numeric_limits<std::uint64_t>::max() - 1'000U;
  const auto converted = detail::relative_exchange_picoseconds(
      timing::CrossCoreExchangeSample{origin + 11U, origin + 23U, origin + 24U,
                                      origin + 37U},
      {origin});
  ASSERT_TRUE(converted.has_value());
  EXPECT_EQ(converted->request_send, 11'000U);
  EXPECT_EQ(converted->request_receive, 23'000U);
  EXPECT_EQ(converted->response_send, 24'000U);
  EXPECT_EQ(converted->response_receive, 37'000U);
}

TEST(Q15ClockPairQualification, ExchangeConversionChecksEveryTimestamp) {
  constexpr std::uint64_t origin = 100U;
  constexpr auto maximum_delta = std::numeric_limits<std::uint64_t>::max() / 1'000U;
  const auto boundary = detail::relative_exchange_picoseconds(
      timing::CrossCoreExchangeSample{origin + maximum_delta, origin + maximum_delta,
                                      origin + maximum_delta, origin + maximum_delta},
      {origin});
  ASSERT_TRUE(boundary.has_value());
  EXPECT_EQ(boundary->response_receive, maximum_delta * 1'000U);
  for (std::size_t field = 0U; field < 4U; ++field) {
    auto overflow = timing::CrossCoreExchangeSample{origin, origin, origin, origin};
    auto before_origin = overflow;
    const std::array overflow_fields{&overflow.request_send, &overflow.request_receive,
                                     &overflow.response_send,
                                     &overflow.response_receive};
    const std::array before_fields{
        &before_origin.request_send, &before_origin.request_receive,
        &before_origin.response_send, &before_origin.response_receive};
    *overflow_fields[field] = origin + maximum_delta + 1U;
    *before_fields[field] = origin - 1U;
    EXPECT_FALSE(detail::relative_exchange_picoseconds(overflow, {origin}).has_value());
    EXPECT_FALSE(
        detail::relative_exchange_picoseconds(before_origin, {origin}).has_value());
  }
  EXPECT_FALSE(
      detail::relative_exchange_picoseconds(std::nullopt, {origin}).has_value());
}

[[nodiscard]] auto synthetic_direction() -> detail::ClockDirectionCapture {
  detail::ClockDirectionCapture capture{
      {0U, 30'000'000'000U, 60'000'000'000U},
      std::vector<std::vector<timing::CrossCoreExchangeSample>>(3U)};
  for (std::size_t window = 0U; window < 3U; ++window) {
    capture.record_exchange(
        timing::CrossCoreExchangeSample{1'010U, 1'030U, 1'040U, 1'060U}, {1'000U},
        window);
  }
  return capture;
}

TEST(Q15ClockPairQualification, ConvertedIntervalsRetainPublishedPicosecondSemantics) {
  const auto capture = synthetic_direction();
  const auto evidence =
      detail::evaluate_captured_clock_pair(capture, capture, true, true);
  ASSERT_TRUE(evidence.has_value());
  const auto& interval = evidence->producer_to_consumer.windows.front();
  EXPECT_EQ(interval.lower_picoseconds, -20'000);
  EXPECT_EQ(interval.upper_picoseconds, 20'000);
  EXPECT_EQ(interval.width_picoseconds, 40'000U);
  EXPECT_TRUE(evidence->producer_to_consumer.interval_limits_pass);
  EXPECT_FALSE(evidence->passes);
}

TEST(Q15ClockPairQualification, DelayedFirstWindowAnchorsLaterStartsToActualCapture) {
  auto capture = synthetic_direction();
  constexpr std::uint64_t phase_start = 1'000'000'000U;
  constexpr std::uint64_t first_delay = 10'000'000U;
  constexpr std::uint64_t spacing = 30'000'000'000U;
  EXPECT_EQ(capture.window_target(0U, spacing, phase_start), phase_start);
  capture.starts[0] = phase_start + first_delay;
  capture.starts[1] = capture.window_target(1U, spacing, phase_start);
  capture.starts[2] = capture.window_target(2U, spacing, phase_start);
  EXPECT_EQ(capture.starts[1], 31'010'000'000U);
  EXPECT_EQ(capture.starts[2], 61'010'000'000U);
  const auto evidence =
      detail::evaluate_captured_clock_pair(capture, capture, true, true);
  ASSERT_TRUE(evidence.has_value());
  EXPECT_TRUE(evidence->producer_to_consumer.window_span_passes);
  EXPECT_TRUE(evidence->consumer_to_producer.window_span_passes);
  EXPECT_EQ(capture.starts.back() - capture.starts.front(), 60'000'000'000U);
}

TEST(Q15ClockPairQualification, UndelayedFirstWindowRetainsNominalTargets) {
  auto capture = synthetic_direction();
  constexpr std::uint64_t phase_start = 1'000'000'000U;
  constexpr std::uint64_t spacing = 100'000'000U;
  capture.starts[0] = phase_start;
  EXPECT_EQ(capture.window_target(0U, spacing, phase_start), 1'000'000'000U);
  EXPECT_EQ(capture.window_target(1U, spacing, phase_start), 1'100'000'000U);
  EXPECT_EQ(capture.window_target(2U, spacing, phase_start), 1'200'000'000U);
}

[[nodiscard]] auto synthetic_pair_result() -> ClockPairQualificationResult {
  const auto capture = synthetic_direction();
  ClockPairQualificationResult result{};
  result.cross_core =
      detail::evaluate_captured_clock_pair(capture, capture, true, true);
  result.producer_to_consumer_window_starts_nanoseconds = capture.starts;
  result.consumer_to_producer_window_starts_nanoseconds = capture.starts;
  return result;
}

TEST(Q15ClockPairQualification, CrossCoreDiagnosticsRetainWindowStartsAndGateDetails) {
  auto result = synthetic_pair_result();
  ASSERT_TRUE(result.cross_core.has_value());
  auto& forward = result.cross_core->producer_to_consumer;
  forward.windows[1] = {-120'000, 80'000, 200'000U, -40'000, true, false, true};
  forward.interval_limits_pass = false;
  forward.limits_pass = false;
  std::ostringstream output;
  write_clock_pair_cross_core_diagnostics(output, result);
  const auto text = output.str();
  for (const auto* expected :
       {"cross_core direction=producer_to_consumer",
        "cross_core direction=consumer_to_producer", "exchange_count_per_window=1",
        "causal_regressions=0", "accepted_policy_sample_count=0",
        "window_start_span_nanoseconds=60000000000", "window_span_passes=1",
        "interval_limits_pass=0", "midpoint_range_twice_picoseconds=0",
        "midpoint_drift_passes=1", "limits_pass=0", "passes=0",
        "window=1 exchange_count=1 start_absolute_nanoseconds=30000000000",
        "window=2 exchange_count=1 start_absolute_nanoseconds=60000000000",
        "lower_picoseconds=-120000 upper_picoseconds=80000 width_picoseconds=200000",
        "midpoint_twice_picoseconds=-40000 interval_nonempty=1 bounds_pass=0 "
        "width_pass=1"}) {
    EXPECT_NE(text.find(expected), std::string::npos) << expected;
  }
  EXPECT_EQ(std::count(text.begin(), text.end(), '\n'), 8);
}

TEST(Q15ClockPairQualification, MaximumCrossCoreDiagnosticsFitReservedConsoleHeadroom) {
  auto result = synthetic_pair_result();
  ASSERT_TRUE(result.cross_core.has_value());
  constexpr auto maximum = std::numeric_limits<std::uint64_t>::max();
  result.producer_to_consumer_window_starts_nanoseconds = {0U, maximum, maximum};
  result.consumer_to_producer_window_starts_nanoseconds = {0U, maximum, maximum};
  for (auto* direction : {&result.cross_core->producer_to_consumer,
                          &result.cross_core->consumer_to_producer}) {
    direction->exchange_count_per_window = std::numeric_limits<std::size_t>::max();
    direction->causal_regressions = std::numeric_limits<std::size_t>::max();
    direction->midpoint_range_twice_picoseconds = maximum;
    for (auto& window : direction->windows) {
      window.lower_picoseconds = std::numeric_limits<std::int64_t>::min();
      window.upper_picoseconds = std::numeric_limits<std::int64_t>::max();
      window.width_picoseconds = maximum;
      window.midpoint_twice_picoseconds = std::numeric_limits<std::int64_t>::min();
    }
  }
  std::ostringstream output;
  write_clock_pair_cross_core_diagnostics(output, result);
  const auto text = output.str();
  EXPECT_NE(text.find("window_start_span_nanoseconds=18446744073709551615"),
            std::string::npos);
  EXPECT_NE(text.find("lower_picoseconds=-9223372036854775808"), std::string::npos);
  EXPECT_EQ(std::count(text.begin(), text.end(), '\n'), 8);
  EXPECT_LE(text.size(), 8'192U);
  RecordProperty("cross_core_diagnostic_bytes", std::to_string(text.size()));
}

TEST(Q15ClockPairQualification, MissingCrossCoreEvidenceProducesNoInventedDiagnostics) {
  std::ostringstream output;
  write_clock_pair_cross_core_diagnostics(output, ClockPairQualificationResult{});
  EXPECT_TRUE(output.str().empty());
}

TEST(Q15ClockPairQualification, ConvertedIntervalsRejectExcessiveOffset) {
  auto capture = synthetic_direction();
  for (auto& window : capture.exchanges) {
    window.clear();
  }
  for (std::size_t window = 0U; window < 3U; ++window) {
    capture.record_exchange(
        timing::CrossCoreExchangeSample{1'010U, 1'230U, 1'240U, 1'060U}, {1'000U},
        window);
  }
  const auto evidence =
      detail::evaluate_captured_clock_pair(capture, capture, true, true);
  ASSERT_TRUE(evidence.has_value());
  EXPECT_FALSE(evidence->producer_to_consumer.interval_limits_pass);
  EXPECT_FALSE(evidence->passes);
}

TEST(Q15ClockPairQualification, MissingInitiatorExchangeInvalidatesWholeCapture) {
  const auto valid_capture = synthetic_direction();
  auto failed_capture = valid_capture;
  failed_capture.record_exchange(std::nullopt, {1'000U}, 0U);
  failed_capture.record_exchange(
      timing::CrossCoreExchangeSample{1'010U, 1'030U, 1'040U, 1'060U}, {1'000U}, 0U);
  EXPECT_FALSE(failed_capture.valid);
  EXPECT_FALSE(
      detail::evaluate_captured_clock_pair(failed_capture, valid_capture, true, true)
          .has_value());
  EXPECT_FALSE(
      detail::evaluate_captured_clock_pair(valid_capture, failed_capture, true, true)
          .has_value());
}

TEST(Q15ClockPairQualification, OverflowInvalidatesWholeCapture) {
  const auto valid_capture = synthetic_direction();
  auto failed_capture = valid_capture;
  failed_capture.record_exchange(
      timing::CrossCoreExchangeSample{1'010U, 1'030U, 1'040U,
                                      std::numeric_limits<std::uint64_t>::max()},
      {1'000U}, 0U);
  EXPECT_FALSE(
      detail::evaluate_captured_clock_pair(failed_capture, valid_capture, true, true)
          .has_value());
}

TEST(Q15ClockPairQualification, BothResponderFailuresInvalidateWholeCapture) {
  const auto capture = synthetic_direction();
  EXPECT_FALSE(
      detail::evaluate_captured_clock_pair(capture, capture, false, true).has_value());
  EXPECT_FALSE(
      detail::evaluate_captured_clock_pair(capture, capture, true, false).has_value());
}

TEST(Q15ClockPairQualification, TimeoutCannotBecomeAPassingZeroExchange) {
  timing::CrossCoreExchangeChannel channel;
  const auto now = [] { return std::uint64_t{1'000U}; };
  const timing::CrossCoreExchangeTimeoutPolicy immediate_timeout{0U, 0U};
  const auto missing =
      timing::initiate_cross_core_round_trip(channel, 1U, now, immediate_timeout);
  EXPECT_FALSE(missing.has_value());
  const auto valid_capture = synthetic_direction();
  auto failed_capture = valid_capture;
  failed_capture.record_exchange(missing, {900U}, 0U);
  EXPECT_FALSE(
      detail::evaluate_captured_clock_pair(failed_capture, valid_capture, true, true)
          .has_value());
  timing::CrossCoreExchangeChannel unanswered_channel;
  const auto responded = timing::respond_to_cross_core_round_trip(
      unanswered_channel, 1U, now, immediate_timeout);
  EXPECT_FALSE(responded);
  EXPECT_FALSE(detail::evaluate_captured_clock_pair(valid_capture, valid_capture,
                                                    responded, true)
                   .has_value());
}

TEST(Q15ClockPairQualification, PreparationAndSamplingAreIsolatedFromPeerAnalysis) {
  detail::ClockCapturePhases phases;
  std::latch preparing{1};
  std::latch release_preparation{1};
  std::latch sampling{1};
  std::latch release_sampling{1};
  std::promise<void> fast_prepared;
  auto prepared = fast_prepared.get_future();
  std::promise<void> fast_analyzing;
  auto analyzing = fast_analyzing.get_future();
  std::thread fast_worker([&] {
    detail::ClockCaptureParticipant participant(phases);
    preparing.count_down();
    participant.preparation_complete();
    fast_prepared.set_value();
    participant.sampling_complete();
    fast_analyzing.set_value();
  });
  std::thread delayed_worker([&] {
    detail::ClockCaptureParticipant participant(phases);
    release_preparation.wait();
    participant.preparation_complete();
    sampling.count_down();
    release_sampling.wait();
    participant.sampling_complete();
  });
  preparing.wait();
  EXPECT_EQ(prepared.wait_for(std::chrono::milliseconds(30)),
            std::future_status::timeout);
  release_preparation.count_down();
  sampling.wait();
  EXPECT_EQ(prepared.wait_for(std::chrono::seconds(1)), std::future_status::ready);
  EXPECT_EQ(analyzing.wait_for(std::chrono::milliseconds(30)),
            std::future_status::timeout);
  release_sampling.count_down();
  fast_worker.join();
  delayed_worker.join();
  EXPECT_EQ(analyzing.wait_for(std::chrono::seconds(0)), std::future_status::ready);
}

TEST(Q15ClockPairQualification, EarlyPreparationFailureDropsBothBarriers) {
  detail::ClockCapturePhases phases;
  std::thread survivor([&] {
    detail::ClockCaptureParticipant participant(phases);
    participant.preparation_complete();
    participant.sampling_complete();
  });
  {
    detail::ClockCaptureParticipant failed_origin(phases);
  }
  survivor.join();
}

TEST(Q15ClockPairQualification, FailureAfterPreparationDropsSamplingBarrier) {
  detail::ClockCapturePhases phases;
  std::thread survivor([&] {
    detail::ClockCaptureParticipant participant(phases);
    participant.preparation_complete();
    participant.sampling_complete();
  });
  {
    detail::ClockCaptureParticipant failed_sampling(phases);
    failed_sampling.preparation_complete();
  }
  survivor.join();
}

TEST(Q15ClockPairQualification,
     RealTwoThreadRunOnNearPairCompletesWithNoFailuresOrRegressions) {
  const auto result = run_clock_pair_qualification(WorkerPair{0U, 1U}, kReducedCounts);

  ASSERT_TRUE(result.producer_pinned);
  ASSERT_TRUE(result.consumer_pinned);
  ASSERT_TRUE(result.complete);

  ASSERT_EQ(result.producer_to_consumer_window_starts_nanoseconds.size(), 3U);
  ASSERT_EQ(result.consumer_to_producer_window_starts_nanoseconds.size(), 3U);
  EXPECT_GE(result.producer_to_consumer_window_starts_nanoseconds.back() -
                result.producer_to_consumer_window_starts_nanoseconds.front(),
            kReducedCounts.minimum_window_start_span_nanoseconds);
  EXPECT_GE(result.consumer_to_producer_window_starts_nanoseconds.back() -
                result.consumer_to_producer_window_starts_nanoseconds.front(),
            kReducedCounts.minimum_window_start_span_nanoseconds);

  const auto& producer = require_optional(result.producer_per_core);
  EXPECT_EQ(producer.sequence.regression_count, 0U);
  EXPECT_TRUE(producer.read_status_passes);
  EXPECT_TRUE(producer.affinity_passes);

  const auto& consumer = require_optional(result.consumer_per_core);
  EXPECT_EQ(consumer.sequence.regression_count, 0U);
  EXPECT_TRUE(consumer.read_status_passes);
  EXPECT_TRUE(consumer.affinity_passes);

  const auto& cross_core = require_optional(result.cross_core);
  EXPECT_EQ(cross_core.producer_to_consumer.causal_regressions, 0U);
  EXPECT_EQ(cross_core.consumer_to_producer.causal_regressions, 0U);
  for (const auto& window : cross_core.producer_to_consumer.windows) {
    EXPECT_TRUE(window.interval_nonempty);
  }
  for (const auto& window : cross_core.consumer_to_producer.windows) {
    EXPECT_TRUE(window.interval_nonempty);
  }

  // Frozen thresholds (10,000,000 deltas; 100,000 exchanges per window; a
  // 60-real-second window span) are not met at this reduced scale, so these
  // aggregate accept booleans are expected false here -- see the comment
  // above.
  EXPECT_FALSE(producer.prime_count_passes);
  EXPECT_FALSE(cross_core.producer_to_consumer.accepted_policy_sample_count);
  EXPECT_FALSE(cross_core.producer_to_consumer.window_span_passes);
  EXPECT_FALSE(result.passes);
}

TEST(Q15ClockPairQualification, PinningFailsClosedForACpuOutsideTheAffinityRange) {
  const auto result =
      run_clock_pair_qualification(WorkerPair{0U, 4'000'000U}, kReducedCounts);
  EXPECT_TRUE(result.producer_pinned);
  EXPECT_FALSE(result.consumer_pinned);
  EXPECT_FALSE(result.complete);
  EXPECT_FALSE(result.passes);
}

TEST(Q15ClockPairQualification, InvalidProducerDropsBothBarriers) {
  const auto result =
      run_clock_pair_qualification(WorkerPair{4'000'000U, 1U}, kReducedCounts);
  EXPECT_FALSE(result.producer_pinned);
  EXPECT_TRUE(result.consumer_pinned);
  EXPECT_FALSE(result.complete);
  EXPECT_FALSE(result.cross_core.has_value());
}

TEST(Q15ClockPairQualification, BothInvalidCpusDropBothBarriers) {
  const auto result =
      run_clock_pair_qualification(WorkerPair{4'000'000U, 4'000'001U}, kReducedCounts);
  EXPECT_FALSE(result.producer_pinned);
  EXPECT_FALSE(result.consumer_pinned);
  EXPECT_FALSE(result.complete);
  EXPECT_FALSE(result.cross_core.has_value());
}

TEST(Q15ClockPairQualification, RegisteredV5PairCompletesBothCapturePhases) {
  const auto result = run_clock_pair_qualification(WorkerPair{0U, 8U}, kReducedCounts);
  ASSERT_TRUE(result.producer_pinned);
  ASSERT_TRUE(result.consumer_pinned);
  ASSERT_TRUE(result.complete);
  EXPECT_TRUE(require_optional(result.producer_per_core).affinity_passes);
  EXPECT_TRUE(require_optional(result.consumer_per_core).affinity_passes);
  EXPECT_TRUE(require_optional(result.producer_per_core).read_status_passes);
  EXPECT_TRUE(require_optional(result.consumer_per_core).read_status_passes);
  EXPECT_EQ(require_optional(result.producer_per_core).sequence.regression_count, 0U);
  EXPECT_EQ(require_optional(result.consumer_per_core).sequence.regression_count, 0U);
  EXPECT_EQ(require_optional(result.producer_per_core).sequence.delta_count, 5'000U);
  EXPECT_EQ(require_optional(result.consumer_per_core).sequence.delta_count, 5'000U);
  const auto& cross = require_optional(result.cross_core);
  EXPECT_EQ(cross.producer_to_consumer.causal_regressions, 0U);
  EXPECT_EQ(cross.consumer_to_producer.causal_regressions, 0U);
  EXPECT_EQ(cross.producer_to_consumer.exchange_count_per_window, 200U);
  EXPECT_EQ(cross.consumer_to_producer.exchange_count_per_window, 200U);
  EXPECT_FALSE(result.passes);
}

[[nodiscard]] auto policy_result(timing::CrossCoreQualificationPolicy policy,
                                 std::int64_t lower = -150'000,
                                 std::int64_t upper = 150'000)
    -> ClockPairQualificationResult {
  auto capture = synthetic_direction();
  const timing::CrossCoreExchangeSample sample{
      1'000'000U, static_cast<std::uint64_t>(1'000'000 + upper), 2'000'000U,
      static_cast<std::uint64_t>(2'000'000 - lower)};
  for (auto& window : capture.exchanges) {
    window.assign(timing::kCrossCoreExchangeCountPerWindow, sample);
  }
  ClockPairQualificationResult result{};
  result.policy = policy;
  result.producer_pinned = true;
  result.consumer_pinned = true;
  const timing::PerCoreQualificationEvidence per_core{{timing::kQualificationDeltaCount,
                                                       0U, 0U, 1'000U, 1'000U, 1'000U,
                                                       true, true, true},
                                                      true,
                                                      true,
                                                      true,
                                                      true};
  result.producer_per_core = per_core;
  result.consumer_per_core = per_core;
  result.strict_cross_core =
      detail::evaluate_captured_clock_pair(capture, capture, true, true);
  result.cross_core =
      detail::evaluate_captured_clock_pair(capture, capture, true, true, policy);
  result.producer_to_consumer_window_starts_nanoseconds = capture.starts;
  result.consumer_to_producer_window_starts_nanoseconds = capture.starts;
  result.complete =
      result.cross_core.has_value() && result.strict_cross_core.has_value();
  result.passes = result.complete && result.cross_core->passes;
  result.strict_pair_passed = result.complete && result.strict_cross_core->passes;
  return result;
}

TEST(Q15ClockPairQualification, DemoAndStrictEvidenceUseTheSameCapturedWindows) {
  const auto result = policy_result(timing::CrossCoreQualificationPolicy::demo_only);
  ASSERT_TRUE(result.complete);
  EXPECT_TRUE(result.passes);
  EXPECT_FALSE(result.strict_pair_passed);
  ASSERT_TRUE(result.strict_cross_core.has_value());
  EXPECT_FALSE(result.strict_cross_core->passes);
  for (std::size_t window = 0U; window < 3U; ++window) {
    const auto& selected = result.cross_core->producer_to_consumer.windows[window];
    const auto& strict = result.strict_cross_core->producer_to_consumer.windows[window];
    EXPECT_EQ(selected.lower_picoseconds, strict.lower_picoseconds);
    EXPECT_EQ(selected.upper_picoseconds, strict.upper_picoseconds);
    EXPECT_EQ(selected.width_picoseconds, 300'000U);
    EXPECT_EQ(selected.width_picoseconds, strict.width_picoseconds);
    EXPECT_EQ(selected.midpoint_twice_picoseconds, strict.midpoint_twice_picoseconds);
  }
}

TEST(Q15ClockPairQualification, InvalidPolicyRejectsBeforeStartingAnyCapture) {
  const auto invalid = static_cast<timing::CrossCoreQualificationPolicy>(255U);
  const auto result =
      run_clock_pair_qualification(WorkerPair{0U, 1U}, kReducedCounts, invalid);
  EXPECT_FALSE(result.complete);
  EXPECT_FALSE(result.producer_pinned);
  EXPECT_FALSE(result.consumer_pinned);
  EXPECT_FALSE(result.producer_per_core.has_value());
  EXPECT_FALSE(result.strict_cross_core.has_value());
}

TEST(Q15ClockPairQualification, ExactDemoCliSuffixSelectsPolicyWithoutHardware) {
  using cpu_prefetch::qualification::parse_clock_pair_tool_arguments;
  const std::array<std::string_view, 6> demo_args{
      "--qualify-pair", "far",
      "--output",       "/tmp/raw.json",
      "--clock-policy", "CLOCK-QUAL-LMRV2-DEMO-ONLY"};
  const auto demo = parse_clock_pair_tool_arguments(demo_args);
  ASSERT_TRUE(demo.has_value());
  EXPECT_EQ(demo->policy, timing::CrossCoreQualificationPolicy::demo_only);
  EXPECT_EQ(demo->output_path, "/tmp/raw.json");
  EXPECT_EQ(demo->counts.delta_count, timing::kQualificationDeltaCount);
  const auto strict = parse_clock_pair_tool_arguments(std::span(demo_args).first(4U));
  ASSERT_TRUE(strict.has_value());
  EXPECT_EQ(strict->policy, timing::CrossCoreQualificationPolicy::strict);
  const std::array<std::string_view, 4> diagnostic{"--qualify-pair", "near",
                                                   "--delta-count", "5000"};
  const auto reduced = parse_clock_pair_tool_arguments(diagnostic);
  ASSERT_TRUE(reduced.has_value());
  EXPECT_EQ(reduced->policy, timing::CrossCoreQualificationPolicy::strict);
  EXPECT_EQ(reduced->counts.delta_count, 5'000U);
  EXPECT_FALSE(reduced->output_path.has_value());
}

TEST(Q15ClockPairQualification,
     InvalidCliOrdersPoliciesAndDiagnosticMixesFailBeforeHardware) {
  const std::vector<std::vector<std::string_view>> invalid{
      {},
      {"--qualify-pair", "unknown"},
      {"--qualify-pair", "near", "--clock-policy", "CLOCK-QUAL-LMRV2-DEMO-ONLY"},
      {"--qualify-pair", "near", "--clock-policy", "CLOCK-QUAL-LMRV2-DEMO-ONLY",
       "--output", "raw"},
      {"--qualify-pair", "near", "--output", "raw", "--clock-policy",
       "CLOCK-QUAL-LMRV1"},
      {"--qualify-pair", "near", "--output", "raw", "--clock-policy", "unknown"},
      {"--qualify-pair", "near", "--delta-count", "5000", "--clock-policy",
       "CLOCK-QUAL-LMRV2-DEMO-ONLY"},
      {"--qualify-pair", "near", "--prime-read-count", "1000", "--clock-policy",
       "CLOCK-QUAL-LMRV2-DEMO-ONLY"},
      {"--qualify-pair", "near", "--delta-count", "5000", "--output", "raw"},
      {"--qualify-pair", "near", "--delta-count", ""},
      {"--qualify-pair", "near", "--delta-count", "-1"},
      {"--qualify-pair", "near", "--output", "raw", "--clock-policy",
       "CLOCK-QUAL-LMRV2-DEMO-ONLY", "--delta-count", "1"}};
  for (const auto& arguments : invalid) {
    EXPECT_FALSE(cpu_prefetch::qualification::parse_clock_pair_tool_arguments(arguments)
                     .has_value());
  }
}

TEST(Q15ClockPairQualification, StrictDefaultRawV1IsByteIdenticalToOriginalContract) {
  EXPECT_EQ(ClockPairQualificationResult{}.policy,
            timing::CrossCoreQualificationPolicy::strict);
  const auto result =
      policy_result(timing::CrossCoreQualificationPolicy::strict, -60'000, 60'000);
  const auto raw =
      cpu_prefetch::qualification::serialize_clock_pair_raw("near", {0U, 1U}, result);
  ASSERT_TRUE(raw.has_value());
  const std::string expected =
      "{\"consumer_cpu\":1,\"consumer_delta_count\":10000000,"
      "\"consumer_per_core_passed\":true,\"consumer_pinned\":true,"
      "\"consumer_prime_read_count\":100000,\"consumer_to_producer_window_count\":3,"
      "\"cross_core_passed\":true,\"exchanges_per_window\":100000,\"pair\":\"near\","
      "\"producer_cpu\":0,\"producer_delta_count\":10000000,"
      "\"producer_per_core_passed\":true,\"producer_pinned\":true,"
      "\"producer_prime_read_count\":100000,\"producer_to_consumer_window_count\":3,"
      "\"schema_version\":\"cpu-prefetch-stage17-q15-clock-pair-raw/1\"}";
  EXPECT_EQ(*raw, expected);
  EXPECT_TRUE(result.strict_pair_passed);
}

TEST(Q15ClockPairQualification, DemoRawV2UsesExactFrozenFieldsAndStrictFlags) {
  const auto result = policy_result(timing::CrossCoreQualificationPolicy::demo_only);
  const auto raw =
      cpu_prefetch::qualification::serialize_clock_pair_raw("far", {0U, 8U}, result);
  ASSERT_TRUE(raw.has_value());
  const auto parsed = json::parse(*raw);
  ASSERT_TRUE(parsed);
  const auto* object = parsed.value().as_object();
  ASSERT_NE(object, nullptr);
  EXPECT_EQ(object->size(), 21U);
  EXPECT_EQ(*object->at("schema_version").as_string(),
            "cpu-prefetch-stage18-demo-clock-pair-raw/2");
  EXPECT_EQ(*object->at("policy_id").as_string(), "CLOCK-QUAL-LMRV2-DEMO-ONLY");
  const std::string window =
      "{\"interval_nonempty\":true,\"lower_picoseconds\":-150000,"
      "\"midpoint_twice_picoseconds\":0,\"upper_picoseconds\":150000,"
      "\"width_picoseconds\":300000}";
  const std::string expected_direction =
      "{\"causal_regressions\":0,\"exchange_count_per_window\":100000,"
      "\"midpoint_range_twice_picoseconds\":0,"
      "\"window_start_span_nanoseconds\":60000000000,\"windows\":[" +
      window + "," + window + "," + window + "]}";
  const std::string expected =
      "{\"consumer_cpu\":8,\"consumer_delta_count\":10000000,"
      "\"consumer_per_core_passed\":true,\"consumer_pinned\":true,"
      "\"consumer_prime_read_count\":100000,\"consumer_to_producer_window_count\":3,"
      "\"cross_core_observations\":{\"consumer_to_producer\":" +
      expected_direction + ",\"producer_to_consumer\":" + expected_direction +
      "},\"cross_core_passed\":true,"
      "\"exchanges_per_window\":100000,\"pair\":\"far\","
      "\"policy_id\":\"CLOCK-QUAL-LMRV2-DEMO-ONLY\","
      "\"policy_limits\":{\"interval_width_picoseconds\":500000,"
      "\"midpoint_range_twice_picoseconds\":200000,\"offset_lower_picoseconds\":-"
      "250000,"
      "\"offset_upper_picoseconds\":250000},\"producer_cpu\":0,"
      "\"producer_delta_count\":10000000,\"producer_per_core_passed\":true,"
      "\"producer_pinned\":true,\"producer_prime_read_count\":100000,"
      "\"producer_to_consumer_window_count\":3,"
      "\"schema_version\":\"cpu-prefetch-stage18-demo-clock-pair-raw/2\","
      "\"strict_cross_core_passed\":false,\"strict_pair_passed\":false}";
  EXPECT_EQ(require_optional(raw), expected);

  EXPECT_TRUE(*object->at("cross_core_passed").as_bool());
  EXPECT_FALSE(*object->at("strict_cross_core_passed").as_bool());
  EXPECT_FALSE(*object->at("strict_pair_passed").as_bool());
  const auto& limits = *object->at("policy_limits").as_object();
  EXPECT_EQ(limits.size(), 4U);
  EXPECT_EQ(limits.at("interval_width_picoseconds").as_number()->lexical, "500000");
  EXPECT_EQ(limits.at("offset_lower_picoseconds").as_number()->lexical, "-250000");
  EXPECT_EQ(limits.at("offset_upper_picoseconds").as_number()->lexical, "250000");
  EXPECT_EQ(limits.at("midpoint_range_twice_picoseconds").as_number()->lexical,
            "200000");
  const auto& observations = *object->at("cross_core_observations").as_object();
  EXPECT_EQ(observations.size(), 2U);
  for (const auto* name : {"producer_to_consumer", "consumer_to_producer"}) {
    const auto& direction = *observations.at(name).as_object();
    EXPECT_EQ(direction.size(), 5U);
    EXPECT_EQ(direction.at("exchange_count_per_window").as_number()->lexical, "100000");
    EXPECT_EQ(direction.at("causal_regressions").as_number()->lexical, "0");
    EXPECT_EQ(direction.at("window_start_span_nanoseconds").as_number()->lexical,
              "60000000000");
    EXPECT_EQ(direction.at("midpoint_range_twice_picoseconds").as_number()->lexical,
              "0");
    const auto& windows = *direction.at("windows").as_array();
    ASSERT_EQ(windows.size(), 3U);
    EXPECT_EQ(windows[0].as_object()->size(), 5U);
    EXPECT_EQ(windows[0].as_object()->at("lower_picoseconds").as_number()->lexical,
              "-150000");
    EXPECT_EQ(windows[0].as_object()->at("width_picoseconds").as_number()->lexical,
              "300000");
  }
}

TEST(Q15ClockPairQualification, DemoRawV2ExtremeValuesRemainBelow8192Bytes) {
  auto result = policy_result(timing::CrossCoreQualificationPolicy::demo_only);
  constexpr auto maximum = std::numeric_limits<std::uint64_t>::max();
  result.producer_to_consumer_window_starts_nanoseconds = {0U, maximum, maximum};
  result.consumer_to_producer_window_starts_nanoseconds = {0U, maximum, maximum};
  for (auto* direction : {&result.cross_core->producer_to_consumer,
                          &result.cross_core->consumer_to_producer}) {
    direction->exchange_count_per_window = std::numeric_limits<std::size_t>::max();
    direction->causal_regressions = std::numeric_limits<std::size_t>::max();
    direction->midpoint_range_twice_picoseconds = maximum;
    for (auto& window : direction->windows) {
      window.lower_picoseconds = std::numeric_limits<std::int64_t>::min();
      window.upper_picoseconds = std::numeric_limits<std::int64_t>::max();
      window.width_picoseconds = maximum;
      window.midpoint_twice_picoseconds = std::numeric_limits<std::int64_t>::min();
    }
  }
  const auto raw =
      cpu_prefetch::qualification::serialize_clock_pair_raw("far", {0U, 8U}, result);
  ASSERT_TRUE(raw.has_value());
  EXPECT_LT(raw->size(), 8'192U);
  EXPECT_NE(raw->find("-9223372036854775808"), std::string::npos);
  EXPECT_NE(raw->find("18446744073709551615"), std::string::npos);
  RecordProperty("demo_raw_v2_extreme_bytes", std::to_string(raw->size()));
}

TEST(Q15ClockPairQualification, DemoRawV2RejectsMissingStrictOrStartEvidence) {
  auto result = policy_result(timing::CrossCoreQualificationPolicy::demo_only);
  result.strict_cross_core.reset();
  EXPECT_FALSE(
      cpu_prefetch::qualification::serialize_clock_pair_raw("far", {0U, 8U}, result)
          .has_value());
  result = policy_result(timing::CrossCoreQualificationPolicy::demo_only);
  result.producer_to_consumer_window_starts_nanoseconds.pop_back();
  EXPECT_FALSE(
      cpu_prefetch::qualification::serialize_clock_pair_raw("far", {0U, 8U}, result)
          .has_value());
}

TEST(Q15ClockPairQualification,
     DemoReducedCaptureRetainsBothPolicyViewsWithoutResampling) {
  const auto result = run_clock_pair_qualification(
      {0U, 1U}, kReducedCounts, timing::CrossCoreQualificationPolicy::demo_only);
  ASSERT_TRUE(result.complete);
  ASSERT_TRUE(result.strict_cross_core.has_value());
  EXPECT_FALSE(result.passes);
  EXPECT_FALSE(result.strict_pair_passed);
  for (std::size_t window = 0U; window < 3U; ++window) {
    const auto& selected = result.cross_core->producer_to_consumer.windows[window];
    const auto& strict = result.strict_cross_core->producer_to_consumer.windows[window];
    EXPECT_EQ(selected.lower_picoseconds, strict.lower_picoseconds);
    EXPECT_EQ(selected.upper_picoseconds, strict.upper_picoseconds);
    EXPECT_EQ(selected.midpoint_twice_picoseconds, strict.midpoint_twice_picoseconds);
    EXPECT_EQ(selected.width_picoseconds, strict.width_picoseconds);
  }
  EXPECT_EQ(result.producer_per_core->sequence.delta_count, kReducedCounts.delta_count);
}
TEST(Q15ClockPairQualification,
     TailReducedCaptureRetainsBothPolicyViewsWithoutResampling) {
  const auto result = run_clock_pair_qualification(
      {0U, 1U}, kReducedCounts, timing::CrossCoreQualificationPolicy::demo_tail_only);
  ASSERT_TRUE(result.complete);
  ASSERT_TRUE(result.strict_cross_core.has_value());
  EXPECT_FALSE(result.passes);
  EXPECT_FALSE(result.strict_pair_passed);
  for (std::size_t window = 0U; window < 3U; ++window) {
    const auto& selected =
        require_optional(result.cross_core).producer_to_consumer.windows[window];
    const auto& strict =
        require_optional(result.strict_cross_core).producer_to_consumer.windows[window];
    EXPECT_EQ(selected.lower_picoseconds, strict.lower_picoseconds);
    EXPECT_EQ(selected.upper_picoseconds, strict.upper_picoseconds);
    EXPECT_EQ(selected.midpoint_twice_picoseconds, strict.midpoint_twice_picoseconds);
    EXPECT_EQ(selected.width_picoseconds, strict.width_picoseconds);
  }
  EXPECT_EQ(require_optional(result.producer_per_core).sequence.delta_count,
            kReducedCounts.delta_count);
}

TEST(Q15ClockPairQualification, TailPolicySelectsOnlyTheApprovedPerCoreTail) {
  using Policy = timing::CrossCoreQualificationPolicy;
  using cpu_prefetch::qualification::per_core_passes;
  timing::PerCoreQualificationEvidence evidence{{timing::kQualificationDeltaCount, 0U,
                                                 10U, 1'000'000U, 20'000'000U,
                                                 90'000'000U, true, false, false},
                                                true,
                                                true,
                                                true,
                                                false};
  EXPECT_TRUE(per_core_passes(evidence, Policy::demo_tail_only));
  EXPECT_FALSE(per_core_passes(evidence, Policy::strict));
  EXPECT_FALSE(per_core_passes(evidence, Policy::demo_only));
  EXPECT_FALSE(evidence.passes);
  EXPECT_FALSE(evidence.sequence.limits_pass);
  auto beyond = evidence;
  ++beyond.sequence.p99999_delta_picoseconds;
  EXPECT_FALSE(per_core_passes(beyond, Policy::demo_tail_only));
  evidence.sequence.p99999_delta_picoseconds = 10'000'001U;
  EXPECT_TRUE(per_core_passes(evidence, Policy::demo_tail_only));
  EXPECT_FALSE(per_core_passes(evidence, Policy::strict));
}

TEST(Q15ClockPairQualification, TailPolicyPreservesEveryOtherGateAndFailsClosed) {
  using Policy = timing::CrossCoreQualificationPolicy;
  using cpu_prefetch::qualification::per_core_passes;
  const timing::PerCoreQualificationEvidence good{{timing::kQualificationDeltaCount, 0U,
                                                   10U, 1'000'000U, 20'000'000U,
                                                   20'000'000U, true, false, false},
                                                  true,
                                                  true,
                                                  true,
                                                  false};
  for (std::size_t gate = 0U; gate < 9U; ++gate) {
    auto bad = good;
    switch (gate) {
    case 0U:
      ++bad.sequence.regression_count;
      break;
    case 1U:
      ++bad.sequence.equal_count;
      break;
    case 2U:
      ++bad.sequence.p999_delta_picoseconds;
      break;
    case 3U:
      --bad.sequence.delta_count;
      break;
    case 4U:
      ++bad.sequence.delta_count;
      break;
    case 5U:
      bad.sequence.accepted_policy_sample_count = false;
      break;
    case 6U:
      bad.prime_count_passes = false;
      break;
    case 7U:
      bad.read_status_passes = false;
      break;
    case 8U:
      bad.affinity_passes = false;
      break;
    default:
      ADD_FAILURE() << "unexpected per-core gate mutant";
      break;
    }
    EXPECT_FALSE(per_core_passes(bad, Policy::demo_tail_only)) << gate;
  }
  auto strict = good;
  strict.passes = true;
  EXPECT_TRUE(per_core_passes(strict, Policy::strict));
  EXPECT_TRUE(per_core_passes(strict, Policy::demo_only));
  EXPECT_FALSE(per_core_passes(strict, static_cast<Policy>(255U)));
}

TEST(Q15ClockPairQualification, TailPolicyCliRequiresExactOutputSuffix) {
  using cpu_prefetch::qualification::parse_clock_pair_tool_arguments;
  const std::array<std::string_view, 6> arguments{
      "--qualify-pair", "near",           "--output",
      "raw.json",       "--clock-policy", "CLOCK-QUAL-LMRV3-DEMO-ONLY"};
  const auto request = parse_clock_pair_tool_arguments(arguments);
  ASSERT_TRUE(request.has_value());
  EXPECT_EQ(require_optional(request).policy,
            timing::CrossCoreQualificationPolicy::demo_tail_only);
  EXPECT_EQ(require_optional(request).output_path, "raw.json");
  EXPECT_EQ(require_optional(request).counts.prime_read_count,
            timing::kQualificationPrimeReadCount);
  EXPECT_EQ(require_optional(request).counts.delta_count,
            timing::kQualificationDeltaCount);
  for (const auto& invalid : std::vector<std::vector<std::string_view>>{
           {"--qualify-pair", "near", "--clock-policy", arguments[5]},
           {"--qualify-pair", "near", "--clock-policy", arguments[5], "--output",
            "raw"},
           {"--qualify-pair", "near", "--delta-count", "5000", "--clock-policy",
            arguments[5]},
           {"--qualify-pair", "near", "--prime-read-count", "1000", "--clock-policy",
            arguments[5]},
           {"--qualify-pair", "near", "--output", "raw", "--clock-policy",
            "CLOCK-QUAL-LMRV3"},
           {"--qualify-pair", "near", "--output", "raw", "--clock-policy",
            "CLOCK-QUAL-LMRV3-DEMO-ONLY "},
           {"--qualify-pair", "near", "--output", "raw", "--clock-policy", arguments[5],
            "--delta-count", "1"}}) {
    EXPECT_FALSE(parse_clock_pair_tool_arguments(invalid).has_value());
  }
}

TEST(Q15ClockPairQualification, TailRawV3HasExactStatisticsAndSelectedRootOutcomes) {
  auto result = policy_result(timing::CrossCoreQualificationPolicy::demo_tail_only,
                              -60'000, 60'000);
  auto producer = require_optional(result.producer_per_core);
  producer.sequence.p999_delta_picoseconds = 1'000'000U;
  producer.sequence.p99999_delta_picoseconds = 20'000'000U;
  producer.sequence.maximum_delta_picoseconds = 90'000'000U;
  producer.sequence.equal_count = 10U;
  producer.sequence.limits_pass = false;
  producer.sequence.passes = false;
  producer.passes = false;
  result.producer_per_core = producer;
  result.strict_pair_passed = false;
  const auto raw =
      cpu_prefetch::qualification::serialize_clock_pair_raw("near", {0U, 1U}, result);
  ASSERT_TRUE(raw.has_value());
  const auto parsed = json::parse(require_optional(raw));
  ASSERT_TRUE(parsed);
  EXPECT_EQ(json::canonicalize(parsed.value()).value(), require_optional(raw));
  const auto& root = *parsed.value().as_object();
  EXPECT_EQ(root.size(), 24U);
  EXPECT_EQ(*root.at("schema_version").as_string(),
            "cpu-prefetch-stage18-demo-clock-pair-raw/3");
  EXPECT_EQ(*root.at("policy_id").as_string(), "CLOCK-QUAL-LMRV3-DEMO-ONLY");
  EXPECT_TRUE(*root.at("producer_per_core_passed").as_bool());
  EXPECT_TRUE(*root.at("consumer_per_core_passed").as_bool());
  EXPECT_TRUE(*root.at("strict_cross_core_passed").as_bool());
  EXPECT_FALSE(*root.at("strict_pair_passed").as_bool());
  for (const auto* key : {"per_core_policy_limits", "strict_per_core_policy_limits"}) {
    const auto& limits = *root.at(key).as_object();
    EXPECT_EQ(limits.size(), 2U);
    EXPECT_EQ(limits.at("p999_delta_picoseconds").as_number()->lexical, "1000000");
    EXPECT_EQ(limits.at("p99999_delta_picoseconds").as_number()->lexical,
              std::string_view(key) == "per_core_policy_limits" ? "20000000"
                                                                : "10000000");
  }
  const auto& roles = *root.at("per_core_observations").as_object();
  ASSERT_EQ(roles.size(), 2U);
  for (const auto* role : {"producer", "consumer"}) {
    const auto& stat = *roles.at(role).as_object();
    EXPECT_EQ(stat.size(), 12U);
    const bool is_producer = std::string_view(role) == "producer";
    for (const auto& field :
         std::array<std::pair<std::string_view, std::string_view>, 6>{
             {{"delta_count", "10000000"},
              {"regression_count", "0"},
              {"equal_count", is_producer ? "10" : "0"},
              {"p999_delta_picoseconds", is_producer ? "1000000" : "1000"},
              {"p99999_delta_picoseconds", is_producer ? "20000000" : "1000"},
              {"maximum_delta_picoseconds", is_producer ? "90000000" : "1000"}}}) {
      EXPECT_EQ(stat.at(std::string(field.first)).as_number()->lexical, field.second);
    }
    for (const auto* field :
         {"accepted_policy_sample_count", "prime_count_passes", "read_status_passes",
          "affinity_passes", "selected_passed"}) {
      EXPECT_TRUE(*stat.at(field).as_bool()) << field;
    }
    EXPECT_EQ(*stat.at("strict_passed").as_bool(), !is_producer);
  }
  auto v2 = result;
  v2.policy = timing::CrossCoreQualificationPolicy::demo_only;
  const auto old_raw =
      cpu_prefetch::qualification::serialize_clock_pair_raw("near", {0U, 1U}, v2);
  ASSERT_TRUE(old_raw.has_value());
  const auto old_parsed = json::parse(require_optional(old_raw));
  ASSERT_TRUE(old_parsed);
  auto expected = *old_parsed.value().as_object();
  expected["producer_per_core_passed"] = json::Value(true);
  expected["schema_version"] = root.at("schema_version");
  expected["policy_id"] = root.at("policy_id");
  for (const auto* key : {"per_core_policy_limits", "strict_per_core_policy_limits",
                          "per_core_observations"}) {
    expected.emplace(key, root.at(key));
  }
  EXPECT_EQ(json::canonicalize(json::Value(std::move(expected))).value(),
            require_optional(raw));
}

TEST(Q15ClockPairQualification, TailRawV3RetainsFailedStatisticsAndStaysBounded) {
  auto result = policy_result(timing::CrossCoreQualificationPolicy::demo_tail_only);
  auto failed = require_optional(result.consumer_per_core);
  failed.sequence = {9'999'999U, 1U,          11U,
                     1'000'001U, 20'000'001U, std::numeric_limits<std::uint64_t>::max(),
                     false,      false,       false};
  failed.prime_count_passes = false;
  failed.read_status_passes = false;
  failed.affinity_passes = false;
  failed.passes = false;
  result.consumer_per_core = failed;
  result.passes = false;
  const auto raw =
      cpu_prefetch::qualification::serialize_clock_pair_raw("far", {0U, 8U}, result);
  ASSERT_TRUE(raw.has_value());
  EXPECT_LT(require_optional(raw).size(), 8'192U);
  const auto parsed = json::parse(require_optional(raw));
  ASSERT_TRUE(parsed);
  const auto& root = *parsed.value().as_object();
  EXPECT_FALSE(*root.at("consumer_per_core_passed").as_bool());
  EXPECT_TRUE(*root.at("producer_per_core_passed").as_bool());
  const auto& stat =
      *root.at("per_core_observations").as_object()->at("consumer").as_object();
  EXPECT_EQ(stat.at("delta_count").as_number()->lexical, "9999999");
  EXPECT_EQ(stat.at("regression_count").as_number()->lexical, "1");
  EXPECT_EQ(stat.at("equal_count").as_number()->lexical, "11");
  EXPECT_EQ(stat.at("p999_delta_picoseconds").as_number()->lexical, "1000001");
  EXPECT_EQ(stat.at("p99999_delta_picoseconds").as_number()->lexical, "20000001");
  EXPECT_EQ(stat.at("maximum_delta_picoseconds").as_number()->lexical,
            "18446744073709551615");
  for (const auto* key :
       {"accepted_policy_sample_count", "prime_count_passes", "read_status_passes",
        "affinity_passes", "strict_passed", "selected_passed"}) {
    EXPECT_FALSE(*stat.at(key).as_bool()) << key;
  }
  result.strict_cross_core.reset();
  EXPECT_FALSE(
      cpu_prefetch::qualification::serialize_clock_pair_raw("far", {0U, 8U}, result));
  result.strict_cross_core = result.cross_core;
  result.consumer_to_producer_window_starts_nanoseconds.pop_back();
  EXPECT_FALSE(
      cpu_prefetch::qualification::serialize_clock_pair_raw("far", {0U, 8U}, result));
  // NOLINTNEXTLINE(clang-analyzer-optin.core.EnumCastOutOfRange) negative policy test
  result.policy = static_cast<timing::CrossCoreQualificationPolicy>(255U);
  EXPECT_FALSE(
      cpu_prefetch::qualification::serialize_clock_pair_raw("far", {0U, 8U}, result));
}

TEST(Q15ClockPairQualification, TailPolicyFullSequenceRetainsStrictRanksAndBoundaries) {
  using cpu_prefetch::qualification::per_core_passes;
  using Policy = timing::CrossCoreQualificationPolicy;
  std::vector<std::uint64_t> timestamps(timing::kQualificationDeltaCount + 1U);
  for (const auto tail : {20'000'000U, 20'000'001U}) {
    timestamps[0] = 0U;
    for (std::size_t index = 1U; index < timestamps.size(); ++index) {
      const std::uint64_t delta = index <= 9'989'999U   ? 1'000U
                                  : index <= 9'999'899U ? 1'000'000U
                                  : index == timing::kQualificationDeltaCount
                                      ? 90'000'000U
                                      : tail;
      timestamps[index] = timestamps[index - 1U] + delta;
    }
    const auto evidence = timing::evaluate_per_core_qualification(
        {timestamps, timing::kQualificationPrimeReadCount, 0U, 0U, true, true, true,
         true});
    ASSERT_TRUE(evidence.has_value());
    EXPECT_EQ(require_optional(evidence).sequence.delta_count, 10'000'000U);
    EXPECT_EQ(require_optional(evidence).sequence.p999_delta_picoseconds, 1'000'000U);
    EXPECT_EQ(require_optional(evidence).sequence.p99999_delta_picoseconds, tail);
    EXPECT_EQ(require_optional(evidence).sequence.maximum_delta_picoseconds,
              90'000'000U);
    EXPECT_TRUE(require_optional(evidence).sequence.accepted_policy_sample_count);
    EXPECT_TRUE(require_optional(evidence).prime_count_passes);
    EXPECT_TRUE(require_optional(evidence).read_status_passes);
    EXPECT_TRUE(require_optional(evidence).affinity_passes);
    EXPECT_FALSE(require_optional(evidence).sequence.limits_pass);
    EXPECT_FALSE(require_optional(evidence).sequence.passes);
    EXPECT_FALSE(require_optional(evidence).passes);
    EXPECT_FALSE(per_core_passes(require_optional(evidence), Policy::strict));
    EXPECT_FALSE(per_core_passes(require_optional(evidence), Policy::demo_only));
    EXPECT_EQ(per_core_passes(require_optional(evidence), Policy::demo_tail_only),
              tail == 20'000'000U);
  }
}

} // namespace
