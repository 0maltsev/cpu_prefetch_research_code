# D421 — Native phase-publication evidence into paired raw validation

Date: 2026-11-30. Engineering implementation under accepted D402/D406.
No design change, native publisher qualification, empirical validity or execution.

Add a separate offline adapter for the two `service_phase_raw` publication records.
Derive the D420 raw observations and native checksum inputs from the same bounded,
type-preserving snapshots. Caller cannot independently supply a success report or
an unrelated checksum/window binding. D411 full replay, the live original source
pair and the D416 population must refer to the same complete declaration.

Use the unchanged generic formal-service `_primary_bindings` and `_current`
helpers, which carry no S180 duration/count caps. Require exact Stage18 artifact
role `STAGE18_PRIMARY_RAW` and the unchanged binary format; reject use of an S180
role as Stage18 evidence. This defines the new adapter's prospective namespace,
not an implemented or qualified Stage18 native publisher. Native serialization
of these record fields already exists; Stage18 control/envelope writing remains
separate integration work.

Require both owners available/not stopped, exact row layouts, matching run IDs,
sealed complete/nonoverflowed snapshots, exact capacity/count/byte equations and
last-append status. Producer primary rows include ACCEPTED and FULL. Consumer
rows include accepted events only. Published requests/retained attempts/accepted/
FULL/consumed counts, polls, EMPTY and checksums must agree with the recorded
lifecycle and internally reconciled original raw bytes. Consumer terminal EMPTY
resets its last append to null; it is not the last accepted consumer observation.
Producer current must equal the last original producer row, including FULL's null
accepted ordinal/linearization and accepted ordinal zero as a real value. A zero
attempt warmup has null producer current/append, not an invented row.

Require an explicit D415 capacity policy and prospective row capacities.
TIGHT_EXACT_COUNTS_V1 uses max(1, actual original offered count) for both raw
capacities and producer attempt limit. PRESERVE_REQUESTED_BOUNDS retains caller's
explicit prospective capacities, each covering the producer bound. Their selection
and native-layout/resource admission are not authenticated here; keep those claims
false and state the caller's responsibility. Never derive capacities from an
untrusted published snapshot alone. This does not change D415 behavior.

Reject the Q16b `completion_interval` field, including null. Both original raw
phases are reconciled internally by D420 with the scheduled-arrival cohort and
normal drain. Reconciled FULL and genuine low/undefined effective counts stay
retained with their separate gates; no repeat, extension, publication or advancement
is authorized. D420's native empty-measurement incompatibility remains enforced.

Before invoking the inner validator, reject output aliases against all four outer
original primaries, all bank originals and sealed sources, and the other output.
This must precede any write even if inner paths are subsequently replaced; later
receipt rejection cannot repair overwritten evidence. Require distinct original
primary identities and two fresh private owned single-link outputs.
Retain all four original primary descriptors and directory namespace guards through
final producer-row reads and outer receipt/schema checks. Rehash both joined files
at final handoff and preserve epochs; keep partial outputs and original evidence on
failure. D420 gains an optional verified owned primary-root FD so the outer pinned
root also anchors its inner D419 reads. Its default behavior, existing schemas and
all S180/native source bytes remain unchanged. Never redirect through a detached
path or weaken the previous identity/lifetime checks.

This proves publication-field consistency with original raw observations only.
Original native artifact custody, shared arena/node reconstruction, all54 residency
observations, hardware, private/shared cleanup, recovery/restoration, full native
control, bounded controller/custody, complete resources/runtime, access and readiness
remain separate requirements. Software fixtures use explicitly substituted tiny
SOFTWARE rates and constructed native records; no physical performance or
approved-rate research-source claim is made.

[Evidence and remaining work](../evidence/stage18/PUBLICATION-D421-20261130-01/REPORT.md).
