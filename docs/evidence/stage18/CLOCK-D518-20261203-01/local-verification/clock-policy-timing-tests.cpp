#include <gtest/gtest.h>

#include "cpu_prefetch/queue/linked_spsc.hpp"
#include "cpu_prefetch/queue/ring_spsc.hpp"
#include "cpu_prefetch/timing/capture.hpp"
#include "cpu_prefetch/timing/clock.hpp"
#include "cpu_prefetch/timing/cross_core_exchange.hpp"
#include "cpu_prefetch/timing/intervals.hpp"
#include "cpu_prefetch/timing/qualification.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include "cpu_prefetch/workload/packages.hpp"

#include <array>
#include <atomic>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <optional>
#include <span>
#include <stdexcept>
#include <string>
#include <thread>
#include <utility>
#include <vector>

namespace {
using cpu_prefetch::timing::CaptureStatus;
using cpu_prefetch::timing::ClockOrigin;
using cpu_prefetch::timing::ClockReadResult;
using cpu_prefetch::timing::ClockReadStatus;
using cpu_prefetch::timing::ClockSample;
using cpu_prefetch::timing::CrossCoreExchangeChannel;
using cpu_prefetch::timing::CrossCoreExchangeSample;
using cpu_prefetch::timing::CrossCoreExchangeSlot;
using cpu_prefetch::timing::MonotonicRawClock;
using cpu_prefetch::timing::TimestampBoundary;
template <typename Value>
[[nodiscard]] auto require_optional(const std::optional<Value>& value) -> const Value& {
  if (!value.has_value()) {
    throw std::logic_error("required test value is absent");
  }
  return value.value();
}
TEST(TimingQualification, SequenceAndStaticGatesAreExactAndSampleCountAware) {
  const std::array<std::uint64_t, 6> samples{0U, 1000U, 1000U, 3000U, 6000U, 10'000U};
  const auto sequence = cpu_prefetch::timing::evaluate_clock_sequence(samples);
  ASSERT_TRUE(sequence.has_value());
  const auto& sequence_result = require_optional(sequence);
  EXPECT_EQ(sequence_result.delta_count, 5U);
  EXPECT_EQ(sequence_result.regression_count, 0U);
  EXPECT_EQ(sequence_result.equal_count, 1U);
  EXPECT_EQ(sequence_result.maximum_delta_picoseconds, 4'000U);
  EXPECT_FALSE(sequence_result.accepted_policy_sample_count);

  const std::array<std::uint64_t, 5> overhead{5U, 1U, 3U, 2U, 4U};
  const auto diagnostic = cpu_prefetch::timing::characterize_capture_overhead(overhead);
  ASSERT_TRUE(diagnostic.has_value());
  const auto& overhead_result = require_optional(diagnostic);
  EXPECT_EQ(overhead_result.median_picoseconds, 3U);
  EXPECT_FALSE(overhead_result.correction_applied);
  EXPECT_TRUE(overhead_result.primary_timestamps_unchanged);

  const auto static_pass = cpu_prefetch::timing::evaluate_static_clock_evidence(
      {.bare_metal_linux_x86_64 = true,
       .clock_monotonic_raw_supported = true,
       .current_clocksource_tsc = true,
       .no_unstable_clock_report = true,
       .constant_tsc = true,
       .nonstop_tsc = true,
       .invariant_tsc = true,
       .vdso_versioned_symbol = true,
       .glibc_call_path_verified_vdso = true,
       .probe_call_count = 10'000'000U,
       .probe_syscall_count = 0U,
       .probe_failure_count = 0U,
       .no_clocksource_override = true,
       .generated_code_passes = true,
       .resolution_picoseconds = 1000U});
  EXPECT_TRUE(static_pass.passes);

  const auto static_fail = cpu_prefetch::timing::evaluate_static_clock_evidence(
      {.bare_metal_linux_x86_64 = true,
       .clock_monotonic_raw_supported = true,
       .current_clocksource_tsc = true,
       .no_unstable_clock_report = true,
       .constant_tsc = false,
       .nonstop_tsc = true,
       .invariant_tsc = true,
       .vdso_versioned_symbol = true,
       .glibc_call_path_verified_vdso = true,
       .probe_call_count = 10'000'000U,
       .probe_syscall_count = 0U,
       .probe_failure_count = 0U,
       .no_clocksource_override = true,
       .generated_code_passes = true,
       .resolution_picoseconds = 1001U});
  EXPECT_FALSE(static_fail.passes);
  EXPECT_FALSE(static_fail.frequency_invariance_passes);
  EXPECT_FALSE(static_fail.resolution_passes);
}

TEST(TimingQualification, CrossCoreIntervalsRetainHalfPicosecondMidpoints) {
  using cpu_prefetch::timing::CrossCoreExchangeSample;
  const std::array<CrossCoreExchangeSample, 2> first{
      {{100U, 110U, 120U, 130U}, {200U, 210U, 220U, 230U}}};
  const std::array<CrossCoreExchangeSample, 2> second{
      {{300U, 310U, 321U, 332U}, {400U, 410U, 421U, 432U}}};
  const std::array<CrossCoreExchangeSample, 2> third{
      {{500U, 510U, 520U, 530U}, {600U, 610U, 620U, 630U}}};
  const std::array windows{
      cpu_prefetch::timing::CrossCoreWindowInput{0U, first},
      cpu_prefetch::timing::CrossCoreWindowInput{30'000'000'000U, second},
      cpu_prefetch::timing::CrossCoreWindowInput{60'000'000'000U, third}};
  const auto evidence = cpu_prefetch::timing::evaluate_cross_core_direction(windows);
  ASSERT_TRUE(evidence.has_value());
  const auto& direction_evidence = require_optional(evidence);
  EXPECT_TRUE(direction_evidence.limits_pass);
  EXPECT_FALSE(direction_evidence.accepted_policy_sample_count);
  EXPECT_FALSE(direction_evidence.passes);
  EXPECT_EQ(direction_evidence.windows[1].midpoint_twice_picoseconds, -1);
  EXPECT_TRUE(direction_evidence.window_span_passes);

  const auto pair = cpu_prefetch::timing::evaluate_cross_core_pair(
      cpu_prefetch::timing::CrossCorePairInput{windows, windows});
  ASSERT_TRUE(pair.has_value());
  const auto& pair_evidence = require_optional(pair);
  EXPECT_TRUE(pair_evidence.producer_to_consumer.limits_pass);
  EXPECT_TRUE(pair_evidence.consumer_to_producer.limits_pass);
  EXPECT_FALSE(pair_evidence.producer_to_consumer.accepted_policy_sample_count);
  EXPECT_FALSE(pair_evidence.consumer_to_producer.accepted_policy_sample_count);
  EXPECT_FALSE(pair_evidence.passes);

  auto causal_failure = first;
  causal_failure[0].request_receive = 99U;
  const std::array bad_windows{
      cpu_prefetch::timing::CrossCoreWindowInput{0U, causal_failure},
      cpu_prefetch::timing::CrossCoreWindowInput{30'000'000'000U, second},
      cpu_prefetch::timing::CrossCoreWindowInput{60'000'000'000U, third}};
  const auto rejected =
      cpu_prefetch::timing::evaluate_cross_core_direction(bad_windows);
  ASSERT_TRUE(rejected.has_value());
  const auto& rejected_evidence = require_optional(rejected);
  EXPECT_FALSE(rejected_evidence.passes);
  EXPECT_EQ(rejected_evidence.causal_regressions, 1U);
}

struct PolicyDirectionFixture final {
  std::array<std::vector<CrossCoreExchangeSample>, 3> exchanges;
  std::array<std::uint64_t, 3> starts{0U, 30'000'000'000U, 60'000'000'000U};

  static auto sample(std::int64_t lower, std::int64_t upper)
      -> CrossCoreExchangeSample {
    return {1'000'000U, static_cast<std::uint64_t>(1'000'000 + upper), 2'000'000U,
            static_cast<std::uint64_t>(2'000'000 - lower)};
  }

  PolicyDirectionFixture(std::int64_t lower, std::int64_t upper) {
    for (auto& window : exchanges) {
      window.assign(cpu_prefetch::timing::kCrossCoreExchangeCountPerWindow,
                    sample(lower, upper));
    }
  }

  auto evaluate(cpu_prefetch::timing::CrossCoreQualificationPolicy policy) const
      -> std::optional<cpu_prefetch::timing::CrossCoreDirectionEvidence> {
    const std::array windows{
        cpu_prefetch::timing::CrossCoreWindowInput{starts[0], exchanges[0]},
        cpu_prefetch::timing::CrossCoreWindowInput{starts[1], exchanges[1]},
        cpu_prefetch::timing::CrossCoreWindowInput{starts[2], exchanges[2]}};
    return cpu_prefetch::timing::evaluate_cross_core_direction(windows, policy);
  }
};

TEST(TimingQualification, DemoPolicyIncludesItsExactWidthAndOffsetEdges) {
  using Policy = cpu_prefetch::timing::CrossCoreQualificationPolicy;
  const PolicyDirectionFixture fixture(-250'000, 250'000);
  const auto demo = fixture.evaluate(Policy::demo_only);
  const auto strict = fixture.evaluate(Policy::strict);
  ASSERT_TRUE(demo.has_value());
  ASSERT_TRUE(strict.has_value());
  EXPECT_TRUE(demo->passes);
  EXPECT_FALSE(strict->passes);
  EXPECT_EQ(demo->windows[0].width_picoseconds, 500'000U);
  EXPECT_TRUE(demo->windows[0].bounds_pass);
  EXPECT_TRUE(demo->windows[0].width_pass);
  const auto limits =
      cpu_prefetch::timing::cross_core_qualification_limits(Policy::demo_only);
  ASSERT_TRUE(limits.has_value());
  EXPECT_EQ(limits->interval_width_picoseconds, 500'000U);
  EXPECT_EQ(limits->offset_lower_picoseconds, -250'000);
  EXPECT_EQ(limits->offset_upper_picoseconds, 250'000);
  EXPECT_EQ(limits->midpoint_range_twice_picoseconds, 200'000U);
}

TEST(TimingQualification, DemoPolicyRejectsWidthAndOffsetBeyondItsEdges) {
  using Policy = cpu_prefetch::timing::CrossCoreQualificationPolicy;
  for (const auto bounds :
       {std::pair{-250'001, 249'999}, std::pair{-249'999, 250'001}}) {
    const PolicyDirectionFixture fixture(bounds.first, bounds.second);
    const auto evidence = fixture.evaluate(Policy::demo_only);
    ASSERT_TRUE(evidence.has_value());
    EXPECT_FALSE(evidence->passes);
    EXPECT_FALSE(evidence->windows[0].bounds_pass);
    EXPECT_TRUE(evidence->windows[0].width_pass);
  }
  const PolicyDirectionFixture wider(-250'001, 250'000);
  const auto evidence = wider.evaluate(Policy::demo_only);
  ASSERT_TRUE(evidence.has_value());
  EXPECT_FALSE(evidence->windows[0].width_pass);
  EXPECT_FALSE(evidence->passes);
}

TEST(TimingQualification, DemoMidpointRangeIsInclusiveAndRejectsOnePicosecondBeyond) {
  using Policy = cpu_prefetch::timing::CrossCoreQualificationPolicy;
  PolicyDirectionFixture fixture(-100'000, 100'000);
  fixture.exchanges[1].assign(fixture.exchanges[1].size(), fixture.sample(0, 200'000));
  const auto edge = fixture.evaluate(Policy::demo_only);
  ASSERT_TRUE(edge.has_value());
  EXPECT_EQ(edge->midpoint_range_twice_picoseconds, 200'000U);
  EXPECT_TRUE(edge->midpoint_drift_passes);
  EXPECT_TRUE(edge->passes);
  fixture.exchanges[1].assign(fixture.exchanges[1].size(), fixture.sample(0, 200'001));
  const auto beyond = fixture.evaluate(Policy::demo_only);
  ASSERT_TRUE(beyond.has_value());
  EXPECT_EQ(beyond->midpoint_range_twice_picoseconds, 200'001U);
  EXPECT_TRUE(beyond->interval_limits_pass);
  EXPECT_FALSE(beyond->midpoint_drift_passes);
  EXPECT_FALSE(beyond->passes);
}

TEST(TimingQualification, StrictDefaultRetainsOriginalInclusiveEdgesAndFlags) {
  using Policy = cpu_prefetch::timing::CrossCoreQualificationPolicy;
  PolicyDirectionFixture fixture(-100'000, 100'000);
  fixture.exchanges[1].assign(fixture.exchanges[1].size(), fixture.sample(0, 100'000));
  const auto edge = fixture.evaluate(Policy::strict);
  ASSERT_TRUE(edge.has_value());
  EXPECT_TRUE(edge->passes);
  EXPECT_EQ(edge->midpoint_range_twice_picoseconds, 100'000U);
  const std::array windows{cpu_prefetch::timing::CrossCoreWindowInput{
                               fixture.starts[0], fixture.exchanges[0]},
                           cpu_prefetch::timing::CrossCoreWindowInput{
                               fixture.starts[1], fixture.exchanges[1]},
                           cpu_prefetch::timing::CrossCoreWindowInput{
                               fixture.starts[2], fixture.exchanges[2]}};
  const auto defaults = cpu_prefetch::timing::evaluate_cross_core_direction(windows);
  ASSERT_TRUE(defaults.has_value());
  EXPECT_TRUE(defaults->passes);
  EXPECT_EQ(defaults->windows[0].width_picoseconds, 200'000U);
  fixture.exchanges[1].assign(fixture.exchanges[1].size(), fixture.sample(0, 100'001));
  const auto beyond = fixture.evaluate(Policy::strict);
  ASSERT_TRUE(beyond.has_value());
  EXPECT_FALSE(beyond->midpoint_drift_passes);
  EXPECT_FALSE(beyond->passes);
}

TEST(TimingQualification, DemoDoesNotRelaxSampleWindowSpanOrCausalGates) {
  using Policy = cpu_prefetch::timing::CrossCoreQualificationPolicy;
  for (const auto policy : {Policy::strict, Policy::demo_only}) {
    PolicyDirectionFixture count(-50'000, 50'000);
    for (auto& window : count.exchanges) {
      window.pop_back();
    }
    const auto wrong_count = count.evaluate(policy);
    ASSERT_TRUE(wrong_count.has_value());
    EXPECT_FALSE(wrong_count->accepted_policy_sample_count);
    EXPECT_FALSE(wrong_count->passes);
    count.exchanges[0].pop_back();
    EXPECT_FALSE(count.evaluate(policy).has_value());
    PolicyDirectionFixture span(-50'000, 50'000);
    --span.starts.back();
    const auto short_span = span.evaluate(policy);
    ASSERT_TRUE(short_span.has_value());
    EXPECT_FALSE(short_span->window_span_passes);
    EXPECT_FALSE(short_span->passes);
    PolicyDirectionFixture causal(-50'000, 50'000);
    causal.exchanges[0][0].request_receive = causal.exchanges[0][0].request_send - 1U;
    const auto regression = causal.evaluate(policy);
    ASSERT_TRUE(regression.has_value());
    EXPECT_EQ(regression->causal_regressions, 1U);
    EXPECT_FALSE(regression->passes);
    causal.exchanges[0][0].response_receive = causal.exchanges[0][0].response_send;
    const auto empty_interval = causal.evaluate(policy);
    ASSERT_TRUE(empty_interval.has_value());
    EXPECT_FALSE(empty_interval->windows[0].interval_nonempty);
    EXPECT_FALSE(empty_interval->passes);
    const std::array<cpu_prefetch::timing::CrossCoreWindowInput, 2> too_few{
        cpu_prefetch::timing::CrossCoreWindowInput{0U, span.exchanges[0]},
        cpu_prefetch::timing::CrossCoreWindowInput{60'000'000'000U, span.exchanges[1]}};
    EXPECT_FALSE(cpu_prefetch::timing::evaluate_cross_core_direction(too_few, policy)
                     .has_value());
  }
}

TEST(TimingQualification, InvalidCrossCorePolicyFailsClosed) {
  const auto invalid =
      static_cast<cpu_prefetch::timing::CrossCoreQualificationPolicy>(255U);
  EXPECT_FALSE(
      cpu_prefetch::timing::cross_core_qualification_limits(invalid).has_value());
  const PolicyDirectionFixture fixture(-50'000, 50'000);
  EXPECT_FALSE(fixture.evaluate(invalid).has_value());
  const cpu_prefetch::timing::CrossCorePairInput empty{};
  EXPECT_FALSE(
      cpu_prefetch::timing::evaluate_cross_core_pair(empty, invalid).has_value());
}

TEST(TimingCrossCoreExchange, AtomicSlotsAreAlwaysLockFreeAndCacheLineSeparated) {
  CrossCoreExchangeSlot slot;
  const auto evidence = slot.atomic_lock_free_evidence();
  EXPECT_TRUE(evidence.always_lock_free);
  EXPECT_TRUE(evidence.runtime_lock_free);
  EXPECT_EQ(evidence.atomic_pointer_width_bytes, sizeof(std::atomic<std::uint64_t>));
  EXPECT_EQ(evidence.atomic_pointer_alignment_bytes,
            alignof(std::atomic<std::uint64_t>));
}

TEST(TimingCrossCoreExchange,
     SlotWaitForReturnsAlreadyPublishedPayloadWithoutSpinning) {
  CrossCoreExchangeSlot slot;
  slot.publish(7U, 111U, 222U);
  const auto payload =
      slot.wait_for(7U, cpu_prefetch::timing::CrossCoreExchangeSpinLimit{1U});
  EXPECT_EQ(require_optional(payload).first, 111U);
  EXPECT_EQ(require_optional(payload).second, 222U);
}

TEST(TimingCrossCoreExchange, InitiatorTimesOutWhenResponderNeverAnswers) {
  CrossCoreExchangeChannel channel;
  std::atomic<std::uint64_t> clock{0U};
  const auto now = [&] { return clock.fetch_add(1U, std::memory_order_relaxed); };
  const auto result = cpu_prefetch::timing::initiate_cross_core_round_trip(
      channel, 1U, now, cpu_prefetch::timing::CrossCoreExchangeTimeoutPolicy{1'000U});
  EXPECT_FALSE(result.has_value());
}

TEST(TimingCrossCoreExchange, ActiveWaitIsOptInAndPreservesLegacyInitializers) {
  constexpr cpu_prefetch::timing::CrossCoreExchangeTimeoutPolicy defaults{};
  constexpr cpu_prefetch::timing::CrossCoreExchangeTimeoutPolicy legacy{123U, 456U};
  EXPECT_FALSE(defaults.active_wait);
  EXPECT_FALSE(legacy.active_wait);
  EXPECT_EQ(defaults.fast_spin_iterations, 2'000'000'000U);
  EXPECT_EQ(defaults.max_wait_ticks, 0U);
  EXPECT_EQ(legacy.fast_spin_iterations, 123U);
  EXPECT_EQ(legacy.max_wait_ticks, 456U);
}

TEST(TimingCrossCoreExchange, ActiveFallbackReceivesDeterministicallyDelayedPayload) {
  CrossCoreExchangeSlot slot;
  std::uint64_t reads = 0U;
  const auto now = [&] {
    const auto tick = reads++;
    if (tick == 2U) {
      slot.publish(9U, 333U, 444U);
    }
    return tick;
  };
  const auto payload = slot.wait_for(
      9U, now,
      cpu_prefetch::timing::CrossCoreExchangeTimeoutPolicy{
          .fast_spin_iterations = 0U, .max_wait_ticks = 10U, .active_wait = true});
  ASSERT_TRUE(payload.has_value());
  EXPECT_EQ(payload->first, 333U);
  EXPECT_EQ(payload->second, 444U);
  EXPECT_EQ(reads, 3U);
}

TEST(TimingCrossCoreExchange, ActiveFallbackTimesOutAtTheSameWallTickBoundary) {
  CrossCoreExchangeSlot slot;
  constexpr std::array<std::uint64_t, 5> ticks{1'000U, 1'000U, 1'001U, 1'003U, 1'004U};
  std::size_t reads = 0U;
  const auto now = [&] {
    if (reads >= ticks.size()) {
      throw std::logic_error("active fallback ignored its wall timeout");
    }
    return ticks[reads++];
  };
  const auto payload = slot.wait_for(
      9U, now,
      cpu_prefetch::timing::CrossCoreExchangeTimeoutPolicy{
          .fast_spin_iterations = 0U, .max_wait_ticks = 4U, .active_wait = true});
  EXPECT_FALSE(payload.has_value());
  EXPECT_EQ(reads, ticks.size());
}

TEST(TimingCrossCoreExchange, ActiveWaitWithoutWallBudgetStillFailsImmediately) {
  CrossCoreExchangeSlot slot;
  std::size_t reads = 0U;
  const auto now = [&] { return reads++; };
  const auto payload = slot.wait_for(
      9U, now,
      cpu_prefetch::timing::CrossCoreExchangeTimeoutPolicy{
          .fast_spin_iterations = 0U, .max_wait_ticks = 0U, .active_wait = true});
  EXPECT_FALSE(payload.has_value());
  EXPECT_EQ(reads, 0U);
}

TEST(TimingCrossCoreExchange, ActiveFallbackSupportsBothExchangeEndpoints) {
  constexpr cpu_prefetch::timing::CrossCoreExchangeTimeoutPolicy policy{
      .fast_spin_iterations = 0U, .max_wait_ticks = 10U, .active_wait = true};
  CrossCoreExchangeChannel initiator_channel;
  std::uint64_t initiator_tick = 100U;
  const auto initiator_now = [&] {
    const auto tick = initiator_tick++;
    if (tick == 102U) {
      initiator_channel.backward.publish(1U, 101U, 102U);
    }
    return tick;
  };
  const auto sample = cpu_prefetch::timing::initiate_cross_core_round_trip(
      initiator_channel, 1U, initiator_now, policy);
  ASSERT_TRUE(sample.has_value());
  EXPECT_EQ(sample->request_send, 100U);
  EXPECT_EQ(sample->request_receive, 101U);
  EXPECT_EQ(sample->response_send, 102U);
  EXPECT_EQ(sample->response_receive, 103U);

  CrossCoreExchangeChannel responder_channel;
  std::uint64_t responder_tick = 200U;
  const auto responder_now = [&] {
    const auto tick = responder_tick++;
    if (tick == 201U) {
      responder_channel.forward.publish(1U, 199U, 0U);
    }
    return tick;
  };
  EXPECT_TRUE(cpu_prefetch::timing::respond_to_cross_core_round_trip(
      responder_channel, 1U, responder_now, policy));
  const auto reply = responder_channel.backward.wait_for(
      1U, cpu_prefetch::timing::CrossCoreExchangeSpinLimit{1U});
  ASSERT_TRUE(reply.has_value());
  EXPECT_EQ(reply->first, 202U);
  EXPECT_EQ(reply->second, 203U);
}

// Regression test for the real bug this fallback fixes: at accepted scale,
// run_direction_initiator can legitimately sleep for real seconds between
// qualification windows while the responder side has already exhausted its
// fast spin waiting for the next window's first exchange -- without this
// fallback, that single timeout permanently desynchronized both sides'
// unconditionally-incremented sequence counters for the rest of the run.
TEST(TimingCrossCoreExchange, SlotWaitForSurvivesADelayedPublishViaWallClockFallback) {
  CrossCoreExchangeSlot slot;
  const auto now = [] {
    const auto reading = cpu_prefetch::timing::read_monotonic_raw_absolute();
    return reading.status == cpu_prefetch::timing::ClockReadStatus::ok
               ? reading.absolute_nanoseconds
               : 0U;
  };
  std::thread publisher([&] {
    std::this_thread::sleep_for(std::chrono::milliseconds(30));
    slot.publish(9U, 333U, 444U);
  });
  // A deliberately tiny fast-spin bound (so the fast path reliably exhausts
  // before the publisher above ever runs) plus a generous 2-second wall-
  // clock budget, comfortably covering the real 30ms delay.
  const auto payload = slot.wait_for(
      9U, now,
      cpu_prefetch::timing::CrossCoreExchangeTimeoutPolicy{1'000U, 2'000'000'000U});
  publisher.join();
  EXPECT_EQ(require_optional(payload).first, 333U);
  EXPECT_EQ(require_optional(payload).second, 444U);
}

TEST(TimingCrossCoreExchange,
     SlotWaitForStillTimesOutWhenPeerNeverPublishesWithinMaxWaitTicks) {
  CrossCoreExchangeSlot slot;
  const auto now = [] {
    const auto reading = cpu_prefetch::timing::read_monotonic_raw_absolute();
    return reading.status == cpu_prefetch::timing::ClockReadStatus::ok
               ? reading.absolute_nanoseconds
               : 0U;
  };
  const auto payload = slot.wait_for(
      9U, now,
      cpu_prefetch::timing::CrossCoreExchangeTimeoutPolicy{1'000U, 30'000'000U});
  EXPECT_FALSE(payload.has_value());
}

TEST(TimingCrossCoreExchange,
     TwoThreadsCompleteManyCausallyOrderedRoundTripsInBothDirections) {
  constexpr std::size_t kRoundTrips = 2'000U;
  CrossCoreExchangeChannel forward_channel;
  CrossCoreExchangeChannel backward_channel;
  std::atomic<std::uint64_t> shared_clock{0U};
  const auto now = [&] {
    return shared_clock.fetch_add(1U, std::memory_order_relaxed);
  };
  std::atomic<bool> start{false};

  std::vector<CrossCoreExchangeSample> producer_to_consumer;
  std::vector<CrossCoreExchangeSample> consumer_to_producer;
  bool producer_to_consumer_complete = false;
  bool consumer_to_producer_complete = false;

  std::thread producer([&] {
    while (!start.load(std::memory_order_acquire)) {
      std::this_thread::yield();
    }
    producer_to_consumer.reserve(kRoundTrips);
    for (std::uint64_t sequence = 1U; sequence <= kRoundTrips; ++sequence) {
      const auto sample = cpu_prefetch::timing::initiate_cross_core_round_trip(
          forward_channel, sequence, now);
      if (!sample.has_value()) {
        return;
      }
      producer_to_consumer.push_back(*sample);
    }
    producer_to_consumer_complete = true;
    for (std::uint64_t sequence = 1U; sequence <= kRoundTrips; ++sequence) {
      if (!cpu_prefetch::timing::respond_to_cross_core_round_trip(backward_channel,
                                                                  sequence, now)) {
        return;
      }
    }
  });
  std::thread consumer([&] {
    while (!start.load(std::memory_order_acquire)) {
      std::this_thread::yield();
    }
    for (std::uint64_t sequence = 1U; sequence <= kRoundTrips; ++sequence) {
      if (!cpu_prefetch::timing::respond_to_cross_core_round_trip(forward_channel,
                                                                  sequence, now)) {
        return;
      }
    }
    consumer_to_producer.reserve(kRoundTrips);
    for (std::uint64_t sequence = 1U; sequence <= kRoundTrips; ++sequence) {
      const auto sample = cpu_prefetch::timing::initiate_cross_core_round_trip(
          backward_channel, sequence, now);
      if (!sample.has_value()) {
        return;
      }
      consumer_to_producer.push_back(*sample);
    }
    consumer_to_producer_complete = true;
  });
  start.store(true, std::memory_order_release);
  producer.join();
  consumer.join();

  ASSERT_TRUE(producer_to_consumer_complete);
  ASSERT_TRUE(consumer_to_producer_complete);
  ASSERT_EQ(producer_to_consumer.size(), kRoundTrips);
  ASSERT_EQ(consumer_to_producer.size(), kRoundTrips);
  for (const auto* direction : {&producer_to_consumer, &consumer_to_producer}) {
    for (const auto& sample : *direction) {
      EXPECT_LT(sample.request_send, sample.request_receive);
      EXPECT_LE(sample.request_receive, sample.response_send);
      EXPECT_LT(sample.response_send, sample.response_receive);
    }
  }
}


}
