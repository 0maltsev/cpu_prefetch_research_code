#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_SESSION_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_SESSION_HPP
#include "cpu_prefetch/runner/stage18_pilot_layout.hpp"

namespace cpu_prefetch::runner::stage18 {
inline constexpr std::uint64_t kPilotOperationalCapNs = 604'800'000'000'000U;
inline constexpr std::uint64_t kPilotPlotRecoveryNs = 60'000'000'000U;
struct PilotSessionWindow final {
  std::string session_id, declaration_sha256, exact_request_sha256;
  std::uint64_t start_monotonic_ns, end_monotonic_ns, prospective_runtime_ns;
};
struct PilotSessionShape final {
  std::array<std::size_t, 1440U> shared_contexts{};
  std::array<protocol::RequestedHardwareState, 16U> states{};
  std::uint64_t windows_and_recovery_ns{0U};
};
enum class PilotEffectiveGate : std::uint8_t { pass, fail, unresolved };
struct PilotCaptureOutcome final {
  bool native_complete{false};
  std::uint64_t measurement_offered{0U}, measurement_accepted{0U}, measurement_full{0U};
};
struct PilotArchiveOutcome final {
  bool retained{false};
  // Absent means analysis/validation did not finish, not an UNRESOLVED estimate.
  // The backend obtains this from original-derived live raw/arena analysis and
  // verified durable retention for this exact capture. Final shared cleanup and
  // full-family custody remain separate. A native capture cannot supply the gate.
  std::optional<PilotEffectiveGate> primary_gate;
  // Independently reconciled raw counts must agree with the native return.
  std::optional<PilotCaptureOutcome> analyzed_capture;
};
enum class PilotSessionStop : std::uint8_t {
  not_started,
  complete,
  window_failed,
  preparation_failed,
  plot_failed,
  marker_failed,
  capture_failed,
  counts_invalid,
  measurement_gate_failed,
  archive_failed,
  restoration_failed,
  cleanup_failed,
  final_publication_failed,
  exception,
  validation_failed
};
struct PilotSessionResult final {
  PilotSessionStop stop{PilotSessionStop::not_started};
  std::size_t attempted{0U}, completed{0U}, retained{0U}, analyzed{0U}, unresolved{0U},
      plots_attempted{0U}, restoration_attempts{0U};
  bool restoration_verified{false}, cleanup_attempted{false}, cleanup_verified{false},
      final_publication_succeeded{false}, clock_or_deadline_failed{false},
      archive_failed{false}, validation_failed{false};
};
// Cold control flow only. A production caller must separately authenticate the
// full declaration, live source owner, exact release, admission and fixed window.
// Parsed metadata or a window struct confers no execution authority. No live
// backend, command/dispatcher entry or runtime backend selector is supplied here.
class PilotSessionOperations {
public:
  virtual ~PilotSessionOperations() = default;
  virtual auto now_monotonic_ns() const noexcept -> std::optional<std::uint64_t> = 0;
  virtual auto prepare(const PilotSessionShape&) -> bool = 0;
  // Must retain original recovery/apply observations and complete the full
  // recovery before any capture. Apply/recovery relative order is not chosen by
  // this controller; native qualification and D425 checking remain separate.
  virtual auto begin_plot(std::size_t, protocol::RequestedHardwareState,
                          std::uint64_t recovery_ns) -> bool = 0;
  virtual auto mark_attempt(std::size_t) -> bool = 0;
  virtual auto capture(std::size_t, const PilotCaptureDefinition&)
      -> PilotCaptureOutcome = 0;
  // Called exactly once after every entered capture, including exceptions.
  // Null outcome means capture threw; never synthesize a success receipt.
  // Retention and validated analysis are separate. Return no gate on incomplete
  // or failed validation/custody; the next capture requires a valid result here.
  virtual auto archive(std::size_t, const std::optional<PilotCaptureOutcome>&)
      -> PilotArchiveOutcome = 0;
  // Must restore even after partial begin_plot failure or deadline expiration;
  // independent complete-value readbacks/custody belong to the native backend.
  virtual auto restore_plot() noexcept -> bool = 0;
  virtual auto release_contexts() noexcept -> bool = 0;
  virtual auto finish(const PilotSessionResult&) -> bool = 0;
};
[[nodiscard]] auto describe_pilot_session(const ExactPilotFamily&,
                                          const PilotSessionWindow&)
    -> protocol::Result<PilotSessionShape>;
[[nodiscard]] auto run_pilot_session(const ExactPilotFamily&, const PilotSessionWindow&,
                                     PilotSessionOperations&)
    -> protocol::Result<PilotSessionResult>;
} // namespace cpu_prefetch::runner::stage18
#endif
