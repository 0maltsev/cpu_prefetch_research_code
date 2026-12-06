#include "cpu_prefetch/platform/platform.hpp"
#include "cpu_prefetch/platform/q15_msr.hpp"
#include "cpu_prefetch/qualification/q15_clock_pair_qualification.hpp"
#include "cpu_prefetch/runner/runner.hpp"
#include "cpu_prefetch/timing/cross_core_exchange.hpp"

#include <array>
#include <atomic>
#include <fstream>
#include <iostream>
#include <optional>
#include <string>
#include <string_view>

namespace {

using cpu_prefetch::qualification::ClockPairQualificationCounts;
using cpu_prefetch::qualification::ClockPairQualificationResult;
using cpu_prefetch::qualification::kAcceptedClockPairQualificationCounts;
using cpu_prefetch::qualification::run_clock_pair_qualification;
using cpu_prefetch::runner::kFarWorkerPair;
using cpu_prefetch::runner::kFarWorkerPairV5;
using cpu_prefetch::runner::kNearWorkerPair;
using cpu_prefetch::runner::WorkerPair;

void usage(std::ostream& output) {
  output << "Usage:\n"
         << "  cpu_prefetch_q15_clock_qualification_tool --self-test\n"
         << "  cpu_prefetch_q15_clock_qualification_tool --qualify-pair near|far "
            "[--output PATH]\n"
         << "  cpu_prefetch_q15_clock_qualification_tool --qualify-pair near|far "
            "--output PATH --clock-policy CLOCK-QUAL-LMRV2-DEMO-ONLY\n"
            "  cpu_prefetch_q15_clock_qualification_tool --qualify-pair near|far "
            "--output PATH --clock-policy CLOCK-QUAL-LMRV3-DEMO-ONLY\n"
         << "  cpu_prefetch_q15_clock_qualification_tool --qualify-pair near|far "
            "--prime-read-count N\n"
         << "  cpu_prefetch_q15_clock_qualification_tool --qualify-pair near|far "
            "--delta-count N\n\n"
         << "ADR-0150. --qualify-pair runs the full frozen-constant "
            "per-core-then-cross-core measurement for real on this machine's "
            "CPUs (production repeat scale: "
         << cpu_prefetch::timing::kQualificationPrimeReadCount << " prime reads + "
         << cpu_prefetch::timing::kQualificationDeltaCount << " delta reads per core, "
         << cpu_prefetch::timing::kCrossCoreWindowCount << " windows of "
         << cpu_prefetch::timing::kCrossCoreExchangeCountPerWindow
         << " exchanges per direction, spanning at least "
         << cpu_prefetch::timing::kMinimumCrossCoreWindowStartSpanNanoseconds /
                1'000'000'000ULL
         << " real seconds). It requires a registered CPU mapping with an "
            "accepted CPU set (currently family 06 model 55H or 3EH) and does not "
            "validate or grant authority; real qualification evidence also "
            "requires this to run on the accepted stand. --output writes a raw, "
            "partial pre-envelope artifact (schema stage17-q15-clock-pair-raw-v1) "
            "covering only what this tool actually measures: prime/delta counts, "
            "window counts, exchanges per window, and per-core/cross-core "
            "pass/fail. It deliberately omits traced_call_count/"
            "traced_syscall_count/before_block_repeat -- no real VDSO call/"
            "syscall tracer or post-measurement block-repeat timestamp capture "
            "exists in this codebase yet, so those SELECTED_PAIR_CLOCK envelope "
            "fields cannot be derived from this artifact alone. Only written "
            "when the measurement completes (producer_pinned, consumer_pinned, "
            "and complete all true); a completed-but-failing measurement is "
            "still written, since the raw artifact reports real facts, not a "
            "verdict. --prime-read-count N / --delta-count N replace the "
            "frozen prime read count / delta read count for a diagnostic "
            "run only -- the matching accepted_policy_sample_count check "
            "will correctly read false since N no longer matches the "
            "accepted constant, this can never produce real qualification "
            "evidence, and it cannot be combined with --output.\n"
         << "The exact --output PATH --clock-policy CLOCK-QUAL-LMRV2-DEMO-ONLY "
            "suffix explicitly selects the exploratory raw-v2 policy and retains "
            "both selected and strict outcomes from the same observations.\n"
         << "The exact --output PATH --clock-policy CLOCK-QUAL-LMRV3-DEMO-ONLY "
            "suffix selects raw-v3 with a 20000000ps per-core p99.999 limit "
            "and the same cross-core limits as raw-v2. Strict diagnostics remain "
            "available from the same observations.\n";
}

// Returns the real CPU's far worker pair iff a hardware-prefetch mapping is
// registered for it AND that mapping has an accepted CPU set (ADR-0043's or
// ADR-0173's pair-identity ADR) -- i.e. iff a real Q15 clock-pair
// qualification is possible at all on this machine right now.
[[nodiscard]] auto require_selected_model() -> std::optional<WorkerPair> {
  const auto identity = cpu_prefetch::platform::read_x86_family_model();
  const auto mapping =
      identity
          ? cpu_prefetch::platform::find_hardware_prefetch_mapping(identity.value())
          : std::nullopt;
  if (!identity || !mapping || !mapping->control_cpus.has_value()) {
    std::cerr
        << "q15-clock-tool: FAIL rule=Q15-CPUID-REGISTERED before_hardware=true\n";
    return std::nullopt;
  }
  if (identity.value().model == cpu_prefetch::platform::kIntelModel3E) {
    return kFarWorkerPairV5;
  }
  return kFarWorkerPair;
}

auto self_test() -> int {
  // Touches no hardware and pins no thread: exercises the exchange
  // primitive with a synthetic clock only, the same "device=NOT_OPENED"
  // boundary every other q15 tool's --self-test observes.
  cpu_prefetch::timing::CrossCoreExchangeChannel channel;
  std::atomic<std::uint64_t> synthetic_clock{0U};
  const auto now = [&] {
    return synthetic_clock.fetch_add(1U, std::memory_order_relaxed);
  };
  channel.forward.publish(1U, 100U, 0U);
  const auto request = channel.forward.wait_for(
      1U, cpu_prefetch::timing::CrossCoreExchangeSpinLimit{1U});
  channel.backward.publish(1U, 200U, 300U);
  const auto reply = channel.backward.wait_for(
      1U, cpu_prefetch::timing::CrossCoreExchangeSpinLimit{1U});
  const auto evidence = channel.forward.atomic_lock_free_evidence();
  static_cast<void>(now());
  if (!request.has_value() || request->first != 100U || !reply.has_value() ||
      reply->first != 200U || reply->second != 300U || !evidence.always_lock_free) {
    std::cerr << "q15-clock-tool-self-test: FAIL exchange primitive mismatch\n";
    return 1;
  }
  std::cout << "q15-clock-tool-self-test: PASS device=NOT_OPENED clock=NOT_READ "
               "threads=NOT_PINNED authority=NONE\n";
  return 0;
}

[[nodiscard]] auto write_raw_output(const std::string& path, std::string_view pair_name,
                                    WorkerPair pair,
                                    const ClockPairQualificationResult& result)
    -> bool {
  const auto serialized =
      cpu_prefetch::qualification::serialize_clock_pair_raw(pair_name, pair, result);
  if (!serialized.has_value()) {
    return false;
  }
  std::ofstream file(path, std::ios::binary | std::ios::trunc);
  file.write(serialized->data(), static_cast<std::streamsize>(serialized->size()));
  return static_cast<bool>(file);
}

auto qualify_pair(
    std::string_view pair_name, std::optional<std::string> output_path,
    ClockPairQualificationCounts counts = kAcceptedClockPairQualificationCounts,
    cpu_prefetch::timing::CrossCoreQualificationPolicy policy =
        cpu_prefetch::timing::CrossCoreQualificationPolicy::strict) -> int {
  if ((pair_name != "near" && pair_name != "far") ||
      !cpu_prefetch::timing::cross_core_qualification_limits(policy).has_value()) {
    std::cerr << "q15-clock-tool: FAIL rule=Q15-CLOCK-PAIR-ARGV before_hardware=true\n";
    return 2;
  }
  const auto far_pair = require_selected_model();
  if (!far_pair) {
    return 1;
  }
  const auto pair = pair_name == "near"  ? kNearWorkerPair
                    : pair_name == "far" ? far_pair.value()
                                         : cpu_prefetch::runner::WorkerPair{0U, 0U};
  if (counts.prime_read_count !=
          kAcceptedClockPairQualificationCounts.prime_read_count ||
      counts.delta_count != kAcceptedClockPairQualificationCounts.delta_count) {
    std::cerr << "q15-clock-tool: NOTE diagnostic-only run, prime_read_count="
              << counts.prime_read_count
              << " (accepted=" << kAcceptedClockPairQualificationCounts.prime_read_count
              << ") delta_count=" << counts.delta_count
              << " (accepted=" << kAcceptedClockPairQualificationCounts.delta_count
              << ") -- cannot produce real qualification evidence\n";
  }
  const auto result = run_clock_pair_qualification(pair, counts, policy);
  if (!result.producer_pinned || !result.consumer_pinned || !result.complete) {
    std::cerr << "q15-clock-tool: FAIL pair=" << pair_name
              << " producer_pinned=" << result.producer_pinned
              << " consumer_pinned=" << result.consumer_pinned
              << " complete=" << result.complete << '\n';
    return 1;
  }
  if (!result.producer_per_core.has_value() || !result.consumer_per_core.has_value() ||
      !result.cross_core.has_value() || !result.strict_cross_core.has_value()) {
    std::cerr << "q15-clock-tool: FAIL evidence missing despite complete=true\n";
    return 1;
  }
  const auto& producer = result.producer_per_core.value();
  const auto& consumer = result.consumer_per_core.value();
  const auto& cross_core = result.cross_core.value();
  if (output_path && !write_raw_output(*output_path, pair_name, pair, result)) {
    std::cerr << "q15-clock-tool: FAIL cannot write raw output: " << *output_path
              << '\n';
    return 1;
  }
  std::cout << "q15-clock-pair-qualification: " << (result.passes ? "PASS" : "FAIL")
            << " pair=" << pair_name << " producer_cpu=" << pair.producer_cpu
            << " consumer_cpu=" << pair.consumer_cpu << " producer_per_core_passes="
            << cpu_prefetch::qualification::per_core_passes(producer, policy)
            << " consumer_per_core_passes="
            << cpu_prefetch::qualification::per_core_passes(consumer, policy)
            << " cross_core_passes=" << cross_core.passes
            << " independent_role=EXTERNALLY_ENFORCED"
            << (output_path ? " output=" + *output_path : std::string()) << '\n';
  // Strict diagnostics: PerCoreQualificationEvidence
  // reduces call_failure_count/invalid_timespec_count into a single read_status_passes
  // bool, but the per-core delta-sequence stats (evaluate_clock_sequence's own real
  // regression/tie/percentile numbers) are printed here in full so a real failure's
  // exact cause is visible without re-deriving it from the raw timestamp stream.
  const auto print_per_core =
      [](std::string_view role,
         const cpu_prefetch::timing::PerCoreQualificationEvidence& evidence) {
        std::cout << "q15-clock-pair-qualification: per_core role=" << role
                  << " prime_count_passes=" << evidence.prime_count_passes
                  << " read_status_passes=" << evidence.read_status_passes
                  << " affinity_passes=" << evidence.affinity_passes
                  << " sequence_delta_count=" << evidence.sequence.delta_count
                  << " sequence_regression_count=" << evidence.sequence.regression_count
                  << " sequence_equal_count=" << evidence.sequence.equal_count
                  << " sequence_p999_delta_picoseconds="
                  << evidence.sequence.p999_delta_picoseconds
                  << " sequence_p99999_delta_picoseconds="
                  << evidence.sequence.p99999_delta_picoseconds
                  << " sequence_maximum_delta_picoseconds="
                  << evidence.sequence.maximum_delta_picoseconds
                  << " sequence_accepted_policy_sample_count="
                  << evidence.sequence.accepted_policy_sample_count
                  << " sequence_limits_pass=" << evidence.sequence.limits_pass
                  << " sequence_passes=" << evidence.sequence.passes << '\n';
      };
  print_per_core("producer", producer);
  print_per_core("consumer", consumer);
  cpu_prefetch::qualification::write_clock_pair_cross_core_diagnostics(std::cout,
                                                                       result);
  if (policy != cpu_prefetch::timing::CrossCoreQualificationPolicy::strict) {
    std::cout
        << "q15-clock-pair-qualification: policy_id="
        << (policy == cpu_prefetch::timing::CrossCoreQualificationPolicy::demo_tail_only
                ? cpu_prefetch::timing::kDemoTailClockQualificationPolicyId
                : cpu_prefetch::timing::kDemoClockQualificationPolicyId)
        << " strict_cross_core_passed=" << result.strict_cross_core.value().passes
        << " strict_pair_passed=" << result.strict_pair_passed << '\n';
  }
  return result.passes ? 0 : 1;
}

auto run(int argc, char** argv) -> int {
  if (argc < 2 || argc > 7) {
    usage(std::cerr);
    return 2;
  }
  std::array<std::string_view, 6> arguments{};
  for (int index = 1; index < argc; ++index) {
    arguments[static_cast<std::size_t>(index - 1)] = argv[index];
  }
  const auto request = cpu_prefetch::qualification::parse_clock_pair_tool_arguments(
      std::span<const std::string_view>(arguments).first(
          static_cast<std::size_t>(argc - 1)));
  if (!request.has_value()) {
    std::cerr << "q15-clock-tool: FAIL rule=Q15-CLOCK-PAIR-ARGV before_hardware=true\n";
    usage(std::cerr);
    return 2;
  }
  if (request->action == cpu_prefetch::qualification::ClockPairToolAction::self_test) {
    return self_test();
  }
  if (request->action == cpu_prefetch::qualification::ClockPairToolAction::help) {
    usage(std::cout);
    return 0;
  }
  const auto output =
      request->output_path.has_value()
          ? std::optional<std::string>(std::string(*request->output_path))
          : std::nullopt;
  return qualify_pair(request->pair_name, output, request->counts, request->policy);
}

} // namespace

int main(int argc, char** argv) {
  try {
    return run(argc, argv);
  } catch (const std::exception& exception) {
    std::cerr << "q15-clock-tool: FAIL unexpected exception: " << exception.what()
              << '\n';
  } catch (...) {
    std::cerr << "q15-clock-tool: FAIL unexpected non-standard exception\n";
  }
  return 1;
}
