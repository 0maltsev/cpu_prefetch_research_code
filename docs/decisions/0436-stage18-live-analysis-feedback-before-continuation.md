# D436 — Original-derived live analysis before controller continuation

Date: 1 December 2026 (Europe/Moscow).

The D427 controller accepted a primary effective-count gate from `capture()`,
before the raw analysis ran. `archive()` returned only a boolean. A regression
with an effective-count failure discovered during archival nevertheless completed
all1440 scripted captures. That interface cannot implement D402's existing stop
on the first known primary-gate failure.

Remove the scientific gate from `PilotCaptureOutcome`. Native completion and
independent producer counts remain capture facts. Return a separate
`PilotArchiveOutcome` containing durable-retention success and an optional
original-derived primary gate plus independently reconciled capture facts. Those
facts must match the native completion/counts; absent, incomplete or mismatched
analysis cannot authorize continuation. The controller checks that feedback before another
capture. Missing or invalid analysis is a failure, never an UNRESOLVED estimate.
Only a genuine numerical UNRESOLVED result can continue without top-up. FULL
remains an independent known stop even if analysis fails. Failed/throwing captures
still receive exactly one retention attempt, then required cleanup; a passing
archive gate cannot validate incomplete native work or inconsistent counts.

The analyzed counter counts successful live raw/arena analysis handoffs, including
valid FAIL/UNRESOLVED data. It does not attest final capture/family validity,
hardware state, source provenance, full custody or process exit. Archive failure,
live-validation failure and native/correctness failure remain distinct facts.

The final D429/D430 route requires actual family-context cleanup, which occurs
after the persistent contexts' final uses. It cannot provide each capture's live
continuation gate. Do not invent cleanup, release contexts early, treat an old
receipt as a live exit, or use the combined zero-loss/estimability summary as the
primary effective-count gate. The live adapter must derive the latter from
measurement phase `primary_effective_count_gate` in original raw/lifecycle/arena
analysis, retaining FULL separately. Final cleanup-dependent validation and
custody remain required after actual release.

No numerical, scientific design, storage/release or access rule changes. This
repairs the software ordering needed to enforce the already approved method.
Originals, joined candidates and failed prefixes remain retained. Original-host
source ownership stays in its creating Python parent/thread; no forked analysis
worker may inherit that authority. Full source/worker IPC, durable feedback and
family evidence, complete resource/time budgets, reviewer access/review and
exact release/readiness remain separate launch gates. No experiment is started.

The new original-file adapter derives its inputs from the saved checkpoint and
control, checks the seven original identities/bytes and existing deterministic
arena/raw/lifecycle analysis, and returns independently reconciled native facts
plus the true primary gate. Its guarded context spans a pending retention
operation and verifies original/candidate/source/replay/result integrity again
before successful exit. The parent must withhold continuation ACK until that
exit. Its snapshot convenience API expires file guards on return. Both APIs keep
all final-validity, custody, durable-retention and execution claims false; neither
replaces the fixed parent bridge or authorizes data release.
