#include "cpu_prefetch/runner/stage18_pilot_worker.hpp"
#include "cpu_prefetch/runner/stage17_s180_publication.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include "stage17_formal_input_detail.hpp"
#include "stage18_pilot_publication_detail.hpp"
#include <cstring>
#include <ctime>
#include <limits>

namespace cpu_prefetch::runner::stage18 {
namespace {
using namespace stage17::formal_input_detail;
namespace c = calibration;
void need(bool ok, const char* why) {
  if (!ok)
    throw std::invalid_argument(why);
}
auto now() -> std::uint64_t {
  timespec t{};
  need(::clock_gettime(CLOCK_MONOTONIC, &t) == 0 && t.tv_sec >= 0 && t.tv_nsec >= 0 &&
           t.tv_nsec < 1000000000L,
       "Stage18 worker clock failed");
  const auto seconds = static_cast<std::uint64_t>(t.tv_sec);
  const auto nanoseconds = static_cast<std::uint64_t>(t.tv_nsec);
  need(seconds <=
           (std::numeric_limits<std::uint64_t>::max() - nanoseconds) / 1000000000U,
       "Stage18 worker clock overflow");
  return seconds * 1000000000U + nanoseconds;
}
auto scalar(std::uint64_t n) -> Value {
  return Value(protocol::json::Number{protocol::json::Number::Kind::unsigned_integer,
                                      std::to_string(n), n});
}
auto string(std::string_view s) -> Value { return Value(std::string(s)); }
auto reference(const stage17::ArtifactBinding& b) -> Value {
  return Value(Object{{"role", string(b.role)},
                      {"schema_identity", string(b.schema_identity)},
                      {"media_type", string(b.media_type)},
                      {"file_name", string(b.file_name)},
                      {"size_bytes", scalar(b.size_bytes)},
                      {"sha256", string(b.sha256)}});
}
auto same(const stage17::ArtifactBinding& a, const stage17::ArtifactBinding& b)
    -> bool {
  return a.role == b.role && a.schema_identity == b.schema_identity &&
         a.media_type == b.media_type && a.file_name == b.file_name &&
         a.size_bytes == b.size_bytes && a.sha256 == b.sha256;
}
struct Publication final {
  stage17::ArtifactSink& sink;
  const BoundPilotCapture& bound;
  const PilotPublicationBinding& binding;
  PilotPublicationLimits limits;
  detail::PublicationJournal journal;
  std::size_t invocations{0U};
  bool succeeded{false};
  static auto publish(void* pointer, const c::NativePilotPublicationView& view) noexcept
      -> bool {
    auto& self = *static_cast<Publication*>(pointer);
    ++self.invocations;
    if (self.invocations != 1U) {
      self.succeeded = false;
      return false;
    }
    try {
      self.succeeded =
          detail::publish_pilot_capture_tracked(self.sink, self.bound, self.binding,
                                                view, self.limits, self.journal)
              .has_value();
      return self.succeeded;
    } catch (...) {
      self.succeeded = false;
      return false;
    }
  }
};
void checkpoint(stage17::ArtifactSink& sink, const PilotPublicationBinding& binding,
                PilotWorkerLimits limits, PilotWorkerResult& result) {
  need(now() < limits.finalization_deadline_monotonic_ns,
       "Stage18 checkpoint deadline expired; originals retained");
  Value::Array artifacts;
  for (const auto& b : result.verified_capture_artifacts)
    artifacts.push_back(reference(b));
  const auto ordinal = number(binding.prospective_capture, "execution_ordinal");
  Object doc{{"schema_version", string(kPilotCheckpointSchema)},
             {"method_id", string(kPilotControlMethod)},
             {"declaration_sha256", string(binding.declaration_sha256)},
             {"execution_ordinal", scalar(ordinal)},
             {"prospective_capture", Value(binding.prospective_capture)},
             {"native_result_after_private_cleanup",
              result.native_final
                  ? stage17::s180_capture_result_json(*result.native_final)
                  : Value()},
             {"native_returned", Value(result.native_final.has_value())},
             {"native_exception", Value(result.native_exception)},
             {"native_complete", Value(result.native_complete)},
             {"callback_invocations", scalar(result.callback_invocations)},
             {"callback_succeeded", Value(result.callback_succeeded)},
             {"publication_write_attempts", scalar(result.publication_write_attempts)},
             {"unconfirmed_capture_write_may_exist",
              Value(result.unconfirmed_capture_write_may_exist)},
             {"verified_capture_artifacts", Value(std::move(artifacts))},
             {"observation_scope",
              string("AFTER_NATIVE_RETURN_OR_EXCEPTION_NO_FAMILY_CLEANUP_CLAIM")},
             {"primary_effective_gate", Value()},
             {"inferential_validity_established", Value(false)},
             {"archive_custody_verified", Value(false)},
             {"execution_authority", Value(false)},
             {"phase18_authority", Value(false)}};
  const auto encoded = protocol::json::canonicalize(Value(std::move(doc)));
  need(encoded.has_value() && encoded.value().size() <= limits.checkpoint_bytes,
       "Stage18 checkpoint metadata bound exceeded; originals retained");
  need(now() < limits.finalization_deadline_monotonic_ns,
       "Stage18 checkpoint deadline expired before write");
  const auto bytes =
      std::as_bytes(std::span(encoded.value().data(), encoded.value().size()));
  stage17::ArtifactPayload payload{"STAGE18_CAPTURE_CHECKPOINT",
                                   std::string(kPilotCheckpointSchema),
                                   "application/json",
                                   "s18-e" + std::to_string(ordinal) +
                                       "-checkpoint.json",
                                   {bytes.begin(), bytes.end()}};
  const stage17::ArtifactBinding expected{
      payload.role,         payload.schema_identity,
      payload.media_type,   payload.file_name,
      payload.bytes.size(), workload::sha256(payload.bytes).hex()};
  result.checkpoint_write_attempted = true;
  result.unconfirmed_checkpoint_write_may_exist = true;
  auto published = sink.publish(std::move(payload));
  need(published.has_value() && same(published.value(), expected),
       "Stage18 checkpoint receipt failed or differs; originals retained");
  result.checkpoint.emplace(std::move(published.value()));
  result.unconfirmed_checkpoint_write_may_exist = false;
  result.checkpoint_deadline_met = now() < limits.finalization_deadline_monotonic_ns;
}
} // namespace
auto run_native_pilot_worker(stage17::ArtifactSink& sink,
                             const BoundPilotCapture& bound,
                             const PilotPublicationBinding& binding,
                             PilotWorkerLimits limits)
    -> protocol::Result<PilotWorkerResult> {
  try {
    detail::preflight_pilot_worker(bound, binding, limits.publication);
    const auto clock = now();
    need(limits.checkpoint_bytes > 0U &&
             limits.checkpoint_bytes <= limits.total_output_bytes &&
             limits.publication.total_output_bytes <=
                 limits.total_output_bytes - limits.checkpoint_bytes &&
             limits.finalization_deadline_monotonic_ns >=
                 limits.publication.deadline_monotonic_ns &&
             limits.finalization_deadline_monotonic_ns > clock &&
             limits.finalization_deadline_monotonic_ns - clock <= 604800000000000U,
         "Stage18 worker checkpoint reserve/deadline required");
    // Keep definitions/vectors alive even if a callback resets the caller handle.
    const auto owned = bound;    // NOLINT(performance-unnecessary-copy-initialization)
    const auto frozen = binding; // NOLINT(performance-unnecessary-copy-initialization)
    const auto plan = owned.plan();
    std::uint64_t minimum = 0U;
    for (const auto& phase : plan.capture.scheduled.service.session.phases) {
      for (const auto ticks : {phase.duration_ticks, phase.drain_duration_ticks}) {
        const auto ns = ticks / 1000U + (ticks % 1000U != 0U ? 1U : 0U);
        need(ns <= std::numeric_limits<std::uint64_t>::max() - minimum,
             "Stage18 worker duration overflow");
        minimum += ns;
      }
    }
    const auto entry = now();
    need(entry < limits.publication.deadline_monotonic_ns &&
             minimum <= limits.publication.deadline_monotonic_ns - entry,
         "Stage18 worker deadline excludes fixed phases/drain");
    Publication publication{sink, owned, frozen, limits.publication, {}};
    publication.journal.verified.reserve(6U);
    PilotWorkerResult result;
    try {
      result.native_final =
          c::run_native_pilot_capture(plan, {&publication, &Publication::publish});
    } catch (...) {
      result.native_exception = true;
    }
    result.verified_capture_artifacts = std::move(publication.journal.verified);
    result.publication_write_attempts = publication.journal.write_attempts;
    result.unconfirmed_capture_write_may_exist =
        publication.journal.unconfirmed_write_may_exist;
    result.callback_invocations = publication.invocations;
    result.callback_succeeded = publication.succeeded;
    result.native_complete =
        result.native_final &&
        result.native_final->stop == c::NativeCaptureStop::complete &&
        result.native_final->publication_attempted &&
        result.native_final->publication_succeeded &&
        result.callback_invocations == 1U && result.callback_succeeded &&
        result.verified_capture_artifacts.size() == 6U &&
        !result.unconfirmed_capture_write_may_exist;
    try {
      checkpoint(sink, frozen, limits, result);
    } catch (const std::exception& error) {
      result.checkpoint_error.assign(error.what(), ::strnlen(error.what(), 2048U));
    } catch (...) {
      result.checkpoint_error = "non-standard checkpoint exception; originals retained";
    }
    return protocol::Result<PilotWorkerResult>::success(result);
  } catch (const std::exception& error) {
    return protocol::Result<PilotWorkerResult>::failure(
        {protocol::ErrorCategory::cross_field, "$/stage18/worker", "S18-WORKER",
         error.what()});
  }
}
} // namespace cpu_prefetch::runner::stage18
