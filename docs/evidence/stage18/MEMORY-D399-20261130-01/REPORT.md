# D399 native allocation candidate and memory accounting

**PASSED:** the18-control stand inspection finishes in16.506s. All24 native
software tests pass normally and under ASan/UBSan; all nine registered Stage18
suites and six new Python cases pass. No new measurement, source generation,
active-plan change or raw-payload transfer occurs.

For the18 retained representatives, the sum of original raw-buffer capacities
is53,404,817,280B. The exact-source allocation candidate requires26,698,970,896B,
a reduction of26,705,846,384B (about50.0%). This is **a sum across selected
captures, not simultaneous RAM savings or a forecast for ungenerated Stage18
sources**. All offered source counts and identities remain unchanged. The
candidate is not installed in any collection plan.

## What changed

The [planning helper](../../../../tools/stage18_native_memory_v1.py) prepares
a separate candidate using exact declared source counts and preserved source
bindings. It never produces an admitted execution ticket. The native generic
service requires raw capacities to cover its producer attempt bound; reducing
only capacities correctly fails. The candidate therefore sets both capacities
and the execution attempt bound to `max(1,n)`. It keeps the original offered
count, source-generation ceiling, windows, drain/poll limits and queue/data
configuration. Zero warmup still offers zero events, with one unused capacity
row required by the positive native bound. Empty measurement is rejected.

One producer row per offered event includes FULL outcomes. Consumer primary
rows, including drain completions, cannot exceed accepted/offered events.
Neither accepted-only counts nor effective counts are used to size retention.
No original source, observation or failed evidence is trimmed, regenerated or
replaced. Physical source-payload verification and exact native layout/profile
admission are mandatory before any future candidate use.

The same helper validates nine-region plus monitor/guard accounting and
constructs a publication liveness ledger. Capture/shared mappings and native
source vectors remain live while primary publication copies one stream at a
time. The later control phase instead has JSON tree/text/byte-copy costs.
The ledger compares those phase peaks, adds separately declared sink retention
and external caps, and retains unknowns when costs are missing. The native
writer is unchanged. [Engineering decision](../../../decisions/0399-stage18-exact-source-raw-capacity-candidate.md).

## Actual inputs and ledger scope

[Stand inputs](stand-inputs.json), [selection](source-selection.json),
[source bindings](source-bindings.json), [bounded body](probe-body.py),
[hash-bound launcher](probe-launcher.py) and [progress](stand-progress.log)
retain the metadata-only study. Each selected control is the largest within
one of18 contexts, authenticated against the D386 family/plan/publication/
validation graph and D394 census. Full physical/canonical hashes and epochs
match before/after read. Original schedule extents match the declared counts;
schedule payloads themselves are not freshly reread or independently reverified
by this study. Only metadata/report inputs return to the PC.

[Exact local reproducer](verify_memory.py) and [ledger output](memory-ledger.json)
recompute every candidate, six distinct shared-context mappings and36 source
extents. Historical shared mappings total376,791,040B, retained native source
vectors721,593,808B, and separately sealed source pages721,657,856B. Their
byte counts have different ownership and must not be silently conflated.

Under the old symbolic JSON allocation model, synchronous directory-sink
nonretention assumption and old requested external caps, the largest selected
native control-phase model is12,257,211,728B and collection model30,158,738,768B.
These are **historical model outputs, not measured RAM or verified upper
bounds**. The old64GiB native cap remains unchanged. The model still carries
its historical type-width/allocation assumptions; no actual ABI/allocator/RSS
certificate is inferred. External requested caps, sink behavior, OS file cache,
real cgroup/AS/locking readbacks and future publication/source staging require
separate qualification. Exact new layouts for these18 candidate records are
not recomputed here; only their raw-byte deltas are determined. Actual Stage18
source counts and horizons are still unavailable/unselected.

The process requested/verified only its own CPU2 affinity, with180s wall,
150/160 CPU-second and2GiB address-space caps. It wrote no stand data file.
The [post-study snapshot](post-study-stand-state.json) confirms original
operator/exit units inactive/successful with zero restarts. Originals and
failed research evidence remain retained on the stand.

## Software evidence

[Python development-mode tests](python-development-checks.log) check exact
wire extents with independently calculated length-prefix/padding, nonmutation
of original inputs, unchanged nonresource fields, candidate attempt bounds,
missing/invalid/over-ceiling inputs, zero warmup, mutually exclusive phase
peaks and unknown costs. The [missing-helper check](missing-memory-helper.log)
records the initial absent API. An [initial fixture arithmetic error](initial-fixture-error.log)
was corrected to include the actual nine regions, monitor and three guards.

The [new C++ cases](../../../../tests/calibration_mapped_pilot_capture_test.cpp)
exercise exact capacities in the real mapped software runtime across all five
packages, normal completion/drain and failed measurement. A pure native
prospective check sizes100million measurement events without allocating their
source/raw arrays, confirms exact run-ID wire widths and smaller monitor/total
mappings, and preserves schedule and persistent data sizes. Its durations/counts
are synthetic verification inputs, not research selections. Placement/locking/
clock fixture results support software verification only.

The [initial native guard failure](native-original-guard.log) shows why changing
only capacities is invalid. The [corrected focused cases](native-focused.log),
[all24 normal cases](native-all.log) and [all24 ASan/UBSan cases](native-asan-ubsan.log)
pass. [Normal build](native-build.log) and [sanitizer build](sanitizer-build.log)
record the exact current test integration. No native production code changes.
All nine [registered Stage18 suites](ctest.log) and
[format/protocol/schema/canonical checks](repository-checks.log) pass.
These software checks did not rerun any completed Stage17 experiment.

## Next prerequisites

Connect authenticated exact counts to the Stage18 native prospective sizing
adapter and recompute the complete writer/monitor/process budgets. Qualify
source staging, sink/allocator/OS limits and production admission; do not
replace the complete budget with the50% raw-byte saving. Then finish the finite
horizon/stability/repeated-block covariance design and measured pilot estimate.
No new scientific horizon/count or resource cap is selected. Stage17 remains
complete; Stage18 collection is unstarted. [Current plan](../../../STAGE18_PREPARATION_PLAN.md).

Changed/new Markdown links pass; [global](document-check.log) and
[baseline](document-baseline-check.log) logs retain17 pre-existing link errors
in eight unchanged historical files. [Evidence manifest](evidence-manifest.json)
pins this packet, implementation, tests and unchanged scientific sources.
