#include "cpu_prefetch/runner/stage18_pilot_recovery.hpp"

namespace cpu_prefetch::runner::stage18 {
namespace {
auto monotonic() noexcept -> timing::AbsoluteClockReadResult {
  timespec value{};
  if (::clock_gettime(CLOCK_MONOTONIC, &value) != 0)
    return {timing::ClockReadStatus::call_failed, 0U};
  return timing::absolute_nanoseconds_from_timespec(value.tv_sec, value.tv_nsec);
}
} // namespace
struct PilotRecoveryControl::State final {
  std::shared_ptr<PilotHardwareControl> hardware;
  PilotSessionWindow window;
  std::array<PilotPlotRecoveryRecord, 16U> records;
  std::size_t attempted{0U}, restored{0U}, plot_count{16U};
  std::optional<std::uint64_t> raw_high_water, monotonic_high_water;
  bool active{false}, hardware_entered{false}, failed{false};
  auto raw(timing::AbsoluteClockReadResult value) noexcept -> bool {
    const bool ok = value.status == timing::ClockReadStatus::ok &&
                    (!raw_high_water || value.absolute_nanoseconds >= *raw_high_water);
    if (ok)
      raw_high_water = value.absolute_nanoseconds;
    failed = failed || !ok;
    return ok;
  }
  auto operational(timing::AbsoluteClockReadResult value,
                   std::uint64_t remaining = 0U) noexcept -> bool {
    const auto ns = value.absolute_nanoseconds;
    const bool ok = value.status == timing::ClockReadStatus::ok &&
                    (!monotonic_high_water || ns >= *monotonic_high_water) &&
                    ns >= window.start_monotonic_ns && ns < window.end_monotonic_ns &&
                    remaining < window.end_monotonic_ns - ns;
    if (value.status == timing::ClockReadStatus::ok &&
        (!monotonic_high_water || ns >= *monotonic_high_water))
      monotonic_high_water = ns;
    failed = failed || !ok;
    return ok;
  }
};
PilotRecoveryControl::PilotRecoveryControl(std::unique_ptr<State> s)
    : state_(std::move(s)) {}
PilotRecoveryControl::~PilotRecoveryControl() noexcept {
  static_cast<void>(restore_plot());
}
auto PilotRecoveryControl::create(const ExactPilotFamily& family,
                                  PilotSessionWindow window)
    -> protocol::Result<std::shared_ptr<PilotRecoveryControl>> {
  const auto shape = describe_pilot_session(family, window);
  if (!shape)
    return protocol::Result<std::shared_ptr<PilotRecoveryControl>>::failure(
        shape.errors());
  auto hardware = PilotHardwareControl::create(family);
  if (!hardware)
    return protocol::Result<std::shared_ptr<PilotRecoveryControl>>::failure(
        hardware.errors());
  auto s = std::make_unique<State>();
  s->plot_count = family.shape().plots;
  s->hardware = std::move(hardware.value());
  s->window = std::move(window);
  return protocol::Result<std::shared_ptr<PilotRecoveryControl>>::success(
      std::shared_ptr<PilotRecoveryControl>(new PilotRecoveryControl(std::move(s))));
}
auto PilotRecoveryControl::begin_plot(std::size_t ordinal) noexcept -> bool {
  auto& s = *state_;
  if (s.failed || s.active || ordinal != s.restored || ordinal >= s.plot_count) {
    s.failed = true;
    return false;
  }
  s.active = true;
  ++s.attempted;
  auto& r = s.records[ordinal];
  r.ordinal = ordinal;
  try {
    r.monotonic_before = monotonic();
    if (!s.operational(*r.monotonic_before, kPilotPlotRecoveryNs))
      return false;
    r.before_idle = s.hardware->observe_h0();
    if (!r.before_idle.verified) {
      s.failed = true;
      return false;
    }
    r.monotonic_before_idle = monotonic();
    if (!s.operational(*r.monotonic_before_idle, kPilotPlotRecoveryNs))
      return false;
    r.recovery_begin = timing::read_monotonic_raw_absolute();
    if (!s.raw(*r.recovery_begin))
      return false;
    const auto begin = r.recovery_begin->absolute_nanoseconds;
    auto elapsed = std::uint64_t{0U};
    while (elapsed < kPilotPlotRecoveryNs) {
      const auto remaining = kPilotPlotRecoveryNs - elapsed;
      // Reallocation belongs to this cold boundary, never the measurement loop.
      // Reserve before sleeping so every actual wait has a retained record.
      r.waits.emplace_back();
      auto& wait = r.waits.back();
      wait.requested_ns = remaining;
      const timespec requested{static_cast<time_t>(remaining / 1'000'000'000U),
                               static_cast<long>(remaining % 1'000'000'000U)};
      // No automatic EINTR retry. Additional successful waits only finish this
      // same idle interval if MONOTONIC and RAW advanced at different rates.
      wait.syscall_status = ::clock_nanosleep(CLOCK_MONOTONIC, 0, &requested, nullptr);
      wait.raw_after = timing::read_monotonic_raw_absolute();
      wait.monotonic_after = monotonic();
      const bool raw_ok = s.raw(wait.raw_after);
      const bool window_ok = s.operational(wait.monotonic_after);
      if (wait.syscall_status != 0 || !raw_ok || !window_ok ||
          wait.raw_after.absolute_nanoseconds <= begin + elapsed) {
        s.failed = true;
        return false;
      }
      elapsed = wait.raw_after.absolute_nanoseconds - begin;
      if (elapsed < kPilotPlotRecoveryNs &&
          !s.operational(wait.monotonic_after, kPilotPlotRecoveryNs - elapsed))
        return false;
    }
    r.recovery_verified = true;
    r.after_idle = s.hardware->observe_h0();
    if (!r.after_idle.verified) {
      s.failed = true;
      return false;
    }
    r.application_begin = timing::read_monotonic_raw_absolute();
    if (!s.raw(*r.application_begin))
      return false;
    // Baseline reads are cold work too: recheck the original window immediately
    // before entering any potentially mutating hardware operation.
    r.monotonic_before_application = monotonic();
    if (!s.operational(*r.monotonic_before_application))
      return false;
    s.hardware_entered = true; // Partial/throwing entry still needs restoration.
    const bool entered = s.hardware->enter(ordinal);
    r.restoration_interval_conservative = !entered;
    r.application_end = timing::read_monotonic_raw_absolute();
    const bool timing_ok = s.raw(*r.application_end);
    r.monotonic_after_application = monotonic();
    const bool window_ok = s.operational(*r.monotonic_after_application);
    r.application_verified = entered && timing_ok && window_ok;
    s.failed = s.failed || !r.application_verified;
    return r.application_verified;
  } catch (...) {
    s.failed = true;
    return false;
  }
}
auto PilotRecoveryControl::restore_plot() noexcept -> bool {
  auto& s = *state_;
  if (!s.active) {
    if (s.attempted == 0U)
      return false;
    const auto& r = s.records[s.attempted - 1U];
    return r.hardware_restored && r.restoration_timing_verified;
  }
  auto& r = s.records[s.attempted - 1U];
  r.restoration_attempted = true;
  r.restore_call_begin = timing::read_monotonic_raw_absolute();
  const bool begin_ok = s.raw(*r.restore_call_begin);
  r.restore_begin =
      r.restoration_interval_conservative ? r.application_begin : r.restore_call_begin;
  // No entry means this owner has performed no writes. Preserve that distinction
  // rather than fabricating a restoration readback for an untouched plot.
  r.hardware_restored = s.hardware_entered && s.hardware->restore();
  r.restore_end = timing::read_monotonic_raw_absolute();
  const bool end_ok = s.raw(*r.restore_end);
  r.restoration_timing_verified = begin_ok && end_ok;
  s.active = false;
  s.hardware_entered = false;
  const bool ok = r.hardware_restored && r.restoration_timing_verified;
  if (ok)
    ++s.restored;
  else
    s.failed = true;
  return ok;
}
auto PilotRecoveryControl::records() const noexcept
    -> std::span<const PilotPlotRecoveryRecord> {
  return std::span(state_->records).first(state_->attempted);
}
auto PilotRecoveryControl::hardware_records() const noexcept
    -> std::span<const PilotPlotHardwareRecord> {
  return state_->hardware->records();
}
auto PilotRecoveryControl::failed() const noexcept -> bool { return state_->failed; }
auto PilotRecoveryControl::complete() const noexcept -> bool {
  return !state_->failed && !state_->active && state_->restored == state_->plot_count &&
         state_->hardware->complete();
}
} // namespace cpu_prefetch::runner::stage18
