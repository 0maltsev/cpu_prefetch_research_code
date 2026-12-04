#include "cpu_prefetch/qualification/q15_clock_pair_qualification.hpp"

#include "cpu_prefetch/platform/owner_mapping.hpp"
#include "cpu_prefetch/protocol/json.hpp"
#include "cpu_prefetch/timing/clock.hpp"
#include "cpu_prefetch/timing/cross_core_exchange.hpp"

#include <charconv>
#include <limits>
#include <ostream>
#include <string_view>
#include <thread>
#include <utility>
#include <vector>

namespace cpu_prefetch::qualification {
namespace detail {

ClockCaptureParticipant::ClockCaptureParticipant(ClockCapturePhases& phases) noexcept
    : phases_(phases) {}

ClockCaptureParticipant::~ClockCaptureParticipant() {
  if (!prepared_) {
    phases_.preparation.arrive_and_drop();
  }
  if (!sampled_) {
    phases_.sampling.arrive_and_drop();
  }
}

void ClockCaptureParticipant::preparation_complete() {
  phases_.preparation.arrive_and_wait();
  prepared_ = true;
}

void ClockCaptureParticipant::sampling_complete() {
  phases_.sampling.arrive_and_wait();
  sampled_ = true;
}

auto relative_exchange_picoseconds(
    const std::optional<timing::CrossCoreExchangeSample>& sample,
    timing::ClockOrigin origin) noexcept
    -> std::optional<timing::CrossCoreExchangeSample> {
  if (!sample.has_value()) {
    return std::nullopt;
  }
  const auto request_send = timing::relative_clock_sample(origin, sample->request_send);
  const auto request_receive =
      timing::relative_clock_sample(origin, sample->request_receive);
  const auto response_send =
      timing::relative_clock_sample(origin, sample->response_send);
  const auto response_receive =
      timing::relative_clock_sample(origin, sample->response_receive);
  if (request_send.status != timing::ClockReadStatus::ok ||
      request_receive.status != timing::ClockReadStatus::ok ||
      response_send.status != timing::ClockReadStatus::ok ||
      response_receive.status != timing::ClockReadStatus::ok) {
    return std::nullopt;
  }
  return timing::CrossCoreExchangeSample{request_send.sample.relative_picoseconds,
                                         request_receive.sample.relative_picoseconds,
                                         response_send.sample.relative_picoseconds,
                                         response_receive.sample.relative_picoseconds};
}

void ClockDirectionCapture::record_exchange(
    const std::optional<timing::CrossCoreExchangeSample>& sample,
    timing::ClockOrigin origin, std::size_t window) {
  const auto converted = relative_exchange_picoseconds(sample, origin);
  if (!converted.has_value()) {
    valid = false;
    return;
  }
  exchanges[window].push_back(*converted);
}

auto ClockDirectionCapture::window_target(std::size_t window, std::uint64_t spacing,
                                          std::uint64_t phase_start) const noexcept
    -> std::uint64_t {
  const auto anchor = window == 0U ? phase_start : starts.front();
  return anchor + static_cast<std::uint64_t>(window) * spacing;
}

auto ClockDirectionCapture::windows() const
    -> std::vector<timing::CrossCoreWindowInput> {
  std::vector<timing::CrossCoreWindowInput> result;
  result.reserve(starts.size());
  for (std::size_t window = 0U; window < starts.size(); ++window) {
    result.push_back(timing::CrossCoreWindowInput{starts[window], exchanges[window]});
  }
  return result;
}

auto evaluate_captured_clock_pair(const ClockDirectionCapture& producer_to_consumer,
                                  const ClockDirectionCapture& consumer_to_producer,
                                  bool producer_responses_complete,
                                  bool consumer_responses_complete)
    -> std::optional<timing::CrossCorePairEvidence> {
  return evaluate_captured_clock_pair(
      producer_to_consumer, consumer_to_producer, producer_responses_complete,
      consumer_responses_complete, timing::CrossCoreQualificationPolicy::strict);
}

auto evaluate_captured_clock_pair(const ClockDirectionCapture& producer_to_consumer,
                                  const ClockDirectionCapture& consumer_to_producer,
                                  bool producer_responses_complete,
                                  bool consumer_responses_complete,
                                  timing::CrossCoreQualificationPolicy policy)
    -> std::optional<timing::CrossCorePairEvidence> {
  if (!producer_to_consumer.valid || !consumer_to_producer.valid ||
      !producer_responses_complete || !consumer_responses_complete) {
    return std::nullopt;
  }
  const auto producer_windows = producer_to_consumer.windows();
  const auto consumer_windows = consumer_to_producer.windows();
  return timing::evaluate_cross_core_pair({producer_windows, consumer_windows}, policy);
}

} // namespace detail

namespace {

struct PerCoreCapture final {
  bool pinned;
  std::optional<timing::PerCoreQualificationEvidence> evidence;
};

// Pair authorization belongs to the caller. Preserve the clock qualification's
// affinity/actual-CPU checks without importing the probe's legacy CPU domain or
// adding the owner's unrelated thread-ID/fault acceptance requirements.
[[nodiscard]] auto affinity_matches(const platform::OwnerThreadObservation& observed,
                                    std::uint32_t cpu) noexcept -> bool {
  return observed.affinity.zero_return() && observed.affinity_cpu_count == 1 &&
         observed.requested_cpu_in_affinity &&
         observed.current_cpu.nonnegative_return() &&
         observed.current_cpu.return_value == static_cast<std::int64_t>(cpu);
}

[[nodiscard]] auto capture_per_core(std::uint32_t cpu,
                                    const ClockPairQualificationCounts& counts,
                                    detail::ClockCapturePhases& phases)
    -> PerCoreCapture {
  detail::ClockCaptureParticipant participant(phases);
  platform::LinuxOwnerMemoryOperations operations;
  const auto bound = operations.bind_current_thread(cpu);
  if (!bound.zero_return()) {
    return {false, std::nullopt};
  }
  const auto before = operations.observe_current_thread(cpu);
  if (!affinity_matches(before, cpu)) {
    return {true, std::nullopt};
  }

  std::size_t call_failures = 0U;
  std::size_t invalid_timespecs = 0U;
  for (std::size_t index = 0U; index < counts.prime_read_count; ++index) {
    if (timing::read_monotonic_raw_absolute().status != timing::ClockReadStatus::ok) {
      ++call_failures;
    }
  }

  const auto origin = timing::MonotonicRawClock::capture_origin();
  if (origin.status != timing::ClockReadStatus::ok) {
    return {true, std::nullopt};
  }
  timing::MonotonicRawClock clock({origin.absolute_nanoseconds});
  // Value-initialized (not reserve()+push_back()) so every page is really
  // written -- and so really faulted in -- before the timed loop starts,
  // rather than lazily on each element's first touch during it; a real
  // stand run found ~57,000 minor page faults during this loop, the same
  // order of magnitude as first-touching this vector's ~19,500 pages.
  std::vector<std::uint64_t> timestamps(counts.delta_count + 1U, 0U);
  participant.preparation_complete();
  for (std::size_t index = 0U; index <= counts.delta_count; ++index) {
    const auto reading = clock.read();
    switch (reading.status) {
    case timing::ClockReadStatus::ok:
      timestamps[index] = reading.sample.relative_picoseconds;
      break;
    case timing::ClockReadStatus::call_failed:
      ++call_failures;
      timestamps[index] = index == 0U ? 0U : timestamps[index - 1U];
      break;
    default:
      ++invalid_timespecs;
      timestamps[index] = index == 0U ? 0U : timestamps[index - 1U];
      break;
    }
  }

  participant.sampling_complete();
  const auto after = operations.observe_current_thread(cpu);
  const bool affinity_held = affinity_matches(after, cpu);

  const timing::PerCoreQualificationInput input{
      timestamps,        counts.prime_read_count, call_failures,
      invalid_timespecs, affinity_held,           true,
      affinity_held,     affinity_held,
  };
  return {true, timing::evaluate_per_core_qualification(input)};
}

[[nodiscard]] auto now_absolute_nanoseconds(bool& valid) -> std::uint64_t {
  const auto reading = timing::read_monotonic_raw_absolute();
  valid = valid && reading.status == timing::ClockReadStatus::ok;
  return reading.status == timing::ClockReadStatus::ok ? reading.absolute_nanoseconds
                                                       : 0U;
}

// One direction's windows: the initiator side of `channel`, paired with a
// concurrent run_direction_responder call on the other thread, coordinated
// only via the channel's atomics.
[[nodiscard]] auto run_direction_initiator(timing::CrossCoreExchangeChannel& channel,
                                           const ClockPairQualificationCounts& counts,
                                           timing::ClockOrigin origin)
    -> detail::ClockDirectionCapture {
  detail::ClockDirectionCapture capture{
      std::vector<std::uint64_t>(counts.window_count),
      std::vector<std::vector<timing::CrossCoreExchangeSample>>(counts.window_count)};
  bool clock_valid = true;
  const auto now = [&] { return now_absolute_nanoseconds(clock_valid); };
  const auto phase_start = now();
  if (!clock_valid) {
    capture.valid = false;
    return capture;
  }
  const auto spacing =
      counts.window_count > 1U
          ? counts.minimum_window_start_span_nanoseconds / (counts.window_count - 1U)
          : 0U;
  std::uint64_t sequence = 0U;
  for (std::size_t window = 0U; window < counts.window_count; ++window) {
    const auto target = capture.window_target(window, spacing, phase_start);
    while (true) {
      const auto observed = now();
      if (!clock_valid) {
        capture.valid = false;
        return capture;
      }
      if (observed >= target) {
        break;
      }
      runner::X86PauseRelax{}.relax();
    }
    capture.starts[window] = now();
    if (!clock_valid) {
      capture.valid = false;
      return capture;
    }
    capture.exchanges[window].reserve(counts.exchanges_per_window);
    for (std::size_t index = 0U; index < counts.exchanges_per_window; ++index) {
      ++sequence;
      const auto sample = timing::initiate_cross_core_round_trip(
          channel, sequence, now,
          timing::CrossCoreExchangeTimeoutPolicy{
              .fast_spin_iterations = timing::kCrossCoreExchangeMaximumSpinIterations,
              .max_wait_ticks = counts.minimum_window_start_span_nanoseconds,
              .active_wait = true});
      capture.record_exchange(sample, origin, window);
      if (!capture.valid || !clock_valid) {
        capture.valid = false;
        return capture;
      }
    }
  }
  capture.valid = capture.valid && clock_valid;
  return capture;
}

[[nodiscard]] auto run_direction_responder(timing::CrossCoreExchangeChannel& channel,
                                           const ClockPairQualificationCounts& counts)
    -> bool {
  bool clock_valid = true;
  const auto now = [&] { return now_absolute_nanoseconds(clock_valid); };
  const auto total = counts.window_count * counts.exchanges_per_window;
  for (std::uint64_t sequence = 1U; sequence <= total; ++sequence) {
    const bool responded = timing::respond_to_cross_core_round_trip(
        channel, sequence, now,
        timing::CrossCoreExchangeTimeoutPolicy{
            .fast_spin_iterations = timing::kCrossCoreExchangeMaximumSpinIterations,
            .max_wait_ticks = counts.minimum_window_start_span_nanoseconds,
            .active_wait = true});
    if (!responded || !clock_valid) {
      return false;
    }
  }
  return true;
}

} // namespace

auto per_core_passes(const timing::PerCoreQualificationEvidence& evidence,
                     timing::CrossCoreQualificationPolicy policy) noexcept -> bool {
  switch (policy) {
  case timing::CrossCoreQualificationPolicy::strict:
  case timing::CrossCoreQualificationPolicy::demo_only:
    return evidence.passes;
  case timing::CrossCoreQualificationPolicy::demo_tail_only: {
    const auto& sequence = evidence.sequence;
    return sequence.delta_count == timing::kQualificationDeltaCount &&
           sequence.accepted_policy_sample_count && sequence.regression_count == 0U &&
           sequence.equal_count <= 10U &&
           sequence.p999_delta_picoseconds <= 1'000'000U &&
           sequence.p99999_delta_picoseconds <= 20'000'000U &&
           evidence.prime_count_passes && evidence.read_status_passes &&
           evidence.affinity_passes;
  }
  }
  return false;
}

auto parse_clock_pair_tool_arguments(std::span<const std::string_view> arguments)
    -> std::optional<ClockPairToolRequest> {
  if (arguments.size() == 1U) {
    if (arguments[0] == "--self-test") {
      return ClockPairToolRequest{ClockPairToolAction::self_test, {}, std::nullopt};
    }
    if (arguments[0] == "--help" || arguments[0] == "-h") {
      return ClockPairToolRequest{ClockPairToolAction::help, {}, std::nullopt};
    }
    return std::nullopt;
  }
  if ((arguments.size() != 2U && arguments.size() != 4U && arguments.size() != 6U) ||
      arguments[0] != "--qualify-pair" ||
      (arguments[1] != "near" && arguments[1] != "far")) {
    return std::nullopt;
  }
  ClockPairToolRequest request{ClockPairToolAction::qualify_pair, arguments[1],
                               std::nullopt};
  if (arguments.size() == 2U) {
    return request;
  }
  if (arguments.size() == 6U) {
    if (arguments[2] != "--output" || arguments[4] != "--clock-policy" ||
        (arguments[5] != timing::kDemoClockQualificationPolicyId &&
         arguments[5] != timing::kDemoTailClockQualificationPolicyId)) {
      return std::nullopt;
    }
    request.output_path = arguments[3];
    request.policy = arguments[5] == timing::kDemoTailClockQualificationPolicyId
                         ? timing::CrossCoreQualificationPolicy::demo_tail_only
                         : timing::CrossCoreQualificationPolicy::demo_only;
    return request;
  }
  if (arguments[2] == "--output") {
    request.output_path = arguments[3];
    return request;
  }
  if (arguments[2] != "--prime-read-count" && arguments[2] != "--delta-count") {
    return std::nullopt;
  }
  if (arguments[3].empty()) {
    return std::nullopt;
  }
  std::size_t count = 0U;
  const auto [pointer, error] = std::from_chars(
      arguments[3].data(), arguments[3].data() + arguments[3].size(), count);
  if (error != std::errc{} || pointer != arguments[3].data() + arguments[3].size()) {
    return std::nullopt;
  }
  if (arguments[2] == "--prime-read-count") {
    request.counts.prime_read_count = count;
  } else {
    request.counts.delta_count = count;
  }
  return request;
}

auto serialize_clock_pair_raw(std::string_view pair_name, runner::WorkerPair pair,
                              const ClockPairQualificationResult& result)
    -> std::optional<std::string> {
  namespace json = protocol::json;
  const auto limits = timing::cross_core_qualification_limits(result.policy);
  if (!limits.has_value() || !result.producer_per_core.has_value() ||
      !result.consumer_per_core.has_value() || !result.cross_core.has_value()) {
    return std::nullopt;
  }
  const auto unsigned_value = [](std::uint64_t value) {
    return json::Value(json::Number{json::Number::Kind::unsigned_integer,
                                    std::to_string(value), value});
  };
  const auto signed_value = [](std::int64_t value) {
    return json::Value(
        json::Number{json::Number::Kind::signed_integer, std::to_string(value), value});
  };
  const auto& cross_core = *result.cross_core;
  json::Value::Object document{
      {"schema_version",
       json::Value(std::string("cpu-prefetch-stage17-q15-clock-pair-raw/1"))},
      {"pair", json::Value(std::string(pair_name))},
      {"producer_cpu", unsigned_value(pair.producer_cpu)},
      {"consumer_cpu", unsigned_value(pair.consumer_cpu)},
      {"producer_pinned", json::Value(result.producer_pinned)},
      {"consumer_pinned", json::Value(result.consumer_pinned)},
      {"producer_prime_read_count",
       unsigned_value(kAcceptedClockPairQualificationCounts.prime_read_count)},
      {"consumer_prime_read_count",
       unsigned_value(kAcceptedClockPairQualificationCounts.prime_read_count)},
      {"producer_delta_count",
       unsigned_value(result.producer_per_core->sequence.delta_count)},
      {"consumer_delta_count",
       unsigned_value(result.consumer_per_core->sequence.delta_count)},
      {"producer_to_consumer_window_count",
       unsigned_value(cross_core.producer_to_consumer.windows.size())},
      {"consumer_to_producer_window_count",
       unsigned_value(cross_core.consumer_to_producer.windows.size())},
      {"exchanges_per_window",
       unsigned_value(cross_core.producer_to_consumer.exchange_count_per_window)},
      {"producer_per_core_passed",
       json::Value(per_core_passes(*result.producer_per_core, result.policy))},
      {"consumer_per_core_passed",
       json::Value(per_core_passes(*result.consumer_per_core, result.policy))},
      {"cross_core_passed", json::Value(cross_core.passes)},
  };
  if (result.policy != timing::CrossCoreQualificationPolicy::strict) {
    if (!result.strict_cross_core.has_value()) {
      return std::nullopt;
    }
    const auto direction_value =
        [&](const timing::CrossCoreDirectionEvidence& direction,
            const std::vector<std::uint64_t>& starts) -> std::optional<json::Value> {
      if (starts.size() != timing::kCrossCoreWindowCount) {
        return std::nullopt;
      }
      json::Value span;
      if (starts.back() >= starts.front()) {
        span = unsigned_value(starts.back() - starts.front());
      } else {
        const auto difference = starts.front() - starts.back();
        if (difference >
            static_cast<std::uint64_t>(std::numeric_limits<std::int64_t>::max())) {
          return std::nullopt;
        }
        span = signed_value(-static_cast<std::int64_t>(difference));
      }
      json::Value::Array windows;
      for (const auto& window : direction.windows) {
        windows.emplace_back(json::Value::Object{
            {"lower_picoseconds", signed_value(window.lower_picoseconds)},
            {"upper_picoseconds", signed_value(window.upper_picoseconds)},
            {"width_picoseconds", unsigned_value(window.width_picoseconds)},
            {"midpoint_twice_picoseconds",
             signed_value(window.midpoint_twice_picoseconds)},
            {"interval_nonempty", json::Value(window.interval_nonempty)},
        });
      }
      return json::Value(json::Value::Object{
          {"exchange_count_per_window",
           unsigned_value(direction.exchange_count_per_window)},
          {"causal_regressions", unsigned_value(direction.causal_regressions)},
          {"window_start_span_nanoseconds", std::move(span)},
          {"midpoint_range_twice_picoseconds",
           unsigned_value(direction.midpoint_range_twice_picoseconds)},
          {"windows", json::Value(std::move(windows))},
      });
    };
    auto forward =
        direction_value(cross_core.producer_to_consumer,
                        result.producer_to_consumer_window_starts_nanoseconds);
    auto reverse =
        direction_value(cross_core.consumer_to_producer,
                        result.consumer_to_producer_window_starts_nanoseconds);
    if (!forward.has_value() || !reverse.has_value()) {
      return std::nullopt;
    }
    document["schema_version"] =
        json::Value(std::string("cpu-prefetch-stage18-demo-clock-pair-raw/2"));
    document.emplace("policy_id",
                     json::Value(std::string(timing::kDemoClockQualificationPolicyId)));
    document.emplace("policy_limits",
                     json::Value(json::Value::Object{
                         {"interval_width_picoseconds",
                          unsigned_value(limits->interval_width_picoseconds)},
                         {"offset_lower_picoseconds",
                          signed_value(limits->offset_lower_picoseconds)},
                         {"offset_upper_picoseconds",
                          signed_value(limits->offset_upper_picoseconds)},
                         {"midpoint_range_twice_picoseconds",
                          unsigned_value(limits->midpoint_range_twice_picoseconds)},
                     }));
    document.emplace("strict_cross_core_passed",
                     json::Value(result.strict_cross_core->passes));
    document.emplace("strict_pair_passed", json::Value(result.strict_pair_passed));
    document.emplace("cross_core_observations",
                     json::Value(json::Value::Object{
                         {"producer_to_consumer", std::move(*forward)},
                         {"consumer_to_producer", std::move(*reverse)},
                     }));
  }
  if (result.policy == timing::CrossCoreQualificationPolicy::demo_tail_only) {
    const auto per_core_limits = [&](std::uint64_t tail) {
      return json::Value(json::Value::Object{
          {"p999_delta_picoseconds", unsigned_value(1'000'000U)},
          {"p99999_delta_picoseconds", unsigned_value(tail)},
      });
    };
    const auto observation = [&](const timing::PerCoreQualificationEvidence& evidence) {
      const auto& sequence = evidence.sequence;
      return json::Value(json::Value::Object{
          {"delta_count", unsigned_value(sequence.delta_count)},
          {"regression_count", unsigned_value(sequence.regression_count)},
          {"equal_count", unsigned_value(sequence.equal_count)},
          {"p999_delta_picoseconds", unsigned_value(sequence.p999_delta_picoseconds)},
          {"p99999_delta_picoseconds",
           unsigned_value(sequence.p99999_delta_picoseconds)},
          {"maximum_delta_picoseconds",
           unsigned_value(sequence.maximum_delta_picoseconds)},
          {"accepted_policy_sample_count",
           json::Value(sequence.accepted_policy_sample_count)},
          {"prime_count_passes", json::Value(evidence.prime_count_passes)},
          {"read_status_passes", json::Value(evidence.read_status_passes)},
          {"affinity_passes", json::Value(evidence.affinity_passes)},
          {"strict_passed", json::Value(evidence.passes)},
          {"selected_passed", json::Value(per_core_passes(evidence, result.policy))},
      });
    };
    document["schema_version"] =
        json::Value(std::string("cpu-prefetch-stage18-demo-clock-pair-raw/3"));
    document["policy_id"] =
        json::Value(std::string(timing::kDemoTailClockQualificationPolicyId));
    document.emplace("per_core_policy_limits", per_core_limits(20'000'000U));
    document.emplace("strict_per_core_policy_limits", per_core_limits(10'000'000U));
    document.emplace("per_core_observations",
                     json::Value(json::Value::Object{
                         {"producer", observation(*result.producer_per_core)},
                         {"consumer", observation(*result.consumer_per_core)},
                     }));
  }
  const auto serialized = json::canonicalize(json::Value(std::move(document)));
  if (!serialized || serialized.value().size() > 8'192U) {
    return std::nullopt;
  }
  return serialized.value();
}

void write_clock_pair_cross_core_diagnostics(
    std::ostream& output, const ClockPairQualificationResult& result) {
  if (!result.cross_core.has_value()) {
    return;
  }
  const auto write_direction = [&](std::string_view name,
                                   const timing::CrossCoreDirectionEvidence& direction,
                                   const std::vector<std::uint64_t>& starts) {
    output << "q15-clock-pair-qualification: cross_core direction=" << name
           << " exchange_count_per_window=" << direction.exchange_count_per_window
           << " causal_regressions=" << direction.causal_regressions
           << " accepted_policy_sample_count=" << direction.accepted_policy_sample_count
           << " window_start_span_nanoseconds=";
    if (starts.size() == direction.windows.size() && starts.back() >= starts.front()) {
      output << starts.back() - starts.front();
    } else {
      output << "UNAVAILABLE";
    }
    output << " window_span_passes=" << direction.window_span_passes
           << " interval_limits_pass=" << direction.interval_limits_pass
           << " midpoint_range_twice_picoseconds="
           << direction.midpoint_range_twice_picoseconds
           << " midpoint_drift_passes=" << direction.midpoint_drift_passes
           << " limits_pass=" << direction.limits_pass << " passes=" << direction.passes
           << '\n';
    for (std::size_t window = 0U; window < direction.windows.size(); ++window) {
      const auto& evidence = direction.windows[window];
      output << "q15-clock-pair-qualification: cross_core_window direction=" << name
             << " window=" << window
             << " exchange_count=" << direction.exchange_count_per_window
             << " start_absolute_nanoseconds=";
      if (window < starts.size()) {
        output << starts[window];
      } else {
        output << "UNAVAILABLE";
      }
      output << " lower_picoseconds=" << evidence.lower_picoseconds
             << " upper_picoseconds=" << evidence.upper_picoseconds
             << " width_picoseconds=" << evidence.width_picoseconds
             << " midpoint_twice_picoseconds=" << evidence.midpoint_twice_picoseconds
             << " interval_nonempty=" << evidence.interval_nonempty
             << " bounds_pass=" << evidence.bounds_pass
             << " width_pass=" << evidence.width_pass << '\n';
    }
  };
  write_direction("producer_to_consumer", result.cross_core->producer_to_consumer,
                  result.producer_to_consumer_window_starts_nanoseconds);
  write_direction("consumer_to_producer", result.cross_core->consumer_to_producer,
                  result.consumer_to_producer_window_starts_nanoseconds);
}

auto run_clock_pair_qualification(runner::WorkerPair pair,
                                  const ClockPairQualificationCounts& counts)
    -> ClockPairQualificationResult {
  return run_clock_pair_qualification(pair, counts,
                                      timing::CrossCoreQualificationPolicy::strict);
}

auto run_clock_pair_qualification(runner::WorkerPair pair,
                                  const ClockPairQualificationCounts& counts,
                                  timing::CrossCoreQualificationPolicy policy)
    -> ClockPairQualificationResult {
  ClockPairQualificationResult result{};
  result.policy = policy;
  if (!timing::cross_core_qualification_limits(policy).has_value()) {
    return result;
  }

  std::optional<PerCoreCapture> producer_capture;
  std::optional<PerCoreCapture> consumer_capture;
  detail::ClockCapturePhases per_core_phases;
  std::atomic<bool> per_core_start{false};
  std::thread producer_per_core([&] {
    while (!per_core_start.load(std::memory_order_acquire)) {
      std::this_thread::yield();
    }
    try {
      producer_capture = capture_per_core(pair.producer_cpu, counts, per_core_phases);
    } catch (...) {
      producer_capture = PerCoreCapture{false, std::nullopt};
    }
  });
  std::thread consumer_per_core([&] {
    while (!per_core_start.load(std::memory_order_acquire)) {
      std::this_thread::yield();
    }
    try {
      consumer_capture = capture_per_core(pair.consumer_cpu, counts, per_core_phases);
    } catch (...) {
      consumer_capture = PerCoreCapture{false, std::nullopt};
    }
  });
  per_core_start.store(true, std::memory_order_release);
  producer_per_core.join();
  consumer_per_core.join();

  result.producer_pinned = producer_capture.has_value() && producer_capture->pinned;
  result.consumer_pinned = consumer_capture.has_value() && consumer_capture->pinned;
  result.producer_per_core =
      producer_capture.has_value() ? producer_capture->evidence : std::nullopt;
  result.consumer_per_core =
      consumer_capture.has_value() ? consumer_capture->evidence : std::nullopt;
  if (!result.producer_pinned || !result.consumer_pinned ||
      !result.producer_per_core.has_value() || !result.consumer_per_core.has_value()) {
    result.complete = false;
    result.passes = false;
    return result;
  }

  const auto cross_core_origin = timing::MonotonicRawClock::capture_origin();
  if (cross_core_origin.status != timing::ClockReadStatus::ok) {
    return result;
  }
  const timing::ClockOrigin exchange_origin{cross_core_origin.absolute_nanoseconds};
  timing::CrossCoreExchangeChannel producer_to_consumer_channel;
  timing::CrossCoreExchangeChannel consumer_to_producer_channel;
  std::optional<detail::ClockDirectionCapture> producer_to_consumer_capture;
  std::optional<detail::ClockDirectionCapture> consumer_to_producer_capture;
  bool producer_responses_complete = false;
  bool consumer_responses_complete = false;
  std::atomic<bool> cross_core_start{false};

  std::thread producer_side([&] {
    while (!cross_core_start.load(std::memory_order_acquire)) {
      std::this_thread::yield();
    }
    platform::LinuxOwnerMemoryOperations operations;
    if (!operations.bind_current_thread(pair.producer_cpu).zero_return()) {
      return;
    }
    producer_to_consumer_capture =
        run_direction_initiator(producer_to_consumer_channel, counts, exchange_origin);
    if (!producer_to_consumer_capture->valid) {
      return;
    }
    producer_responses_complete =
        run_direction_responder(consumer_to_producer_channel, counts);
  });
  std::thread consumer_side([&] {
    while (!cross_core_start.load(std::memory_order_acquire)) {
      std::this_thread::yield();
    }
    platform::LinuxOwnerMemoryOperations operations;
    if (!operations.bind_current_thread(pair.consumer_cpu).zero_return()) {
      return;
    }
    consumer_responses_complete =
        run_direction_responder(producer_to_consumer_channel, counts);
    if (!consumer_responses_complete) {
      return;
    }
    consumer_to_producer_capture =
        run_direction_initiator(consumer_to_producer_channel, counts, exchange_origin);
  });
  cross_core_start.store(true, std::memory_order_release);
  producer_side.join();
  consumer_side.join();

  if (!producer_to_consumer_capture.has_value() ||
      !consumer_to_producer_capture.has_value()) {
    result.complete = false;
    result.passes = false;
    return result;
  }
  result.strict_cross_core = detail::evaluate_captured_clock_pair(
      *producer_to_consumer_capture, *consumer_to_producer_capture,
      producer_responses_complete, consumer_responses_complete);
  result.cross_core =
      policy == timing::CrossCoreQualificationPolicy::strict
          ? result.strict_cross_core
          : detail::evaluate_captured_clock_pair(
                *producer_to_consumer_capture, *consumer_to_producer_capture,
                producer_responses_complete, consumer_responses_complete, policy);
  result.producer_to_consumer_window_starts_nanoseconds =
      std::move(producer_to_consumer_capture->starts);
  result.consumer_to_producer_window_starts_nanoseconds =
      std::move(consumer_to_producer_capture->starts);
  result.complete =
      result.producer_per_core.has_value() && result.consumer_per_core.has_value() &&
      result.cross_core.has_value() && result.strict_cross_core.has_value();
  result.passes =
      result.complete && per_core_passes(*result.producer_per_core, policy) &&
      per_core_passes(*result.consumer_per_core, policy) && result.cross_core->passes;
  result.strict_pair_passed = result.complete && result.producer_per_core->passes &&
                              result.consumer_per_core->passes &&
                              result.strict_cross_core->passes;
  return result;
}

} // namespace cpu_prefetch::qualification
