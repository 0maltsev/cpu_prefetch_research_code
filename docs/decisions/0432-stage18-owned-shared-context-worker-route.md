# D432 — Owned shared contexts around the Stage18 worker

Date: 2026-12-01. Implementation began 2026-11-30 under accepted D402/D406.
No scientific amendment, stand operation, release or execution authority.

D415 bound handles explicitly borrow shared arenas. Add a serialized synchronous
owner that keeps those arenas alive across the fixed D428 worker call without
exporting a shared view or bound handle. Keep the existing APIs and implementations
unchanged. Supply the default Linux memory-operations instantiation; tests use the
existing compile-time memory-operation pattern, never a runtime backend selector.

Consume one immutable ExactPilotFamily and an explicit finite shared-mapping
byte ceiling. Before any mapping, bind all1440 definitions, their48 block/context
slots, complete data plans and30 uses per slot. Compute exact records-plus-queues
mapping bytes with the existing layout calculator; reject a missing/insufficient
budget without OS mapping. This ceiling is not total RSS, source-vector, native
worker or whole-campaign memory admission.

Prepare every context once before dispatch and retain all48 mapping pairs for the
family. This conservative lifetime preserves paired hardware/package/load uses;
it does not remap or regenerate a context between captures. Stop preparation on
the first failure, retain both mapping observations and permit necessary cleanup
of the prepared/partly prepared prefix. No automatic preparation retry is supplied.

Run only the next frozen ordinal, with an original source-bound definition from
the same live family object. Byte-identical parallel-family handles are not live
ownership proof. Bind inside the owner, hold its shared lifetime through synchronous
D428 execution and retain the original worker result/errors. The native envelope
joins its controller stack and runtimes before return; physical/custody/independent
exit qualification stays separate. Do not select primary effective-count/FULL gates
here: D427/D424/D425 retain those separate scientific responsibilities.

Reject release or reentrant dispatch during the worker call before unmapping any
bytes. Such misuse is terminal and withholds an otherwise successful return while
retaining its original result for the caller's evidence path. Holding an internal
shared reference also protects against a callback dropping the caller's last owner.
Preserve terminal failure before exception/error construction and result cloning.
An incomplete worker, failed checkpoint/deadline, uncertainty, exception or rejected
order blocks future dispatch. No retry, source redraw, top-up or matrix reduction.

Release all constructed contexts after calls finish, even if an earlier release
fails. Snapshot preparation/cleanup observations and actual unknown/failure values.
Cache the first cleanup attempt; repeated release/destruction cannot retry unmaps.
Destructor cleanup covers an owner abandoned outside an active call. Callers must
serialize external access; this component is not a concurrent container. Records
are memory observations, without family timestamps, durability or access authority.

Software tests use real anonymous mappings/protection/unmap and fully sealed
read-only two-event BE source files with actual canonical hash/loading checks.
NUMA/affinity/locking observations and successful worker results are constructed.
A complete scripted1440-slot pass checks30 uses per context. A separate path calls
the actual D428 worker with only the native envelope link-wrapped to fail, retaining
its real original checkpoint before context cleanup. No accepted arrival generator,
physical capture, MSR operation, stand command or operational window is executed.

Check exact budget boundaries, partial preparations, foreign definitions, duplicate
preparation, wrong order, reentrant dispatch, mid-call release, caller-handle loss,
worker errors/exceptions, retained checkpoints and complete no-retry cleanup. Run
focused normal/ASan/UBSan tests, unchanged D415/D428 compatibility, changed-TU static
analysis, formatting and protocol/schema checks. No TSan or full RSS claim is made.

Next integrate approved recovery and hardware/context lifetime observations with
D427 and D429/D430 custody, then restricted access, measured complete resources/time
and independent release/readiness admission. Do not choose the unresolved relative
ordering of recovery/application here. Stage17 and immutable science stay unchanged;
Stage18 remains unlaunched and readiness BLOCKED.

[Evidence](../evidence/stage18/CONTEXTS-D432-20261130-01/REPORT.md).
