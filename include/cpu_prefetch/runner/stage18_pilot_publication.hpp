#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_PUBLICATION_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_PUBLICATION_HPP
#include "cpu_prefetch/runner/stage17_fixed_action.hpp"
#include "cpu_prefetch/runner/stage18_pilot_capture.hpp"

namespace cpu_prefetch::runner::stage18 {
inline constexpr std::string_view kPilotControlSchema =
    "cpu-prefetch-stage18-pilot-capture-control/1";
inline constexpr std::string_view kPilotControlMethod =
    "D402-QHCB8-RETAINED-CONTROLS-v1";
struct PilotPublicationBinding final {
  std::string declaration_sha256;
  protocol::json::Value::Object prospective_capture;
};
struct PilotPublicationLimits final {
  std::uint64_t total_output_bytes;
  std::uint64_t encoded_control_bytes;
  std::uint64_t input_items;
  std::uint64_t input_text_bytes;
  std::uint64_t deadline_monotonic_ns;
};
// Cold synchronous publication only. The caller authenticates the full D411
// row/declaration and keeps bound data, typed observations and sink alive/stable.
// Four raw artifacts, node order and original Stage18 control; no extra schedule
// copies, hardware operations, dispatch, validity, archive release or authority.
// Quotas bound dynamic input work/output, not whole-process RSS or syscall time.
// Failure preserves already published originals; no retry or truncation occurs.
[[nodiscard]] auto publish_pilot_capture(stage17::ArtifactSink&,
                                         const BoundPilotCapture&,
                                         const PilotPublicationBinding&,
                                         const calibration::NativePilotPublicationView&,
                                         PilotPublicationLimits)
    -> protocol::Result<std::vector<stage17::ArtifactBinding>>;
} // namespace cpu_prefetch::runner::stage18
#endif
