# D425 — Recorded family lifetime, restoration and recovery

The new Stage18 family path checks ordered capture frames, persistent mapping
identity/lifetimes, paired sources and per-plot restoration/recovery metadata.
The compact frame constructor runs inside D424's original-file guards. Stage18
remains unlaunched: this evidence uses one original tiny SOFTWARE capture plus
explicitly expanded family metadata, not 1,440 actual raw validations or research
observations. No stand command or operational window occurred.

Fresh final verification: the complete 19-case registered family suite passes
normally (109.10s) and with Python debug allocation/development mode (129.40s).
The three-suite compatibility batch passes (303.67s), including D424 capture and
legacy S180 family validation. Format/protocol/fixture/canonical checks pass: 54
protocol artifacts, 12 authoritative hashes and 479 implementation schemas. Four
family receipts, one original capture frame and one failure receipt validate;
all 101 invalid schema mutations are rejected. One hundred base files are preserved,
with only D424's private context seam extended.

## Implemented scope

[The module](../../../../tools/stage18_pilot_family_v1.py) has two APIs. The capture
frame API derives shared/private mappings, stack guards, monitor interval, source
bindings, counts, gates and native clock bounds from D424's live checked control
and combined result. It binds the original control identity, full prospective row
and D424 receipt hash. Frame/schema work runs before D424/D423's final reader,
original-file, replay and candidate guards. An injected same-byte original write
during frame-schema validation is rejected. D424's public receipt/schema and the
S180 implementation remain unchanged.

Capture-host family and boot IDs are explicit caller-authenticated inputs. The PC's
boot identity is never used as the stand's identity. Absolute observations remain
exact native nanoseconds; logical durations remain picoseconds. Tests cover a
large absolute nanosecond clock that would overflow a uint64 absolute-picosecond
representation. Clock/source/publisher custody still requires qualification.

The family API streams one bounded frame at a time. Limits cover metadata nodes,
per-frame bytes, cumulative frame bytes and a single absolute deadline. Fixed state
contains 48 context summaries, 288 paired sources, 16 plots, two sets of at most
1,440 compact digests and counters/hash state. It retains no full capture-report
population or residency vectors. These bounds do not establish whole-process RSS
or guarantee the caller's iterator/reader progress.

Checks cover full declaration replay, exact capture/cell/block/plot/context order,
one family/boot/source bank, source membership and paired hashes/counts, unchanged
shared preparation/geometry/object identity and exact later cleanup. Control and
combined-receipt hashes cannot be reused for distinct captures; each replay digest
binds only one context. Shared address overlap is rejected for overlapping recorded
lifetimes, as is private/stack-guard/monitor overlap with any live context. Reuse
after a recorded release, including between blocks, is allowed. The API does not
require all 48 contexts to stay allocated simultaneously.

All applicable hardware plots must follow D411's approved order. Full uint64
prestates/non-prefetch bits, exact CPU coverage, H1 forward apply/reverse restore
traces and independent full-value post-restore reads are checked. H0 adds no writes.
Successful MONOTONIC_RAW sample pairs must span at least 60 seconds before a plot's
first observed use, after previous plot restoration. Restore timing follows that
plot's last observed checkpoint, and the observed family span fits the prospective
cap. This does not select apply/recovery relative ordering, establish carryover
absence, qualify the clock or prove physical/live-environment restoration.

COMPLETE means the recorded matrix has 1,440 frames, 48 contexts with 30 uses each,
16 plots and 288 sources. STOPPED retains an ordered prefix. A known FAIL gate must
end that prefix; later records are rejected. FULL and known low counts are retained
without a retry or replacement. UNRESOLVED is not converted into known low counts
or scientific qualification. Warmup FULL remains separate from the measurement gate.
All 20 custody, physical, scientific, resource, runtime and authority flags stay
false in the family result, including for COMPLETE.

## Verification evidence

The 19 targeted cases cover the complete metadata matrix, original-derived frame
construction, late original mutation, missing/duplicate/reordered/extra captures,
shared/source/cleanup substitutions, CPU/full-value restoration, recovery timing,
lifetime/address reuse and overlap, mixed boot/bank identities, stopped FULL/low
prefixes, unresolved outcomes, bounds, streaming cutoff and large absolute clocks.
Final registered normal/debug and compatibility results are in
[verification](verification.json).

The missing import initially failed before implementation. The first integration
setup used a 180-second pair deadline against the source owner's 120-second loading
limit; it was corrected to the existing 90-second software fixture deadline. The
complete matrix then passed. An expanded 17-case suite passed before the final
duplicate-control and context-replay boundary checks were added.

Coordinator review reproduced one gap: an internally consistent context could
reuse another context's context-bound replay digest. The targeted regression
fails against the [retained pre-repair source](review-before-source.py). The repair
binds each such digest to one context. A fresh final suite runs against the fixed
source; earlier receipts/debug results remain explicitly superseded. No independent
agent review was performed in this step; independent scientific review remains a
readiness requirement. [Review record](review.json).

The first version of that regression selected context 6, which was not the context
at the chosen position in the seeded order. Its intended mutation was never applied;
the first 19-case normal/debug batches therefore each had 18 passes and this test
failure. The test now derives the context from the approved declaration and asserts
that the mutation occurred. The corrected regression fails against the old source
and passes against the repair normally/debug allocation. Final registered batches
were then rerun on the frozen corrected source; all earlier logs remain retained.

[Four reproduced receipts](family-proof.json) cover complete unresolved metadata,
stopped FULL, stopped low count and warmup-only FULL. [The driver](reproduce_family.py)
starts from one actual tiny original-file validation and expands only metadata with
explicit SOFTWARE identities, clocks and digests. It also checks the injected
original-file guard failure. These are not 1,440 collected runs, covariance evidence
or approved-rate source qualification. Synthetic raw originals/scratch are removed;
reports/code remain on this PC. No C++ changed and no new native sanitizer result
is claimed; Python development/debug allocation checks cover this change.

The global link check retains the same 17 historical missing targets in eight
unchanged documents; all six changed Markdown documents pass their scoped check.
[Document scope](document-scope.json), [preserved sources](source-bindings.json),
[manifest](evidence-manifest.json). Verify offline with
`python3 -B docs/evidence/stage18/FAMILY-D425-20261130-01/verify_packet.py`.

## Remaining work

Qualify the native Stage18 family/control publisher and native layout bindings,
authenticate original capture frames and family observations through custody,
and integrate the bounded controller. Then finish restricted analysis access,
complete storage/memory/runtime budgets, independent review and release/readiness
admission. D417 recovery-order diagnostics, actual pilot numerical qualification
and scientific count selection remain separate. No experiment, data release,
retry, top-up or Stage17 rerun is authorized by this software receipt.

The approved eight-block pilot remains 1,440 captures. Fixed windows/recovery alone
total 26h41m20s; that is not an all-in ETA. The seven-day operational cap has not
started. [Decision](../../../decisions/0425-stage18-recorded-family-lifetimes-and-restoration.md).
