# D417 — Exact warmup and hardware-order diagnostics

The approved numerical warmup/order calculations now consume the complete
**1,440-report D416 population** and retain all **90 package/context order
diagnostics**. All **11 new cases**, **five affected suites** and Python debug
allocator/development checks pass. No research data, source bank, stand command
or measurement is involved. No actual warmup or recovery qualification is issued.

## Implemented calculation and boundaries

The [before record](before.json) and [initial import failure](before-tests.log)
identify the missing consumer at `a854ff5`.
[D417](../../../decisions/0417-stage18-exact-warmup-order-diagnostics.md)
records the engineering decision under unchanged D402/D406 approval.

The [new module](../../../../tools/stage18_pilot_warmup_order_v1.py) replays the
entire D411 declaration, checks the same D416 population/candidate and validates
every original numerical report and digest. Missing, foreign, stale or substituted
reports cannot produce a diagnostic. Counts and quantiles remain declared
numerical inputs; they are not authenticated raw observations or source counts.

Warmup uses each same run's exact accepted count divided by its fixed measurement
horizon, excluding drain time. All tied extrema and their run identities remain
retained. Calculate `max(5 seconds,10*h_max/rho_min)` with fractions and round
upward to D411's accepted logical picosecond schedule unit. No TSC frequency is
estimated; verified TSC stays null. Keep oversized tick requirements as exact
decimal strings with a separate native uint64 representability flag. Zero counts
or any required undefined horizon leave the requirement unresolved. Low effective
counts remain included separately, and no calculated duration authorizes a rerun.

For each package/context, pair H0/H1 quantiles within each of eight blocks. The
approved groups are H0-first **001,004,006,007** and H1-first **002,003,005,008**.
Let G be the ratio of the two groups' products of coded-state quantile ratios.
The specified `abs(mean_group0(log_ratio)-mean_group1(log_ratio))<=ln(21/20)`
is exactly `(20/21)^4<=G<=(21/20)^4`. Fractions preserve equality and immediately
adjacent uint64 quantiles without rounded logarithms. Empty/zero quantiles retain
their identities and unresolved rows. Products and effects stay internal; output
contains membership, threshold booleans and unresolved lineage, with no treatment
effect estimate or H3 selection. Actual restricted-analysis access remains unverified.

## Fresh verification

- [Five affected suites](final.log): **5/5**, **92.64 seconds**, including new
  diagnostics, D416 tail/population, D410 stability, D411 declarations and the
  unchanged D346 numerical suite. [Command/environment/exit](final-result.json).
- [New tests](../../../../tests/test_stage18_pilot_warmup_order_v1.py): **11 cases**
  cover all membership/diagnostic rows, both approved groups, exact count/horizon
  rates and extrema ties, half-tick ceiling, uint64 overflow retention, equality
  and adjacent-integer order boundaries, direction/common-scale invariance,
  longer warmup, zero/empty quantiles, undefined horizons with positive quantiles,
  stale/foreign evidence, approval changes, final mutation and deadline expiry.
- [Python debug allocator/development mode](debug.log): **11/11**,
  **73.778 seconds** in unittest. [Environment and exit](debug-result.json).
  This is Python runtime checking, not ASan/UBSan. No C++ or native dispatch
  changed, so no new native sanitizer boundary is introduced.
- [Repository checks](repository-checks.log) pass formatting, immutable protocol
  integrity, schema fixtures and canonical fixtures, including **468 implementation
  schemas**. The [strict output schema](../../../../config/schemas/stage18-pilot-warmup-order-v1.schema.json)
  validates actual outputs and rejects authority, effect-release and extra-field
  mutations. [CTest registration](test-registry.json) preserves four labels and
  its finite 300-second software-test timeout.

The first [nine-case run](focused-tests.log) found an incorrect expected group
list in the test fixture. Production already derived the correct groups from the
approved contract. Correcting only the fixture and adding two binding/unresolved
cases gives [11 passing cases](corrected-tests.log) before the final combined run.
[Independent review](review.json) reports no material production findings and
confirms exact algebra, logical units, full membership and non-disclosure scope.

## Reproduction and remaining work

[Reproduction](reproduce_diagnostics.py) produces the
[software proof](diagnostics-proof.json) from identical synthetic traces copied
only to exercise membership, not independent empirical replications. It includes:

- Complete baseline: all 1,440 members, 90 defined order rows, numerical five-second
  bootstrap compatibility, and all 1,440 fixture low-count failures retained.
- Lower declared accepted rate: an exact **eight-second** requirement, numerical
  bootstrap incompatibility and one failed order diagnostic. No design adaptation.
- Zero and empty traces: unresolved warmup and retained order rows/lineage, without
  epsilon, imputation or a favorable subset.

These are numerical correctness examples, not research findings or a runtime
forecast. The [44 preserved bindings](source-bindings.json) verify approved
science, Stage17, D410/D411/D416, native sources/captures and the existing analysis
core against `a854ff5`. Stage17 and scientific bytes remain unchanged. The global
[document check](document-check.log) retains 17 pre-existing missing links in eight
unchanged historical files; [scoped checks](document-scope.json) cover all changed
documents. The [manifest](evidence-manifest.json) binds code, schemas, tests and
results. Run
`python3 -B docs/evidence/stage18/WARMUP-ORDER-D417-20261130-01/verify_packet.py`
to check those bindings without contacting the stand or generating observations.

Next implement the approved full-eight/leave-one-out covariance sizing with 36
fixed keys, 20,000 complete-block bootstrap replicates and separate 7/20/270/540
families. Existing H1/H2 contrast and bootstrap helpers are available; the pilot
path must preserve the complete H3 families without running H3 candidate selection
or opening validation access. D417 grants no covariance adequacy or precision count.

Raw/cohort reconciliation, zero-loss/run-validity gates, actual hardware/order
observations, restricted access, independent scientific review, empirical pilot
qualification and whole resource/runtime admission remain required. No warmup,
recovery, final horizon or confirmatory count is frozen. Stage18 remains unlaunched;
the fixed-window/recovery floor is still 26h41m20s and is not a total ETA.
