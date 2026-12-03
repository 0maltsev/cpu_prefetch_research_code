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
using cpu_prefetch::timing::CrossCoreExchangeChannel;
using cpu_prefetch::timing::CrossCoreExchangeSample;
using cpu_prefetch::timing::CrossCoreExchangeSlot;
template <typename Value>
[[nodiscard]] auto require_optional(const std::optional<Value>& value) -> const Value& {
  if (!value.has_value()) {
    throw std::logic_error("required test value is absent");
  }
  return value.value();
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
