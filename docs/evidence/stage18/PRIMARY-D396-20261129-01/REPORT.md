# D396 primary compression comparison and pilot-budget sensitivity

**PASSED in 86.776s on the stand.** Four retained original
primary archives,1834 blocks and2,222,380,392 canonical bytes are read once;
all four levels reconstruct every block and complete canonical hash exactly.
All original physical/canonical source hashes and epochs match. No raw/joined
file is written, historical data changed or new experiment started.

| Fixed level | Component-accounted container bytes | Reduction vs level3 | Observed single-core compression-call time |
| --- | --- | --- | --- |
| 3 | 126,654,248 | 0.00% | 4.107s |
| 5 | 121,909,331 | 3.75% | 6.933s |
| 7 | 116,397,481 | 8.10% | 12.406s |
| 9 | 115,060,649 | 9.15% | 16.967s |

Level7 is the lowest tested level crossing the earlier illustrative storage
threshold; level9 saves another1.15% relative to level7 but uses about36.8%
more compression-call time in this comparison. No production profile/default
is selected. Default level3 retains its original profile and known bitstream;
its whole-capture component size exactly matches D392's original durable
publication126,654,248bytes. Supported explicit candidates are3/5/7/9 only;
all other types/levels and mismatched-profile reads fail.

These byte counts add actual compressed payloads to the declared framing,
header and footer sizes. They are **not a new durable-container publication
proof**. The stand comparison uses the unchanged native inverse; local tests
exercise both native and independent Python reader paths and nondefault-profile
filesystem publication/reopening. Canonical observations, FULL/invalid bytes,
logical identities and scientific methods are unchanged. Compression is cold
work outside the measurement loop.

The [full comparison](stand-comparison.json), [summary](summary.json),
[body](probe-body.py), [exact source/image launcher](probe-launcher.py),
[source bindings](source-bindings.json) and [progress](stand-progress.log)
record source lineage and bounds. Original source family SHA256 is
`2676d398101652573a70265811c6ac869aeb6917272091246c8be2848e9b8b14`.
The native image remains
`06a35d983b3f86f9361b2ea5faca7c109a571697e4e2083139569c1c0d809be6`;
zstd1.5.7 is loaded from its exact sealed hash-bound image. Each block rotates
the starting profile; all profiles see every block. Timings are one engineering
observation, not repeated CPU-prefetch performance estimates or guarantees.
The process requested/verified only its own CPU2 affinity, with300s wall,
270/280 CPU-second and512MiB address-space caps. It started no qualification
worker or hardware/control change and transferred no raw payload to the PC.

## Refined conditional budget

[Exact reproducer](verify_budget.py) and [output](budget-sensitivity.json)
combine the whole-capture phase-specific observed ratios, D394's context/phase/
role census, its conditional duration projections and the D395 capacity snapshot.
The source-sharing cost analogy still uses historical representative source
sizes; only two contents have actual D395 software qualification. New wrappers,
full custody/index overhead, failed/replacement retention and future controls
are not fully budgeted. All horizons, pilot/final counts and numerical criteria
remain unset in the unchanged D394 planning profile.

For **20 illustrative confirmatory blocks plus4 illustrative extra pilot
blocks**, all180 settings per block, the archive sensitivity is:

| Level | Fixed old control sizes | Proportional control-growth sensitivity |
| --- | --- | --- |
|3 |5.534TB |5.657TB |
|5 |5.392TB |5.515TB |
|7 |5.097TB |5.219TB |
|9 |5.037TB |5.160TB |

Illustrative archive capacity is5.127TB after512GiB workspace,256GiB scratch
and16GiB reserve. Fixed controls leave only30.4GB at level7 or90.0GB at level9.
The proportional-control scenario leaves deficits of92.2GB and32.6GB,
respectively. That model scales old controls by `(5+context_seconds)/6`;
it is **not a measured forecast, guaranteed upper bound or a selected design**.
It shows why the fixed-control fit cannot establish campaign feasibility.
Neither four extra pilot blocks nor the20-block floor is selected/justified
as the actual scientific count. Disk space must not choose pilot adequacy.

The worksheet also retains a single-core, primary-compression-call-only cost
proxy. For the same24-block illustration it is about128.6h at level7 or176.2h
at level9 under its strong volume/cost assumptions. These are not whole-campaign
elapsed times or a proposed execution schedule. Actual cold concurrency, input
generation, decode/hash/publication, controls, source sharing, independent
analysis, qualification, drain/recovery and restoration remain unmeasured in
the new campaign. Do not turn the warmup/measurement-only78.6h illustration
or a compression-only proxy into a launch ETA.

## Control-layout prerequisite and verification

Read-only [source inspection](control-source-inspection.json) finds the native
[control publisher](../../../../src/runner/stage17_discovery_publication.cpp)
serializes page-address/status residency arrays. Larger allocated mappings may
therefore change control sizes; bytes need their own measured/bounded layout
budget. The existing [S180 validator](../../../../tools/stage17_s180_capture_validation_v1.py)
has a256MiB `MAX_CONTROL_BYTES` limit. No limit was silently raised. Future
large-layout control/reader compatibility must be qualified before launch.

The [initial missing-profile check](missing-profile.log) demonstrates the
missing API. All38 [development-mode custody/profile cases](python-development-checks.log)
pass, including each supported level, the original level3 known frame,
read-only public selection, wrong profiles/types and nondefault source custody.
All six [registered Stage18 suites](ctest.log) and
[format/protocol/schema/canonical checks](repository-checks.log) pass.
Only Python cold-storage code changes. The native image, timed worker,
scientific analysis, active scientific configuration and immutable snapshots
are unchanged. D391's native normal/ASan/UBSan evidence retains its original
scope; new Python behavior is checked with real libraries and Python development
mode. The global documentation checker retains17 historical link errors in
eight unchanged files; changed/new links are checked separately.

The [engineering decision](../../../decisions/0396-stage18-bounded-primary-compression-profiles.md)
and [storage-format documentation](../../../STAGE18_COLD_STORAGE_FORMAT.md)
record the new explicit profiles. No default, scientific count, bootstrap
convention, stability tolerance, operational window or storage-release authority
is inferred. The next necessary work is the actual control-layout/reader budget
and a prospectively reviewed horizon/stability/covariance-pilot design. Durable
candidate/profile admission, final precision counts, access/trust and measured
whole-campaign budget still precede separate execution authority. Stage17 stays
complete; Stage18 collection has not started. [Stage18 plan](../../../STAGE18_PREPARATION_PLAN.md).

The [final read-only stand snapshot](post-comparison-stand-state.json) confirms
the original operator/exit services inactive/successful with zero restarts.
The comparison added no stand data files. Changed/new document links pass;
[global](document-check.log) and [baseline](document-baseline-check.log) logs
retain17 pre-existing errors in eight unchanged historical files.
