# D366: Correct S180 source-ID parsing and proven pre-hardware aborts

Engineering repair of the two actual S180 failures on24November. No protocol
snapshot, approved source identifier, seed, count, duration, numerical convention,
measurement kernel, custody rule or experimental deadline is changed here.
This decision grants no retry, live-owner reconstruction or window reset.

## Preserve the approved source IDs

The shared formal opaque-ID parser rejects `/`. S180 incorrectly used it for
both realized source_artifact IDs and sealed source-context descriptor IDs.
The approved D310 IDs are slash-separated opaque identifiers. Add a local S180
source-artifact validator that preserves the existing256-byte bound and ASCII
grammar while admitting `/`. They remain identifiers, never paths. Other fields,
including programme IDs, continue using the unchanged strict shared parser.

Regressions use all36 approved blueprint namespaces in both actual descriptor
parsing and read-only sizing. Invalid/empty/oversized source IDs and a slash in
an unrelated programme ID still reject. Both positive cases reproduced the old
failure before the repair. The retained bank's actual counts/IDs/hashes reproduce
the frozen34247ce rejection and pass the repaired development native description
for all180 captures; this reads metadata only and grants no source provenance.

The cold planning helper now probes all36 approved IDs with an explicitly
prospective diagnostic document and a fixed non-observation hash. The result
cannot become an executable plan or verified source bank. Both qualified-service
preflight and source preparation run this check before original generation is
consumed. Existing original generation/independent verification remain mandatory.

## Prove the early-abort case rather than infer it from a missing owner

At controller entry, before namespace/source work, record original root CPU
controller state, maintenance configuration/timer state, full MSR values/devices,
compaction value and empty/unoccupied lease identity under the actual root unit,
PID/start ticks, boot and window. Publish a separate durable preparation-intent
marker before entering any environment preparation, including partial entry.

The fixed supervised stop-post may handle an absent compaction directory as a
verified no-op only when the original pre-hardware witness exists, its owner is
dead, no preparation-intent marker or isolation/recovery evidence exists, the
unit has only the stop-post process/no children, and every original observed
control/lease/device still matches. It writes a separate early-abort receipt and
performs no hardware write, lease truncation, stop command or restoration action.

Missing witness, live original owner, unknown tasks, occupied/replaced lease,
changed controls, partial isolation or a preparation marker with missing owner
still fail/quarantine. The existing owned hardware-recovery path is unchanged.
Pre-owner failures retain a diagnostic outside the nonexistent compaction
directory. The actual historical failed root has no such prospective witness;
these changes must not manufacture one or relabel its failed stop-post as passed.

The qualified service package explicitly includes the updated planner, source
author and compaction module plus the unchanged D333 approval record needed by
the relocated module. Recovery runtime preparation overlays only its verified
compaction leaf on real immutable common-source copies, reconstructs exact bytes
and preserves all other common files. This prevents an old stop-post module from
silently handling a new controller. No old stand package is modified by this fix.

## Verification and remaining authority

The native foreign-parent negative fixture formerly used literal PID1. That is
the actual controller in an isolated PID namespace, so the purported mutant is
valid there. Use an explicitly different positive PID; no production ownership
check is relaxed. Retain the initial failure and the corrected full-suite proof.

Relevant parser/native suites, ASan/UBSan, real file/lease lifecycle tests,
source-before-consumption failures, coordinator boundary ordering, recovery
package reconstruction, static analysis and repository contract checks must
pass before a clean replacement native candidate is qualified. Preserve frozen
34247ce and its original proof; never overwrite it or silently claim its old
hash qualifies the repaired image. Existing live controller bindings remain
fail-closed until a replacement is explicitly reviewed and bound.

All36 generated schedules and108 original bank files stay on the stand. Any
continuation must independently verify and reuse that bank without regeneration,
preserve the failed attempt and obtain a concrete prospective continuation
decision for its finite owner/window/release boundary. No pilot or qualification
is launched by this engineering repair.

[Repair verification](../evidence/stage17/PILOT-D366-REPAIR-20261124-01/REPORT.md).
