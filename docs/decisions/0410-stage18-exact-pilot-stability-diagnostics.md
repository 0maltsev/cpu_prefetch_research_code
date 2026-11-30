# D410: exact approved D402 stability arithmetic

Status: ACCEPTED ENGINEERING IMPLEMENTATION under the owner's CPU-research
continuation and D402/D406 implementation approval. No new scientific choice,
threshold, window, cohort, seed, measurement or execution authority is introduced.
Keep Stage17 numerical code/caps, all imported protocol snapshots and every
approved selector/proposal/amendment byte unchanged.

## Exact arithmetic and caller boundary

Implement the accepted D402 event-block sensitivity and block-aligned split
quantile diagnostics in a separate offline numerical module. The caller must
independently establish reconciled raw correctness, original scheduled-arrival
latency cohort including normal drain, chronological accepted-event order and
the complete required1440-capture horizon population. The helper establishes
none of those facts and must not apply Q16b's completion-window rate filter.

The caller supplies `ell=2*max(h)` from that complete population, or `None` if
unresolved. Accept only an exact positive even integer within the explicit
serialization bound; an even integer is not proof of global aggregation. Never
derive ell from the one supplied run or omit required unresolved horizons.
Preserve all three HALF/BASE/DOUBLE rows when ell is unresolved.

For block lengths `ceil(ell/2),ell,2*ell`, report the exact `N>=20b` predicate.
Compute one full-run inverse-ECDF p99.9 with rank `ceil(999*N/1000)` and strict
indicator `1[L_i>Q_full]`. Enumerate every overlapping window in chronological
order with an integer rolling count, evaluating the accepted
`sum_j(N*S_j-b*K)^2 / ((N-b+1)*b*K*(N-K))` exactly. No floating-point conversion,
window subsampling, edge removal or split-specific tail indicator is permitted.

Retain defined zero dispersion, zero ticks, ties, zero tail variance, empty
windows and insufficient counts. Count insufficiency is a separate false
predicate and does not erase mathematically available diagnostics. The required
three-length dispersion ratio is defined only if every diagnostic is positive
and defined; compare it inclusively with5/4 using exact rational arithmetic.

For every length, split at `floor(N/(2*b))*b`, preserving the remaining events.
Use exact inverse-ECDF p99.9 for first, remaining and full series. Retain missing
or zero quantiles; never add an epsilon. Positive quantiles yield an exact
max/min ratio, compared inclusively with21/20. Positivity is false for any known
zero, unresolved if quantities are missing and none is known nonpositive.
Zero/missing minima leave the mathematical ratio unresolved.

Predicates use true/false/null; conjunction is false if a required predicate
is false, otherwise unresolved if any is missing. There is no overall pilot,
run-validity or readiness PASS/FAIL. These are the already approved diagnostic
conditions, not confidence intervals, stationarity proofs, event independence,
IPS effective counts or repeated-block covariance. Failure/undefinedness grants
no rerun, extension, filtering or additional observations.

## Approval, data representation and finite execution

Before calculations, authenticate the exact approved D402 selector and each
bound method contract/document, accepted amendment, owner acceptance, previous
science profile and preserved draft. Historical proposal-state flags stay
unchanged; acceptance selects their method only for software implementation.
Record selector/contract hashes explicitly. Corrupt or substituted bindings
raise an error rather than reverting to an older method.

Accept only explicitly bounded list/tuple or actual unsigned64 array storage;
reject booleans, floats, negative/overflow ticks and unbounded iterators. Snapshot
all supplied latencies without mutation or truncation and hash the chronological
uint64 sequence under a distinct versioned domain. Caller maximum count is an
engineering input requiring independent source verification, not a qualified
scientific count. No Stage17 ceiling is raised or inherited as a prospective
D402 qualification.

Use Python exact integers/Fraction. Serialize rational terms and potentially
large products as canonical decimal strings, preserving the JCS-I64 domain.
Input counts are bounded to2^63-1 and ell to the even range2..2^63-2, so double
length fits uint64. Reject out-of-API bounds; never treat rejection as scientific
failure or clip input. Check the caller's original deadline before/after sorting
and periodically during snapshots, indicators and all window calculations.
Deadline exhaustion returns no successful partial report.

This initial reference implementation materializes the bounded series and
sorts whole/split samples. It qualifies arithmetic only; process AS/CPU limits,
long-window performance, input allocation and production analysis integration
remain unqualified. No stand run or research-data read is needed for this slice.
A versioned JSON schema makes nullable results and all no-authority/no-validity
fields explicit. No native/measurement/concurrency code changes; native
sanitizers/codegen are not a new qualification requirement for pure Python math.

## Acceptance evidence

Require an independent centered-window variance oracle over all short binary
patterns and explicit public full-run examples; use an independent empirical
CDF oracle for split ranks. Check ties, non-divisible splits, uint64 distinctions,
20-block count boundaries, exact5/4 and21/20 equality and neighbouring values,
zero dispersion/quantiles/variance, unresolved ell, input/deadline rejection,
byte-exact approval tampering and canonical/schema roundtrips. Compare the
unchanged D346 suite and run the affected Stage18/protocol/schema checks.
Only synthetic software sequences may support this implementation proof.

[Evidence and remaining prerequisites](../evidence/stage18/STABILITY-D410-20261130-01/REPORT.md).
Global horizon qualification, IPS/zero-loss gates, eight-block covariance/LOO
sizing, prospective native/source/memory/control integration, access/trust,
custody, full budgets/readiness and separate execution authority remain required.
