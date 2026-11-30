# D425 — Recorded Stage18 family lifetimes, restoration and recovery

Date: 2026-11-30. Engineering implementation under accepted D402/D406.
No scientific amendment, empirical qualification, native dispatch or execution.

Add a bounded capture-frame constructor inside D424's retained original-file and
reader context. Derive source/count/gate, shared mapping/cleanup, private/guard/
monitor, native clock and identity metadata from the checked original control and
combined raw result. Bind its full D424 receipt hash and original control identity.
D424 gains a private context seam; its public result and schema remain unchanged.
Frame construction/schema work precedes all D424/D423 final integrity checks.

Require an explicit caller-authenticated capture-host family/boot binding. Never
substitute the analysis computer's boot identity or a source-reader creator ID.
Recorded clock samples use the existing MONOTONIC_RAW suite. Store exact absolute
nanoseconds, using the already validated native absolute/relative clock equations;
do not multiply absolute nanoseconds into a uint64 picosecond coordinate. Logical
declared durations remain picoseconds. A near-uint64 timestamp is not a new clock
frequency or calibration. Original clock qualification/custody remain separate.

Stream one bounded frame at a time, with explicit node/per-frame/total-byte and
metadata/deadline limits. Retain only 48 context summaries, 288 paired sources,
16 plot summaries, two sets of at most 1,440 compact control/receipt digests and
counts/hash state, not 1,440 full capture reports. Reject reused originals/receipts
whose distinct capture identities require distinct bytes. Check
exact declaration replay, ordinal/cell/run/block/plot/context identity and complete
prospective capture hashes, one source-bank digest and common family/boot identity.
Authenticate source membership and retain exact counts, hashes and paired equality
across hardware/package cases. Do not claim frame authentication from JSON shape.
Each context-bound replay digest must identify exactly one context; it may repeat
across that context's paired captures, but not across different binding inputs.

Compare each context's complete shared geometry/preparation/object identity, node
and replay digests across its 30 captures and match the original later cleanup.
Require explicit preparation/release intervals around every observed use. Reject
overlapping shared address ranges during overlapping lifetimes and private/stack-
guard/monitor overlap with any live context. Allow address reuse after a recorded
release, including between blocks. This does not require all 48 contexts to be
simultaneously allocated, qualify physical readonly/lifetime state or assert
cleanup of unobserved prepared contexts in an incomplete family.

Check all required plots in the exact approved order. Preserve complete uint64
MSR prestates and non-prefetch bits, all declared CPUs, per-plot H1 forward apply/
reverse restore traces, and independent full-value post-restore reads; H0 introduces
no writes. Require successful raw-clock samples spanning at least the approved
60-second recovery before the first observed use of each plot, after previous plot
restoration. Restoration follows that plot's last observed phase checkpoint.
The observed span must fit the prospective cap; complete operational budgeting,
the native transition implementation and recovery order-effect diagnostics remain
separate. Recorded duration/readback agreement never establishes physical recovery
or live environment restoration. No apply/recovery relative order is selected here.

COMPLETE describes all 1,440 recorded frames/48 contexts/16 plots/288 sources and
30 uses per context. STOPPED describes an ordered retained prefix. A known FAIL
measurement gate must end that prefix; no following frame or retry is accepted.
FULL and known low counts remain valid evidence with a failed separate gate.
Undefined UNRESOLVED outcomes remain retained and unresolved; they are not silently
converted to known low counts. Warmup FULL stays separate. Neither status grants
scientific qualification, covariance/operational admission or advancement.

Family-frame originals, full native publisher/layout binding, custody, complete
physical/family validity, analysis access and resource/runtime/readiness still need
qualification. Metadata expansion from one tiny original SOFTWARE capture tests
the complete relationships; it is not 1,440 raw validations or pilot observations.

[Evidence and remaining work](../evidence/stage18/FAMILY-D425-20261130-01/REPORT.md).
