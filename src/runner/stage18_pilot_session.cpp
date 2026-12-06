#include "cpu_prefetch/runner/stage18_pilot_session.hpp"
#include "stage17_formal_input_detail.hpp"
#include <limits>

namespace cpu_prefetch::runner::stage18 {
namespace {
using namespace stage17::formal_input_detail;
void need(bool ok, const char* why) {
  if (!ok)
    throw std::invalid_argument(why);
}
void add(std::uint64_t& sum, std::uint64_t n) {
  need(n <= std::numeric_limits<std::uint64_t>::max() - sum,
       "Stage18 session duration overflow");
  sum += n;
}
auto gate_valid(PilotEffectiveGate g) -> bool {
  return g == PilotEffectiveGate::pass || g == PilotEffectiveGate::fail ||
         g == PilotEffectiveGate::unresolved;
}
} // namespace
auto describe_pilot_session(const ExactPilotFamily& family,
                            const PilotSessionWindow& window)
    -> protocol::Result<PilotSessionShape> {
  try {
    const auto& report = family.report();
    const auto profile = family.shape();
    need(window.session_id.size() > 0U && window.session_id.size() <= 256U &&
             window.declaration_sha256 == text(report, "declaration_sha256") &&
             window.exact_request_sha256 == text(report, "native_request_sha256"),
         "Stage18 session/declaration/exact-request binding differs");
    need(window.start_monotonic_ns < window.end_monotonic_ns &&
             window.end_monotonic_ns - window.start_monotonic_ns ==
                 profile.operational_cap_ns &&
             window.prospective_runtime_ns > 0U &&
             window.prospective_runtime_ns <= profile.operational_cap_ns,
         "Stage18 original profile window/finite runtime required");
    PilotSessionShape shape;
    std::array<std::size_t, 48U> uses{};
    shape.windows_and_recovery_ns = profile.plots * kPilotPlotRecoveryNs;
    for (std::size_t i = 0U; i < profile.captures; ++i) {
      const auto definition = family.definition(i);
      if (!definition)
        return protocol::Result<PilotSessionShape>::failure(definition.errors());
      const auto& d = *definition.value();
      const auto p = d.metadata_plan();
      const auto context = d.block_ordinal() * 6U + d.context_ordinal() / 3U;
      need(d.block_ordinal() == i / 180U && context < uses.size(),
           "Stage18 native session block/context differs");
      ++uses[context];
      shape.shared_contexts[i] = context;
      const auto plot = i / 90U;
      if (i % 90U == 0U)
        shape.states[plot] = p.controls.hardware_state;
      need(shape.states[plot] == p.controls.hardware_state,
           "Stage18 hardware whole-plot state changes inside a plot");
      for (const auto& phase : p.capture.scheduled.service.session.phases) {
        need(phase.duration_ticks % 1000U == 0U,
             "Stage18 native phase does not have exact nanosecond duration");
        add(shape.windows_and_recovery_ns, phase.duration_ticks / 1000U);
      }
    }
    for (std::size_t i = 0U; i < profile.contexts; ++i)
      need(uses[i] == 30U, "Stage18 requires thirty paired uses per shared context");
    need(window.prospective_runtime_ns >= shape.windows_and_recovery_ns,
         "Stage18 runtime budget excludes required windows/recovery");
    return protocol::Result<PilotSessionShape>::success(shape);
  } catch (const std::exception& e) {
    return protocol::Result<PilotSessionShape>::failure(
        {protocol::ErrorCategory::cross_field, "$/stage18/session", "S18-SESSION",
         e.what()});
  }
}

auto run_pilot_session(const ExactPilotFamily& family, const PilotSessionWindow& window,
                       PilotSessionOperations& ops)
    -> protocol::Result<PilotSessionResult> {
  const auto shape = describe_pilot_session(family, window);
  if (!shape)
    return protocol::Result<PilotSessionResult>::failure(shape.errors());
  // Freeze the validated window before callbacks can mutate caller metadata.
  const auto start = window.start_monotonic_ns, end = window.end_monotonic_ns,
             budget = window.prospective_runtime_ns;
  auto last = ops.now_monotonic_ns();
  PilotSessionResult result;
  if (!last || *last < start || *last >= end || budget > end - *last) {
    result.stop = PilotSessionStop::window_failed;
    result.clock_or_deadline_failed = true;
    return protocol::Result<PilotSessionResult>::success(result);
  }
  const auto current = [&] {
    const auto observed = ops.now_monotonic_ns();
    const bool ok =
        observed && *observed >= *last && *observed >= start && *observed < end;
    if (observed)
      last = observed;
    result.clock_or_deadline_failed = result.clock_or_deadline_failed || !ok;
    return ok;
  };
  const auto stop = [&](PilotSessionStop why) {
    if (result.stop == PilotSessionStop::not_started)
      result.stop = why;
  };
  bool preparation_attempted = false, plot_touched = false;
  const auto restore = [&] {
    ++result.restoration_attempts;
    const bool ok = ops.restore_plot();
    plot_touched = false; // A failed restore stops; no automatic retry.
    result.restoration_verified =
        (result.restoration_attempts == 1U || result.restoration_verified) && ok;
    if (!ok)
      stop(PilotSessionStop::restoration_failed);
    return ok;
  };
  try {
    preparation_attempted = true;
    if (!ops.prepare(shape.value()))
      stop(PilotSessionStop::preparation_failed);
    for (std::size_t i = 0U;
         i < family.shape().captures && result.stop == PilotSessionStop::not_started;
         ++i) {
      if (!current()) {
        stop(PilotSessionStop::window_failed);
        break;
      }
      if (i % 90U == 0U) {
        if (plot_touched && !restore())
          break;
        if (!current()) {
          stop(PilotSessionStop::window_failed);
          break;
        }
        plot_touched = true; // Partial/throwing entry still requires restoration.
        ++result.plots_attempted;
        if (!ops.begin_plot(i / 90U, shape.value().states[i / 90U],
                            kPilotPlotRecoveryNs)) {
          stop(PilotSessionStop::plot_failed);
          break;
        }
        if (!current()) {
          stop(PilotSessionStop::window_failed);
          break;
        }
      }
      if (!ops.mark_attempt(i)) {
        stop(PilotSessionStop::marker_failed);
        break;
      }
      if (!current()) {
        stop(PilotSessionStop::window_failed);
        break;
      }
      const auto d = family.definition(i);
      need(d.has_value(), "Stage18 immutable capture definition disappeared");
      ++result.attempted;
      std::optional<PilotCaptureOutcome> outcome;
      try {
        outcome = ops.capture(i, *d.value());
      } catch (...) {
        stop(PilotSessionStop::exception);
      }
      // Always retain once, including thrown/failed captures and expired windows.
      PilotArchiveOutcome archived;
      try {
        archived = ops.archive(i, outcome);
      } catch (...) {
        archived = {}; // No qualified feedback can escape a throwing handoff.
      }
      const bool retained = archived.retained;
      result.archive_failed = result.archive_failed || !retained;
      if (retained)
        ++result.retained;
      if (!outcome)
        break;
      const auto& o = *outcome;
      if (!o.native_complete)
        stop(PilotSessionStop::capture_failed);
      else if (o.measurement_offered != d.value()->sources()[1U].offered_count ||
               o.measurement_full > o.measurement_offered ||
               o.measurement_accepted != o.measurement_offered - o.measurement_full)
        stop(PilotSessionStop::counts_invalid);
      else {
        const auto& gate = archived.primary_gate;
        const auto& checked = archived.analyzed_capture;
        bool known_low = false;
        if (retained && gate.has_value() && gate_valid(*gate) && checked.has_value() &&
            checked->native_complete &&
            checked->measurement_offered == o.measurement_offered &&
            checked->measurement_accepted == o.measurement_accepted &&
            checked->measurement_full == o.measurement_full) {
          ++result.analyzed;
          if (*gate == PilotEffectiveGate::unresolved)
            ++result.unresolved;
          known_low = *gate == PilotEffectiveGate::fail;
        } else {
          result.validation_failed = true;
        }
        if (o.measurement_full != 0U ||
            (known_low && family.shape().primary_effective_count_is_stopping))
          stop(PilotSessionStop::measurement_gate_failed);
        else if (retained && result.validation_failed)
          stop(PilotSessionStop::validation_failed);
      }
      if (!retained)
        stop(PilotSessionStop::archive_failed);
      if (!current())
        stop(PilotSessionStop::window_failed);
      if (result.stop == PilotSessionStop::not_started)
        ++result.completed;
    }
  } catch (...) {
    stop(PilotSessionStop::exception);
  }
  if (plot_touched)
    static_cast<void>(restore());
  if (preparation_attempted) {
    result.cleanup_attempted = true;
    result.cleanup_verified = ops.release_contexts();
    if (!result.cleanup_verified)
      stop(PilotSessionStop::cleanup_failed);
  }
  if (!current())
    stop(PilotSessionStop::window_failed);
  if (result.stop == PilotSessionStop::not_started)
    result.stop = PilotSessionStop::complete;
  try {
    result.final_publication_succeeded = ops.finish(result);
  } catch (...) {
    result.final_publication_succeeded = false;
  }
  if (!result.final_publication_succeeded && result.stop == PilotSessionStop::complete)
    result.stop = PilotSessionStop::final_publication_failed;
  if (!current() && result.stop == PilotSessionStop::complete)
    result.stop = PilotSessionStop::window_failed;
  return protocol::Result<PilotSessionResult>::success(result);
}
} // namespace cpu_prefetch::runner::stage18
