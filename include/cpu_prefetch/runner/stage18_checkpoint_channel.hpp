#ifndef CPU_PREFETCH_RUNNER_STAGE18_CHECKPOINT_CHANNEL_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_CHECKPOINT_CHANNEL_HPP
#include "cpu_prefetch/runner/stage17_fixed_action.hpp"
#include "cpu_prefetch/runner/stage18_pilot_session.hpp"

namespace cpu_prefetch::runner::stage18 {
inline constexpr std::size_t kPilotCheckpointPacketBytes = 8192U;
struct PilotCheckpointScope final {
  std::string session_id, declaration_sha256, exact_request_sha256,
      program_scope_sha256, source_bank_report_sha256;
  std::uint64_t window_start_monotonic_ns, window_end_monotonic_ns;
};
struct PilotCheckpointChannelContext final {
  int descriptor, controller_pid;
  PilotCheckpointScope scope;
};
struct PilotEncodedCheckpointContext final {
  PilotCheckpointChannelContext channel;
  std::string store_scope_sha256, execution_admission_sha256;
};
struct PilotCheckpointIdentity final {
  std::uint64_t execution_ordinal;
  std::string run_id, warmup_run_id, prospective_capture_sha256;
};
struct PilotCheckpointAcknowledgement final {
  PilotArchiveOutcome feedback;
  stage17::ArtifactBinding receipt;
};
// Cold fixed Stage18 protocol. Owns a duplicate of the authenticated local
// endpoint. D438 also authenticates every reply through SCM_CREDENTIALS;
// endpoint-creation SO_PEERCRED alone is insufficient.
// The qualified caller separately owns/admits the worker, original
// window, source bank, storage policy and exact release. No dispatch, source FD
// transfer, hardware, deletion, final custody or execution authority is supplied.
// Single threaded; a failed exchange cannot be retried on this object. FULL and
// primary FAIL stop the full profile. The fixed encoded demo retains primary
// FAIL/UNRESOLVED as informational; measurement FULL still stops.
class PilotCheckpointChannel final {
public:
  [[nodiscard]] static auto create(PilotCheckpointChannelContext)
      -> protocol::Result<std::shared_ptr<PilotCheckpointChannel>>;
  // Separate fixed v2 receiver. No negotiation or fallback to local-retention ACK.
  // The caller must independently qualify the actual Store/admission bindings.
  [[nodiscard]] static auto create_encoded(PilotEncodedCheckpointContext)
      -> protocol::Result<std::shared_ptr<PilotCheckpointChannel>>;
  [[nodiscard]] auto profile() const noexcept -> PilotFamilyProfile;
  [[nodiscard]] static auto create_encoded_demo(PilotEncodedCheckpointContext)
      -> protocol::Result<std::shared_ptr<PilotCheckpointChannel>>;
  ~PilotCheckpointChannel() noexcept;
  PilotCheckpointChannel(const PilotCheckpointChannel&) = delete;
  auto operator=(const PilotCheckpointChannel&) -> PilotCheckpointChannel& = delete;
  [[nodiscard]] auto exchange(PilotCheckpointIdentity, stage17::ArtifactBinding,
                              PilotCaptureOutcome, std::uint64_t deadline_monotonic_ns)
      -> protocol::Result<PilotCheckpointAcknowledgement>;
  [[nodiscard]] auto stopped() const noexcept -> bool;
  [[nodiscard]] auto failed() const noexcept -> bool;
  [[nodiscard]] auto next_ordinal() const noexcept -> std::uint64_t;
  [[nodiscard]] auto reserved_descriptor() const noexcept -> int;

private:
  [[nodiscard]] static auto create_profile(PilotCheckpointChannelContext,
                                           PilotFamilyProfile)
      -> protocol::Result<std::shared_ptr<PilotCheckpointChannel>>;
  [[nodiscard]] static auto create_encoded_profile(PilotEncodedCheckpointContext,
                                                   PilotFamilyProfile)
      -> protocol::Result<std::shared_ptr<PilotCheckpointChannel>>;
  struct State;
  explicit PilotCheckpointChannel(std::unique_ptr<State>);
  std::unique_ptr<State> state_;
};
} // namespace cpu_prefetch::runner::stage18
#endif
