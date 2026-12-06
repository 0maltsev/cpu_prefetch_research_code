#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_HARDWARE_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_HARDWARE_HPP
#include "cpu_prefetch/platform/q15_msr.hpp"
#include "cpu_prefetch/runner/stage18_pilot_layout.hpp"

namespace cpu_prefetch::runner::stage18 {
struct PilotRestoreObservation final {
  std::uint32_t cpu;
  std::uint64_t requested_prestate;
  std::optional<std::uint64_t> observed_value;
};
struct PilotBaselineObservation final {
  std::vector<PilotRestoreObservation> cpus;
  bool identity_verified{false}, verified{false};
};
struct PilotPlotHardwareRecord final {
  std::size_t ordinal{0U};
  protocol::RequestedHardwareState requested_state{
      protocol::RequestedHardwareState::h0};
  std::vector<platform::HardwarePrefetchMsrValue> apply_readbacks, restore_readbacks;
  std::vector<PilotRestoreObservation> independent_restore_observations;
  bool identity_verified{false}, entry_succeeded{false}, restoration_attempted{false},
      restoration_verified{false};
};
// Single-threaded fixed Linux MSR adapter, absent from the runner dispatcher.
// This library can touch hardware: a caller must separately authenticate exact
// release/readiness/access/window authority before enter(). Creation is cold.
// No capture, recovery sleep/order choice, scientific gate or execution authority
// is supplied here. Records are observations, not durable custody or exit proof.
class PilotHardwareControl final {
public:
  [[nodiscard]] static auto create(const ExactPilotFamily&)
      -> protocol::Result<std::shared_ptr<PilotHardwareControl>>;
  ~PilotHardwareControl() noexcept;
  PilotHardwareControl(const PilotHardwareControl&) = delete;
  auto operator=(const PilotHardwareControl&) -> PilotHardwareControl& = delete;
  [[nodiscard]] auto enter(std::size_t whole_plot_ordinal) noexcept -> bool;
  // Read-only independent complete H0 check before application. Unknown or
  // mismatched observations latch failure. Never write to repair the baseline.
  [[nodiscard]] auto observe_h0() noexcept -> PilotBaselineObservation;
  // Attempts every independent CPU read even when the underlying restore fails.
  // Cached after the first attempt: no automatic retry, including destruction.
  [[nodiscard]] auto restore() noexcept -> bool;
  [[nodiscard]] auto records() const noexcept
      -> std::span<const PilotPlotHardwareRecord>;
  [[nodiscard]] auto failed() const noexcept -> bool;
  [[nodiscard]] auto complete() const noexcept -> bool;
  [[nodiscard]] auto declaration_sha256() const noexcept -> std::string_view;
  [[nodiscard]] auto exact_request_sha256() const noexcept -> std::string_view;

private:
  struct State;
  explicit PilotHardwareControl(std::unique_ptr<State>);
  std::unique_ptr<State> state_;
};
} // namespace cpu_prefetch::runner::stage18
#endif
