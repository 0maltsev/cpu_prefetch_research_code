# D439 — Fixed native session composition verified in software

The new fixed session joins recovery A,48 persistent shared contexts, original
sealed-source transfer, the native worker and independently reconciled checkpoint
feedback under one original window and explicit resource/deadline budgets. It
records each exact attempt/capture and a separate before-exit session ledger,
including unused contexts, failed prefixes, raw-clock boundaries, restoration,
cleanup, actual worker facts, retained receipts and write uncertainty. It permits
one invocation and has no dispatcher or execution/admission authority.

All18 composed cases pass normally and under ASan/UBSan. A full1440-capture
script exercises real credential-bearing IPC, sealed BE source loading and
actual context mappings. Worker results, placement observations and recovery
are scripted, and the artifact sink is memory-only. No native capture, physical
hardware control or stand experiment was executed. Actual emitted attempt,
capture and ledger bytes pass the new strict schema. Targeted clang-tidy,
format, protocol/schema fixtures and canonical checks pass.

Review defects were repaired and covered: prior worker results cannot attach to
a later pre-entry failure; malformed phase metadata fails safely; failed or
regressing monotonic reads latch failure and retain observations; post-write
record/finalization deadlines gate success; sink reentry cannot dispatch or
publish a premature final ledger. Metadata limits apply before the extra graph
copy/hash, node-order reserves include the dummy entry, and rebound duration or
prospective-observation contradictions fail before mapping/hardware. Initial
compile/static diagnostics remain retained with the successful final evidence.

See the [composition decision](../../../decisions/0439-stage18-fixed-native-session-composition.md)
and [remaining preparation plan](../../../STAGE18_PREPARATION_PLAN.md).
D441 separately accepts the pilot custody policy. D442 removes the independent-
reviewer gate; no independent scientific review is claimed or required. Restricted
blind analysis, H3 chronology and all numerical and operational limits remain.

Stage17 is complete and its data is preserved. Stage18 is unlaunched and BLOCKED.
The current native feedback channel still provides local live retention, not the
production encoded-custody/release lifecycle. Next complete that lifecycle and
its fixed production transport/dispatcher, actual source/layout/resource/runtime/
clock/Q15/control qualification, masked-access enforcement, and exact clean
release/readiness admission. Final family cleanup/custody and externally observed
native/controller exit remain separate. Give a measured complete ETA before
launch;26h41m20s is only the fixed windows/recovery lower bound.
