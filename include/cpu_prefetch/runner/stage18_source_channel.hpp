#ifndef CPU_PREFETCH_RUNNER_STAGE18_SOURCE_CHANNEL_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_SOURCE_CHANNEL_HPP
#include "cpu_prefetch/runner/stage18_checkpoint_channel.hpp"

namespace cpu_prefetch::runner::stage18 {
inline constexpr std::size_t kPilotSourcePacketBytes = 16384U;
struct PilotSourceTransferLimits final {
  std::uint64_t maximum_vector_bytes, deadline_monotonic_ns;
};
struct PilotSourceTransfer final {
  OwnedPilotCapture capture;
  protocol::json::Value::Object report;
};
// Separate fixed source-loan channel; D437 checkpoint replies remain FD-free.
// Receives exactly two sealed read-only BE sources, loads through D414/D415,
// closes all received descriptors, reports LOADED and waits for parent RELEASED.
// Native authenticates every reply with kernel SCM_CREDENTIALS, in addition
// to endpoint-creation SO_PEERCRED.
// Returned capture owns native vectors; it borrows no transferred descriptor.
// No mapping, source generation, hardware, capture or admission is performed.
class PilotSourceChannel final {
public:
  [[nodiscard]] static auto create(PilotCheckpointChannelContext)
      -> protocol::Result<std::shared_ptr<PilotSourceChannel>>;
  [[nodiscard]] static auto create_demo(PilotCheckpointChannelContext)
      -> protocol::Result<std::shared_ptr<PilotSourceChannel>>;
  [[nodiscard]] auto profile() const noexcept -> PilotFamilyProfile;
  ~PilotSourceChannel() noexcept;
  PilotSourceChannel(const PilotSourceChannel&) = delete;
  auto operator=(const PilotSourceChannel&) -> PilotSourceChannel& = delete;
  [[nodiscard]] auto acquire(std::shared_ptr<const PilotCaptureDefinition>,
                             PilotCheckpointIdentity, PilotSourceTransferLimits,
                             std::span<const int> reserved_descriptors)
      -> protocol::Result<PilotSourceTransfer>;
  [[nodiscard]] auto stopped() const noexcept -> bool;
  [[nodiscard]] auto failed() const noexcept -> bool;
  [[nodiscard]] auto next_ordinal() const noexcept -> std::uint64_t;
  [[nodiscard]] auto reserved_descriptor() const noexcept -> int;

private:
  [[nodiscard]] static auto create_profile(PilotCheckpointChannelContext,
                                           PilotFamilyProfile)
      -> protocol::Result<std::shared_ptr<PilotSourceChannel>>;
  struct State;
  explicit PilotSourceChannel(std::unique_ptr<State>);
  std::unique_ptr<State> state_;
};
} // namespace cpu_prefetch::runner::stage18
#endif
