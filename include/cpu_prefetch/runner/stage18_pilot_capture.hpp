#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_CAPTURE_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_CAPTURE_HPP

#include "cpu_prefetch/calibration/native_pilot_capture.hpp"
#include "cpu_prefetch/runner/stage18_pilot_sources.hpp"

namespace cpu_prefetch::runner::stage18 {
struct PilotCaptureSource final {
  std::string artifact_id, canonical_sha256;
  std::uint64_t offered_count, origin_ticks, horizon_ticks;
};

class PilotCaptureDefinition final {
public:
  static auto create(calibration::NativePilotCapturePlan,
                     calibration::MappedPilotDataPlan,
                     std::array<PilotCaptureSource, 2U>, std::size_t block_ordinal,
                     std::size_t context_ordinal,
                     PilotFamilyProfile profile = PilotFamilyProfile::full_qhcb8)
      -> protocol::Result<std::shared_ptr<const PilotCaptureDefinition>>;
  // Returned metadata borrows this definition; keep the definition alive.
  [[nodiscard]] auto metadata_plan() const -> calibration::NativePilotCapturePlan;
  [[nodiscard]] auto data_plan() const -> const calibration::MappedPilotDataPlan&;
  [[nodiscard]] auto expected_layout() const
      -> const calibration::NativePilotCaptureLayout&;
  [[nodiscard]] auto sources() const -> const std::array<PilotCaptureSource, 2U>&;
  [[nodiscard]] auto profile() const -> PilotFamilyProfile;
  [[nodiscard]] auto block_ordinal() const -> std::size_t;
  [[nodiscard]] auto context_ordinal() const -> std::size_t;

private:
  struct State;
  explicit PilotCaptureDefinition(std::shared_ptr<const State> state)
      : state_(std::move(state)) {}
  std::shared_ptr<const State> state_;
};

class OwnedPilotCapture;
class BoundPilotCapture final {
public:
  // The shared arena is borrowed and must outlive this handle and returned plans.
  // Returned plans also borrow this handle's definition and owned source vectors.
  [[nodiscard]] auto plan() const -> calibration::NativePilotCapturePlan;
  [[nodiscard]] auto definition() const -> const PilotCaptureDefinition&;

private:
  friend class OwnedPilotCapture;
  std::shared_ptr<const PilotCaptureDefinition> definition_;
  std::shared_ptr<const LoadedPilotSourcePair> sources_;
  calibration::PreparedPilotDataView shared_{};
};

class OwnedPilotCapture final {
public:
  [[nodiscard]] auto bind(calibration::PreparedPilotDataView) const
      -> protocol::Result<BoundPilotCapture>;

private:
  friend class PilotSourceChannel;
  friend auto prepare_pilot_capture(std::shared_ptr<const PilotCaptureDefinition>,
                                    const PilotSourcePairPlan&, std::span<const int>)
      -> protocol::Result<OwnedPilotCapture>;
  std::shared_ptr<const PilotCaptureDefinition> definition_;
  std::shared_ptr<const LoadedPilotSourcePair> sources_;
};

// Loads original sealed bytes internally. Parent authentication of generation
// provenance remains separate; this component grants no execution authority.
[[nodiscard]] auto prepare_pilot_capture(std::shared_ptr<const PilotCaptureDefinition>,
                                         const PilotSourcePairPlan&,
                                         std::span<const int> reserved_descriptors)
    -> protocol::Result<OwnedPilotCapture>;
} // namespace cpu_prefetch::runner::stage18
#endif
