# D428 — Owned native worker and post-cleanup original checkpoint

Date: 2026-11-30. Engineering implementation under accepted D402/D406.
No scientific amendment, dispatcher entry, readiness or experiment authority.

Connect a D415 BoundPilotCapture directly to run_native_pilot_capture and D426's
synchronous publisher in a separate worker library. Own the bound definition and
decoded source-vector handles plus the bounded prospective binding across the
call; the arena and sink remain borrowed and stable. Authenticate prospective
design/release/live source provenance and operational window externally. No
runtime backend selector, hardware transition or scientific gate is introduced.

Reuse D426's exact binding/layout/shared-context/work checks before native entry.
Reserve maximum raw capacities, original node bytes and the control allowance;
separately reserve checkpoint bytes against an explicit total. Require finite
publication/finalization deadlines and recheck that fixed phases plus normal
drain bounds fit at native entry. This does not qualify whole-process RSS,
monitor/control growth, cold publication time, interruptible native/I/O calls,
the complete operational window or an all-in runtime. A qualified supervisor
and exact caller admission remain necessary before execution.

Add an internal publication journal to D426 without changing its public API or
wire bytes. Reuse its payload hash rather than scanning raw bytes again. Reserve
six journal slots before native entry. Mark write uncertainty before calling an
opaque sink; move the expected receipt into the journal only after every returned
binding field matches. Preserve that prefix across failed publication, allocation
or native cleanup. Sink failure, exception or a false receipt may leave unconfirmed
originals; never turn that uncertainty into a verified receipt or delete it.
Reject a duplicate publication callback without another write.

After the native call returns or throws, attempt a distinct original checkpoint
with the actual final cleanup result, verified capture receipt prefix, callback/
write counts and uncertainty. A thrown native call has null final observations;
do not fabricate a final native stop or successful cleanup. Checkpoint schemas
enforce envelope shape, false authority/custody flags and completion consistency;
schema acceptance does not verify physical controls or original bytes/provenance.
Keep the primary effective gate null until separate raw/analysis validation.

Native completion requires an actual returned COMPLETE result, native publication
flags, exactly one successful callback and six verified receipts. It is separate
from checkpoint, deadline, archive and scientific validity. After a successful
checkpoint write, retain its verified receipt even if its deadline was reached;
record checkpoint_deadline_met separately. A handoff needs both. Checkpoint errors
are bounded diagnostics; no automatic retry or truncation occurs. Finalization
deadlines are explicit caller inputs and cannot silently extend the admitted
operational window. Shared context release remains outside this private capture.

Software qualification links the actual worker and publisher with a test-only ELF
wrapper replacing the native envelope call, plus a controlled clock for the late
checkpoint case. It uses sealed tiny original sources and the existing mapped
software runtime, with simulated NUMA/locking/affinity. Only R0 supplies actual
software raw observations; other package cases preserve absent observations.
Cleanup observations in the wrapper are constructed. No physical native envelope,
MSR, stand command, approved-rate source generation or operational window is run.
The production archive still references the real native symbol; wrapping is local
to the test target. The D426 fixture is extracted to a shared test header.

Ten native worker cases cover the paired matrix,200seconds/eighth block, preflight
failure, caller-handle/binding mutation, duplicate callbacks, native/cleanup/sink
failures, quota rejection and late checkpoint receipt preservation. A separate
Python check authenticates all seven emitted software originals, reconstructs
both raw joins and rejects eight checkpoint-schema mutants. Run affected normal/
ASan/UBSan, static and protocol checks before committing the integration.

Next integrate original checkpoint reading with D424/D425, durable archive/frame
custody, numerical gates and D427's real transition/context backend. Apply/recovery
admission, physical controls, whole memory/storage/time, restricted access, review
and exact-release/readiness remain unresolved. Stage17 and scientific bytes remain
unchanged. This library supplies no launch or data-release authority.

[Evidence](../evidence/stage18/WORKER-D428-20261130-01/REPORT.md).
