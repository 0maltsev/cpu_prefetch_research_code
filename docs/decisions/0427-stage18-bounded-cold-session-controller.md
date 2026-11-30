# D427 — Bounded cold Stage18 session controller

Date: 2026-11-30. Engineering implementation under accepted D402/D406.
No scientific amendment, live backend, dispatch entry or launch authority.

Stage17's controller is fixed to180 captures/two plots and its own blueprint,
source and24-hour contracts. Add a separate Stage18 cold state machine using
the immutable D415 ExactPilotFamily. Preflight all1440 native definitions, all48
contexts with30 paired uses, and all16 plot states. Bind the declaration and exact
request hashes to an explicit existing seven-day window and prospective runtime.
Derive the fixed measurement/warmup/recovery floor from native definitions; reject
missing/incompatible measurement definitions or a budget below that floor.
This is a consistency check, not authentication of sources or readiness/budgets.

Check a nondecreasing optional monotonic clock before preparation/each capture
boundary, after plot entry, after capture/archive, and through exit. Reject an
expired/not-yet-open original window or insufficient remaining prospective budget
before preparation. Snapshot its scalar bounds before callbacks; never reset or
extend the original window. The prospective runtime is an input for admission,
not a measured total ETA or an interruptible per-callback watchdog. A qualified
supervisor and complete per-phase/native resource budgets remain required.

Restore the previous plot before starting the next. Require the plot-entry
operation to include the approved60-second recovery before every plot, including
the first. Leave apply-versus-recovery ordering inside the native transition
contract: D425 did not select that relative order, and this state machine makes
no new scientific choice. Set restoration responsibility before entering a plot,
so partial/throwing entry also reaches restoration. Stop on a failed restoration;
there is no next plot or automatic retry. Clean partially prepared contexts even
when preparation fails. Preserve the first stop cause and separate exit failures.

Mark before entering each capture; attempted counts mean actual capture calls,
not marker records. Call archive exactly once after every entered capture,
including native failure, exception, or deadline expiration. Preserve a null
outcome on exception. Retained counts include successfully archived failed
evidence. Do not delete/release observations or retry an archive/capture here.
Only a native-complete outcome can be checked for offered/accepted/FULL arithmetic,
exact original offered count and a recognized primary effective-count status.
Any measurement FULL or known failed primary gate ends the retained prefix after
archiving. UNRESOLVED remains unresolved and cannot trigger a top-up. Warmup
correctness/drain/reset belong to native_complete; no warmup-FULL filter is added.

COMPLETE means the full scripted control flow completed, including successful
restoration/cleanup/final-publication callbacks and a still-valid exit clock.
It establishes no physical restoration or scientific qualification. Restoration
verification starts false until a restoration is actually attempted; its field
then summarizes callback success, not independently verified hardware readbacks.
Publication after deadline is limited to necessary evidence/exit work, with no
new capture/plot allowed. This synchronous library cannot interrupt blocking
callbacks. The production caller must authenticate the full prospective design,
live original source owner, exact release, access/readiness and original window.

Software tests use D411/D412 metadata with declared two-event counts and dummy
hashes, never generated/loaded original source payloads. A test-linked callback
model advances a scripted clock without waiting or invoking native capture/MSRs.
Seventeen cases cover full/block/terminal prefixes, all plot orders and contexts,
FULL/low/undefined gates, invalid counts, exceptions and exit failures, and24
clock-fault boundary combinations. Normal and ASan/UBSan verification plus the
unchanged D426 and S180 controller compatibility selection are required.

Next bind this state machine to the native source-bound worker/D426 publisher,
original recovery/restoration/context observations and durable archive/frame
custody; qualify the resulting full D424/D425 path. Apply/recovery admission,
physical controls, whole memory/storage/time, restricted access and exact-release
readiness remain unresolved. No scientific source, stand command, operational
window or experiment is started by this decision.

[Evidence](../evidence/stage18/SESSION-D427-20261130-01/REPORT.md).
