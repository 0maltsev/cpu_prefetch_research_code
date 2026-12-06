# D416 — Full-run tail numerics and complete-population stability binding

Date: 2026-11-30. Status: engineering implementation under accepted D402/D406.
No scientific criterion, event cohort, numerical convention or authority changes.

Keep D346's S180 entry, fixed sample ceiling and outputs unchanged. Add a separate
Stage18 exact tail entry under D402's bound approval, with an explicit declared
sample ceiling and the original analysis deadline. Preserve exact inverse-ECDF
ranks, strict indicators, fixed-N covariance, ten observed lags and IPS pairs.
Use D410's chronological digest domain so the later stability calculation can
bind the identical complete sequence. No floating-point ticks or epsilon repair.

Compute each inspected binary cross-count using an integer bitset intersection
and population count. Keep N independently of the bitset's significant length,
including trailing zeros. Use unchanged exact D346 boundary-centering arithmetic
and threshold comparison. Stop IPS at its first observed nonpositive complete
pair and the horizon at its first ten qualifying observed lags; continue until
both stops exist or every observed lag has been inspected. No lag cutoff, FFT,
unobserved padding or arbitrary convergence is introduced. Deadline exhaustion
raises an error, distinct from mathematical undefined/unresolved outcomes.

This avoids constructing every exceedance pair before knowing which lags are
needed. Worst-case lag work can still be quadratic in bitset words. Snapshot,
sort and bitset allocations are offline reference work; explicit sample and
metadata bounds establish neither whole-process memory nor elapsed-time admission.

Compile the complete required population from full D411 replay once. Bind each
run report to its declaration digest, execution ordinal, measurement identity,
source ordinal and fixed horizon. The caller supplies a ceiling within that
measurement source declaration. These are requested/declarative bindings, not
verification of accepted observations or actual source counts.

Require all 1,440 distinct measurement reports. Reject missing/extra/substituted
identities, wrong methods, malformed fractions, false authorities and inconsistent
count, variance, horizon endpoint, IPS or effective-count fields. Snapshot bounded
reports before retaining their digests. Numerical report validation does not
recompute their arithmetic from raw data or prove raw correctness.

Set the numerical candidate ell to twice the maximum primary full-run horizon
only if every required horizon is defined. Otherwise retain all undefined IDs
and return no candidate ell. Preserve low/undefined effective counts separately;
do not filter them out, redraw or extend. A complete numeric population is not
an empirically valid family or a selected scientific block length.

Keep the candidate's canonical bytes and per-run digests immutable. Later D410
stability work requires the candidate from the same compiled population and
the original bound run report, and compares the complete chronological digest,
count and full-run quantile. Use the unchanged D410 output and false authority
flags, with a separate outer numerical binding. Recheck the original deadline
after final validation; no partial result is issued on expiry.

Four strict schemas distinguish tail, bound run, population candidate and bound
stability output. Tests use only explicit synthetic integer sequences and
software declarations, including copied identical traces across settings solely
to exercise population membership. They support no empirical replication,
covariance, performance, hardware or qualification claim.

Raw reconciliation, actual source/cohort integrity, zero-loss gates, scientific
run validity, warmup/order diagnostics, full covariance/LOO sizing, restricted
analysis/access and whole runtime/resources remain separate work. Stage17 data
and all scientific approval bytes remain unchanged. No experiment is authorized.

[Evidence and remaining work](../evidence/stage18/TAIL-D416-20261130-01/REPORT.md).
