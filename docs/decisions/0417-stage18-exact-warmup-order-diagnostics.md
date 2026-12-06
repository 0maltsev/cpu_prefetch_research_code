# D417 — Exact numerical warmup and hardware-order diagnostics

Date: 2026-11-30. Status: engineering implementation under accepted D402/D406.
No empirical qualification, method change, scientific freeze or execution authority.

D416 binds complete numerical run reports and the global primary correlation
horizon. Add a separate consumer of its live population/candidate and all 1,440
original report digests, with complete D411 replay. Check every required identity,
measurement duration, source ordinal, quantile and count through unchanged D416
validation before calculating diagnostics. Do not reuse a serialized candidate,
drop undefined horizons or substitute a different report with the same count.

For each same required member, use the exact rational declared accepted count
divided by its fixed measurement horizon; exclude drain time. Retain all ties for
the minimum rate and maximum horizon. Missing/invalid population evidence is an
input error; valid zero counts or undefined horizons leave warmup unresolved.
Low effective counts remain present, separately reported and never filtered.
Actual raw validity, FULL reconciliation and zero-loss proof remain outside this
numerical input boundary; no FULL value or successful gate is invented.

Calculate `max(5 seconds, 10*h_max/rho_min)` with exact fractions. The accepted
schedule integer unit is D411's logical picosecond, consistent with specification
section4.4 and the existing source format. Round upward to that unit; this is not
a hardware TSC period or a newly estimated physical clock frequency. Keep verified
TSC null and actual clock qualification false. Record the required tick count as
a decimal string even if it cannot fit the native uint64 domain. Never clamp it.
Equality to the five-second bootstrap is a numerical compatibility diagnostic;
a longer requirement remains unresolved for the proposed bootstrap regime and
authorizes no longer warmup, repeated pilot or run extension.

For every one of the 90 package/context combinations, pair both coded states
inside each of eight blocks. The approved whole-plot order supplies four blocks
in each group. Let `r_b=Q(H1,b)/Q(H0,b)` and
`G=product(r_b in H0-first group)/product(r_b in H1-first group)`.
The specified absolute difference of group mean log-ratios is `abs(log(G))/4`.
Its limit `ln(21/20)` is therefore exactly equivalent to
`(20/21)^4 <= G <= (21/20)^4`. Use this rational comparison without floating-point
logs, epsilon or an approximate boundary. Zero/empty quantiles remain undefined
with complete run lineage; all 90 diagnostic rows remain retained.

Keep products and coded effects internal. Output only diagnostic membership,
defined/undefined status and threshold booleans, plus warmup extrema/rates.
Release no treatment-effect estimate or H3 candidate. This software output
does not establish the independently reviewed restricted-analysis access required
for actual pilot data. Synthetic fixture disclosures grant no access authority.

Use D416's bounded type-preserving snapshots and pre-encoding scalar accounting.
Validate a separate strict output schema and recheck the original deadline and
candidate/population bindings before returning. Outputs continue to deny raw
validity, empirical horizon/recovery qualification, final warmup selection,
covariance estimation, independent scientific review and launch authority.

All examples use explicitly synthetic traces/declarations; copying one trace
across settings tests membership, not independent empirical replication. Stage17
results, D402 approval bytes, D410/D411/D416 and native worker code stay unchanged.
Covariance/LOO sizing, raw/custody/access integration, measured whole budgets and
release/readiness admission remain later work.

[Evidence and remaining work](../evidence/stage18/WARMUP-ORDER-D417-20261130-01/REPORT.md).
