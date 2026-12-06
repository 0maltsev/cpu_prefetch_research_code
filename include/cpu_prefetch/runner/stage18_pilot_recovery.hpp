#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_RECOVERY_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_RECOVERY_HPP
#include "cpu_prefetch/runner/stage18_pilot_hardware.hpp"
#include "cpu_prefetch/runner/stage18_pilot_session.hpp"
#include "cpu_prefetch/timing/clock.hpp"

namespace cpu_prefetch::runner::stage18 {
inline constexpr std::string_view kPilotRecoveryProfile = "BASELINE_H0_THEN_APPLY";
struct PilotRecoveryWait final {
  std::uint64_t requested_ns;
  int syscall_status;
  timing::AbsoluteClockReadResult raw_after;
  timing::AbsoluteClockReadResult monotonic_after;
};
struct PilotPlotRecoveryRecord final {
  std::size_t ordinal{0U};
  std::string_view profile{kPilotRecoveryProfile};
  PilotBaselineObservation before_idle, after_idle;
  std::optional<timing::AbsoluteClockReadResult> monotonic_before,
      monotonic_before_idle, monotonic_before_application, monotonic_after_application,
      recovery_begin, application_begin, application_end, restore_call_begin,
      restore_begin, restore_end;
  std::vector<PilotRecoveryWait> waits;
  bool recovery_verified{false}, application_verified{false},
      restoration_attempted{false}, hardware_restored{false},
      restoration_timing_verified{false}, restoration_interval_conservative{false};
  // Failed enter() may restore internally before returning. In that case
  // restore_begin aliases application_begin as a conservative lower bound;
  // restore_call_begin retains the later actual explicit-call observation.
};
// Fixed Linux cold boundary for approved D433 A only. Owns the hardware adapter;
// no caller callback or experiment work executes during recovery. The supplied
// original window must separately be authenticated by launch admission. This
// library has no execution authority or dispatcher entry. Single threaded.
class PilotRecoveryControl final {
public:
  [[nodiscard]] static auto create(const ExactPilotFamily&, PilotSessionWindow)
      -> protocol::Result<std::shared_ptr<PilotRecoveryControl>>;
  ~PilotRecoveryControl() noexcept;
  PilotRecoveryControl(const PilotRecoveryControl&) = delete;
  auto operator=(const PilotRecoveryControl&) -> PilotRecoveryControl& = delete;
  [[nodiscard]] auto begin_plot(std::size_t ordinal) noexcept -> bool;
  // Cleanup is required even if clocks or the original window have failed.
  // Cached after the first attempt; destruction never retries failed cleanup.
  [[nodiscard]] auto restore_plot() noexcept -> bool;
  [[nodiscard]] auto records() const noexcept
      -> std::span<const PilotPlotRecoveryRecord>;
  [[nodiscard]] auto hardware_records() const noexcept
      -> std::span<const PilotPlotHardwareRecord>;
  [[nodiscard]] auto failed() const noexcept -> bool;
  [[nodiscard]] auto complete() const noexcept -> bool;

private:
  struct State;
  explicit PilotRecoveryControl(std::unique_ptr<State>);
  std::unique_ptr<State> state_;
};
} // namespace cpu_prefetch::runner::stage18
#endif
