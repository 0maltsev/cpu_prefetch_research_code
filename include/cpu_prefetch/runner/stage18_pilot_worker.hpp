#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_WORKER_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_WORKER_HPP
#include "cpu_prefetch/runner/stage18_pilot_publication.hpp"

namespace cpu_prefetch::runner::stage18 {
inline constexpr std::string_view kPilotCheckpointSchema =
    "cpu-prefetch-stage18-pilot-capture-checkpoint/1";
struct PilotWorkerLimits final {
  PilotPublicationLimits publication;
  std::uint64_t total_output_bytes, checkpoint_bytes,
      finalization_deadline_monotonic_ns;
};
struct PilotWorkerResult final {
  std::optional<calibration::NativePilotCaptureResult> native_final;
  std::vector<stage17::ArtifactBinding> verified_capture_artifacts;
  std::optional<stage17::ArtifactBinding> checkpoint;
  std::string checkpoint_error;
  std::size_t callback_invocations{0U}, publication_write_attempts{0U};
  bool native_exception{false}, callback_succeeded{false}, native_complete{false},
      unconfirmed_capture_write_may_exist{false}, checkpoint_write_attempted{false},
      unconfirmed_checkpoint_write_may_exist{false}, checkpoint_deadline_met{false};
};
// Actual native single-capture call, deliberately absent from the dispatcher.
// Caller must supply separately authenticated readiness/release/source/window
// admission and a stable shared arena plus durable sink. Bound metadata/sources
// and publication binding are owned across the native call; the shared arena and
// sink remain borrowed. No hardware transition or scientific/effective-count gate
// is selected here. Synchronous deadlines do not interrupt blocking native/I/O.
// Preflight failure executes nothing. Once native is entered, return partial facts
// and attempt a checkpoint of the actual final cleanup result, including failure.
// Handoff requires both a checkpoint receipt and checkpoint_deadline_met; neither
// native_complete nor receipt existence alone establishes an on-time/custody exit.
[[nodiscard]] auto
run_native_pilot_worker(stage17::ArtifactSink&, const BoundPilotCapture&,
                        const PilotPublicationBinding&, PilotWorkerLimits)
    -> protocol::Result<PilotWorkerResult>;
} // namespace cpu_prefetch::runner::stage18
#endif
