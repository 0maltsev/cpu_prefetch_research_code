# D434 — Raw-clock context and worker boundary observations

Date: 2026-12-01. Engineering implementation under accepted D402/D406.
D433 remains unselected; no recovery/application choice or execution authority.

D432 owns borrowed arenas through synchronous D428 calls but records no time
bounds for D425 lifetime evidence. Extend that owner with the existing accepted
MONOTONIC_RAW clock API around each entered preparation, worker API and cleanup
call. Preserve the actual AbsoluteClockReadResult status/value, including failure
sentinels and successful-but-regressing samples. No new clock suite, conversion,
measurement window, time correction or scientific numerical rule is selected.

Keep preparation/cleanup success distinct from valid ordered timing. A preparation
begin failure prevents mapping; an end failure retains the actual mapping facts
and stops dispatch. Sample the end even after a preparation failure. Cold factory
creation/destruction of unentered contexts remains free of clock/mapping I/O.
Record preparation entry separately, so a failed pre-call sample cannot imply
that a mapping operation ran or that an unprepared context has an observed lifetime.

Before the fixed worker call, store the requested ordinal and begin sample. Count
an attempted worker only after that sample passes. Retain the last actual worker
result with its own optional ordinal; a later begin-clock failure must not relabel
previous data as that new slot. After the call, sample end even for returned/raised
failures. A failed end-clock withholds success while retaining the original worker
facts. Preserve D432's guarded lifetime, reentrant-call rejection and exception
retention. Add an explicit retained-result presence check before interpretation.

Require successful nondecreasing samples across owner observations. Keep the
high-water value from actual successful reads; never clamp or rewrite an observed
regressing timestamp. Any clock/order failure is sticky and prevents later dispatch.
It does not authorize an automatic reread, rerun, top-up or clock/window reset.
The last worker interval is bounded storage alongside48 context records, not an
unbounded per-event or per-capture log. The admitted controller must durably retain
these observations at the normal archive boundaries.

Cleanup must execute despite failed begin/end timestamps. Attempt every context,
retain mapping cleanup results separately, and make the cleanup handoff fail when
its required timing fails. Cache the first cleanup attempt and its samples; neither
repeated release nor destruction retries/resamples it. Unentered preparations need
no cleanup clock samples and gain no observed-time verification flag.

These are cold API-call brackets. Preparation creates mappings somewhere inside
its interval; cleanup releases them somewhere inside its interval. The safe-use
bound is preparation end through cleanup begin, subject to the existing ownership
and physical checks. Worker brackets include preflight, private preparation,
publication and checkpointing; they are not latency observations or a replacement
for original native phase windows. Clock-call success/order is not accepted-clock,
physical residency/lifetime, native capture, operational exit or scientific proof.
Keep original CLOCK_MONOTONIC operational checks separate; never mix clock domains.

Tests retain all13 D432 cases and add six clock-fault cases, covering call failure,
invalid timespec, overflow, regression, preparation end, both worker boundaries,
cleanup failure retention and no resampling. The complete1440-slot scripted matrix
asserts3072 cold raw samples:192 context preparation/cleanup samples plus2880 worker
samples. NUMA/locking and worker successes remain constructed; real mappings/seals/
hashes and the separate failed D428 checkpoint path retain their original scope.
Test-only clock_gettime link wrapping controls faults and otherwise delegates reads.
No physical capture, stand command, research source generation or window starts.

Run focused normal/ASan/UBSan checks, all ten native D428 tests, five D415 tests and
the cross-language checkpoint/join check in both modes. Run changed-TU static and
repository format/protocol checks. The production context header is deliberately
extended; original timing primitives, measurement loops, native worker, mapping
and scientific implementations remain unchanged. No TSan or full-memory claim.

Next integrate these observations into the complete controller/custody records.
Native begin-plot recovery still requires D433's explicit A/B selection. Restricted
access, full measured resource/time budgets and exact release/readiness admission
remain pending. Stage17 stays complete; Stage18 stays unlaunched and BLOCKED.

[Evidence](../evidence/stage18/CLOCKS-D434-20261201-01/REPORT.md).
