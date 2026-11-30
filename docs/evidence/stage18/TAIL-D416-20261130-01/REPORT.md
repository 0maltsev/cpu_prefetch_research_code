# D416 — Full-run tail numerics and complete-population stability

The separate Stage18 numerical path supports longer traces without changing
Stage17's sample limit. It binds all **1,440 required numerical run reports**
before computing a candidate event-block length and binds later D410 stability
work to the identical chronological trace. No research data, stand command or
measurement is involved. This completes a numerical integration step, not raw
family validation or empirical horizon qualification.

## Implementation and acceptance evidence

The [before record](before.json) identifies the missing seam at `43d34f1`; the
[initial failing test](before-tests.log) confirms that the new entry was absent.
[D416](../../../decisions/0416-stage18-full-run-tail-population-stability.md)
records the engineering decisions under the unchanged D402/D406 approval.

The [new module](../../../../tools/stage18_pilot_tail_v1.py) preserves D346's
exact inverse-ECDF ranks, strict tail indicators, fixed-N centering, ten-lag
horizon and initial-positive-sequence arithmetic. Integer bitset intersections
compute only inspected lag cross-counts. The original N remains independent of
bit length, so trailing zero indicators stay included. The horizon and IPS
stopping states remain independent; analysis ends only after both stop or all
observed lags are exhausted. There is no lag cutoff or unobserved padding.
Expiry raises an error rather than becoming a mathematical unresolved result.

The complete numerical population comes from full D411 declaration replay.
Each report binds its declaration, measurement identity, ordinal, source ordinal
and fixed duration. All 1,440 distinct reports are required. Undefined primary
horizons prevent selecting ell; low/undefined effective counts are retained in
separate lists. No favorable subset, run extension, replacement or new draw is
performed. These are declared numerical inputs, not authenticated raw data.

The candidate retains canonical bytes and immutable per-run digests. Later
stability analysis requires that candidate and its original numerical report,
then checks chronological digest, count and full-run quantile against unchanged
D410 output. The D410 digest domain is shared explicitly. Its original false
authority/qualification flags remain unchanged inside the separate binding.

## Verification

- [Final affected suites](final.log) pass **4/4**: new D416, D410 stability,
  D411 declarations and unchanged D346 numerics. [Exact command and exit](final-result.json).
- The new [suite](../../../../tests/test_stage18_pilot_tail_v1.py) has **27 cases**.
  It checks every binary sequence through length nine against a direct rational
  centered-product oracle, larger dense/sparse/clustered inputs against D346,
  63/64/65-bit boundaries, trailing zeros, opposite stopping orders, strict
  threshold equality, nine versus ten observed lags, ties, uint64 distinctions,
  exact primary/secondary effective-count gates and the complete population seam.
- [Python debug allocator/development mode](debug.log) passes all **27 cases**.
  [Command, environment and exit](debug-result.json). This is Python runtime
  checking, not an ASan/UBSan claim. No C++ or native worker code changed, so no
  new native sanitizer boundary was introduced.
- The earlier [47-check regression baseline](regression-before-review.log)
  passes all Stage18 checks plus existing S180 provenance, owned-source and D346
  suites in **282.84 seconds**. This ran before review repairs; the four affected
  suites above were rerun on the final source. The other checked implementations
  remained unchanged. [Baseline command](regression-before-review-result.json).
- [Repository checks](repository-checks.log) pass format, immutable protocol,
  schema fixtures and canonical fixtures, including **467 implementation schemas**.
  All four new schemas validate actual defined/undefined outputs and reject
  authority, type and extra-field mutations. [CTest registration](test-registry.json)
  preserves the four labels and a finite 300-second software-test timeout.

[Independent review](review.json) found pre-encoding scalar-budget gaps, impossible
IPS metadata, quantile/tail contradictions and final-construction deadline gaps.
The [pre-fix mutation run](review-before.log) demonstrates four failures; two other
mutations were already rejected. Repairs add aggregate key/scalar checks before
encoding, type-preserving snapshots, exact IPS numerator/range consistency,
coincident/terminal ECDF-rank and tail/maximum checks, and deadline checks after
population/candidate construction. Follow-up review tightened stop-pair range and
integer-lattice bounds and isolated the zero-exceedance/maximum regression.
The reviewer reports no outstanding findings in the focused review. The initial
[seven numerical cases](numerical-tests.log), [16 integration cases](integration-tests.log)
and [19 boundary cases](boundary-tests.log) remain retained as intermediate evidence.

## Reproduction, preserved work and remaining requirements

[Reproduction](reproduce_tail.py) emits the [complete software proof](tail-proof.json).
It uses one identical synthetic trace copied across all settings **only to test
membership**, never as independent empirical replications. It checks the complete
candidate, bound stability, one undefined required horizon and a real synthetic
**2,505,858-element** trace above the unchanged S180 limit of 2,505,857. An explicit
200,001-event periodic example inspects 11 observed lags and retains its exact
effective-count result. These are correctness examples, not performance results.
No source bank or research raw data is created or copied to this PC.

The [36 preserved bindings](source-bindings.json) verify the approved scientific
selection, Stage17 numerics, D410/D411 and D415 implementations against `43d34f1`.
Protocol snapshots and historical data remain unchanged. The global
[document checker](document-check.log) retains 17 pre-existing missing links in
eight unchanged historical documents; [scoped checks](document-scope.json) cover
every changed/new document link. The [manifest](evidence-manifest.json) binds
source, tests, schemas, commands and reports. Run
`python3 -B docs/evidence/stage18/TAIL-D416-20261130-01/verify_packet.py`
to check the packet without contacting the stand or generating observations.

The in-memory snapshot, sort and bitsets still require full process supervision
and resource qualification. Worst-case lag work can be quadratic in bitset words;
this implementation provides no long-window RSS bound or campaign ETA. Metadata
consistency checks do not recompute supplied run reports from authenticated raw
observations. Actual source/cohort integrity, reconciliation, zero loss and run
validity must be established by the later raw-analysis/controller path.

Next implement warmup/order diagnostics and covariance/LOO sizing, then complete
raw/custody/access integration, measured whole resource/runtime qualification,
release/readiness admission and separate launch authority. The fixed-window and
recovery floor remains 26h41m20s, not an all-in estimate. Stage18 is unlaunched;
Stage17 is not rerun and low-count/failed observations are not discarded.
