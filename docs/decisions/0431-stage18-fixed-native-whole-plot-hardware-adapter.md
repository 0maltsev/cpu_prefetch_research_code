# D431 — Fixed Stage18 whole-plot hardware adapter

Date: 2026-11-30. Engineering implementation under accepted D402/D406.
No scientific amendment, stand operation, release or execution authority.

D427 has a cold controller; D428 owns a capture worker. Supply the fixed Linux
whole-plot MSR component that a future admitted backend can call. Its factory
consumes an ExactPilotFamily, owns the original complete prestate and CPU set,
binds the declaration/request hashes and checks all1440 definitions for the same
hardware identity/prestate/software-prefetch mapping and one state per90-capture
plot. Resolve the accepted model6/62 mapping and require its canonical CPU order.
Do not infer missing platform values or change the old platform/MSR implementation.
Require every original H0 disable-mask bit to be zero; a partly disabled baseline
cannot be relabelled H0. Creation is cold and performs no CPUID or device I/O.

Enter exactly the next of16 frozen plots. Use the existing fixed Linux MSR writer
and independent read-only verifier, with the mapping's owned accepted CPU set.
Observe CPUID before any device access; a mismatch/failure forbids all MSR I/O,
including during cleanup. Baseline complete-value verification, H1 mask application
and reverse restoration use HardwarePrefetchWholePlotControl unchanged. H0 adds
no writes. Construct a fresh control per plot so apply/restore vectors cannot
accumulate across plots. Software-prefetch meaning stays unchanged.

Mark a plot active before entry can partially fail. Retain the successful apply
prefix and restore every possibly touched CPU through the existing control.
After restoration, independently read every original CPU even after earlier
errors; preserve complete observed values and explicit unknowns. A successful
final read cannot repair a failed restore operation. Cache the first restoration
attempt; repeated calls and destruction perform no additional MSR retry. Destruction
of an active control performs the necessary first best-effort restoration. Failed
entry, order misuse or restoration is terminal for this instance. Never advance
to the next plot after any failure, even if cleanup subsequently succeeds.

Records expose requested state separately from observed identity/readbacks and
restoration status. COMPLETE covers all16 hardware entries/restores only; it is
not a native capture, scientific result, durable record or controller-exit proof.
The adapter is single-threaded and has no dispatcher/CLI, callback backend selector,
workload execution, source generation, recovery sleep, clock/window creation,
working-copy release, retry or admission authority. Callers must authenticate exact
release, readiness, access and the original operational window separately.

Do not decide the still-separate relative ordering of recovery and application.
The future backend must integrate the approved60-second recovery observations,
D427 window checks, shared-context ownership, D428 worker and D429/D430 custody.
This component's synchronous device calls are not independently interruptible and
establish no whole-runtime/RSS budget or physical qualification.

Tests link-wrap CPUID and fixed open/pread/pwrite/close seams; no actual MSR device
is opened. Use all1440 metadata definitions with constructed tiny counts/hashes,
complete nonzero high-bit prestates and all16 balanced plots. Check identity and
baseline drift, cross-capture mismatch, partial/ambiguous writes, read/close errors,
full reverse restoration, unknown independent reads, no automatic retry and active
cleanup. Run native normal/ASan/UBSan checks, D427 and platform-control compatibility,
changed-TU static analysis, formatting and protocol/schema checks. Keep all failed
build/review evidence and distinguish software observations from stand evidence.

Stage17 and immutable science stay unchanged. Stage18 remains unlaunched and
readiness BLOCKED. Access roles, full backend/controller integration, complete
resource/time budgets and independent release/readiness admission remain required.

[Evidence](../evidence/stage18/HARDWARE-D431-20261130-01/REPORT.md).
