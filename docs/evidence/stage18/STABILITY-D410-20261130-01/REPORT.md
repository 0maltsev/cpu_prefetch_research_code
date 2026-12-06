# D410: approved D402 exact stability diagnostics

The new offline numerical module implements D402's approved block-length and
split-quantile diagnostics. **17 targeted cases, all24 Stage18 suites and the
unchanged D346 numerical suite pass.** Six synthetic example reports reproduce
byte for byte and validate against a new strict schema. No stand command,
research-data read, source generation or experiment occurs in this slice.

## Implemented arithmetic

The [module](../../../../tools/stage18_pilot_stability_v1.py) authenticates the
exact approved D402 selector and all six bound method/acceptance/predecessor
records. The historical proposal stays proposed in its own bytes; D406's
accepted selector supplies implementation authority. Scientific method/config,
Stage17 code/caps, original evidence and imported protocol snapshots are unchanged.

For caller-supplied global `ell`, compute all three lengths
`ceil(ell/2),ell,2*ell`. Report `N>=20b` independently from mathematical
availability. The full-run inverse-ECDF p99.9 uses exact rank `ceil(999*N/1000)`;
the strict full-run indicator is computed once and retains chronological order.
An integer rolling sum covers every overlapping window and evaluates the exact
accepted `D_b` expression. All three positive/defined diagnostics contribute to
the exact max/min ratio and inclusive5/4 comparison; none is dropped.

For every length, split at `floor(N/(2*b))*b`, preserving the entire remainder.
Compute first/remaining/full inverse-ECDF p99.9, retain zero/missing values, and
compare their exact max/min ratio inclusively with21/20 only when all are
positive and defined. There is no interpolation, epsilon, floating-point tick
conversion, window subsampling or manufactured independence/effective count.
Exact fractions and large intermediate products use canonical decimal strings.

Invalid types, exceeded caller bounds or expired deadlines raise an error.
Scientific undefinedness produces nullable results. Defined zero dispersion
stays zero with false positivity; zero quantiles stay zero. Count insufficiency
does not erase computable diagnostics. With unresolved ell, all three rows
remain and length-dependent calculations stay unresolved; a known-zero full
quantile still makes the positivity predicate false. Separate predicate
conjunctions preserve false before unresolved values. There is **no overall
pilot/run-validity/readiness PASS/FAIL field**.

The caller must independently establish the correct scheduled-arrival cohort,
normal drain, reconciled accepted-event chronology and complete required1440-run
horizon population. This helper does not derive ell from one run or verify a
supplied even integer against that population. All provenance, global selection,
IPS, covariance, long-window-resource and authority flags remain false.
[Engineering decision](../../../decisions/0410-stage18-exact-pilot-stability-diagnostics.md).

## Verification evidence

The [tests](../../../../tests/test_stage18_pilot_stability_v1.py) establish:

- Every binary series through length7, at every window length through `N+1`,
  agrees with an independent exact centered-window-mean variance oracle.
- Public shuffled series with1001,1371,2001 and4097 events agree with explicit
  overlapping windows and an independent empirical-CDF quantile oracle. Odd
  counts retain the correct block-aligned split and full remainder.
- Rank999/1000/1001 and tied thresholds retain strict exceedances. Exact
  ratios at/below/above5/4 and21/20 use rational arithmetic, including one tick
  above the split limit at magnitudes where floating-point values would merge.
- Maximum uint64 ticks remain distinct. Defined zero dispersion, zero quantiles,
  empty/tied series, insufficient counts, unresolved ell and empty splits retain
  their distinct values and predicates without favorable filtering.
- Lists, tuples and actual unsigned64 arrays give identical snapshots and
  chronological digests. Invalid/lossy types, unbounded iterators, invalid ell,
  count overflow/truncation and expired budgets are rejected. Deadline failure
  inside a window calculation leaves input untouched and returns no result.
- Exact selector and all six reference bindings reject byte tampering. The
  old Stage17 sample ceiling is unchanged; accepting a larger caller-declared
  bound establishes no new source/horizon/resource qualification.
- The [new Draft2020-12 schema](../../../../config/schemas/stage18-pilot-stability-v1.schema.json)
  validates defined/zero/unresolved reports, fixes thresholds/method bindings,
  preserves all three rows, and rejects authority changes, zero rational
  denominators, row omission/reordering and unexpected fields.

[Final targeted output](python-stability-reviewed.log),
[all24 Stage18 suites](stage18-regression.log), [unchanged D346](d346-regression.log),
[format/protocol/schema-fixture/canonical checks](repository-checks.log).
This is pure Python numerical work; native/measurement/concurrency sources are
unchanged. Native sanitizers/codegen are not newly exercised or claimed here.

The [missing-feature reproduction](missing-feature.log) confirms the module did
not exist before implementation. The [first test output](python-stability.log)
retains one fixture error: its wrapper called `len()` on an iterator before the
API could reject it. The corrected wrapper supplies an explicit bound and tests
actual API refusal; [corrected output](python-stability-corrected.log) passes.
[Schema-stage output](python-stability-schema.log) records the intermediate16
cases. The final17 include the reviewed unresolved-ell/known-zero regression.
[Independent review record](review.log) reports no remaining concrete arithmetic,
bounds, deadline-success or selector-binding defect in its checked scope.

## Reproducible examples and limits

[Six deterministic examples](synthetic-examples.json) and their
[reproducer](reproduce_examples.py) demonstrate the exact split limit, one tick
above it, defined zero dispersion, unresolved ell with a known zero, insufficient
counts and an empty series. They are explicitly synthetic software evidence.
A case satisfying one condition may fail others; none represents an overall
passing pilot, stationarity proof or empirical performance claim.

The implementation snapshots the bounded series and sorts full/split samples.
It has no implicit Stage17 sample ceiling and makes no scalability promise for
D402's prospective5–200s windows. Real long-window AS/CPU/scratch budgets and
production input integration still need qualification. The original deadline
is checked around sorting and periodically in snapshots, indicators and windows;
an owning supervisor must enforce hard process limits.

Next: implement the prospective multi-block source/native input contract and
full-run/global-horizon analysis integration, then eight-block covariance/LOO
sizing. Zero-loss/effective-count gates, scientific validity, independent access/
trust, custody, complete campaign budgets and separate execution readiness
remain mandatory. D402 is already approved for implementation; no new owner
scientific decision is requested. Stage17 remains complete and is not rerun.

[Source and approval bindings](source-bindings.json), [verification](verification.log)
and [evidence hashes](evidence-manifest.json). [Global documentation output](document-check.log)
and [baseline comparison](document-baseline-check.log) retain existing historical
link defects separately; changed/new Markdown links pass.
