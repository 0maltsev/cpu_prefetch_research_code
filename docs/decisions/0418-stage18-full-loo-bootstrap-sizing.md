# D418 — Fixed full/LOO pilot-bootstrap sizing

Date: 2026-11-30. Status: engineering implementation under accepted D402/D406.
No experiment, scientific freeze, final count, validation access or H3 selection.

Add a separate cold native calculator and a Python consumer of the complete D416
numerical population. Keep the accepted Stage15 analysis, D346/D410/D411/D416,
native workers and scientific approval files unchanged. This is numerical
software qualification; supplied reports do not establish raw/run validity.

Revalidate all 1,440 run reports against the same D411 declaration and live D416
candidate. Check every original digest, and independently recompute candidate
horizon, ell, status, effective-count lists/gate and membership summaries. Hold
candidate bytes fixed through preparation and proof construction. No report may
replace a failed effective-count summary with PASS or select a favorable subset.

Serialize the complete eight-by-180 quantile matrix in the existing native
package/state/placement/working-set/load order, explicitly different from D411
execution order. The parent constructs this mapping from full declared identities.
The native entry fixes all eight block names, 36 keys, four family widths and
20,000 replicates. It independently verifies the accepted label/family/subset
SHA256 key derivation, first eight bytes as two little-endian uint32 words.
It checks declared bindings, not original approval files or raw provenance;
the bound Python parent authenticates the approval files and numerical inputs.

Reuse the unchanged public H1/H2 contrast builders and registered H3 pair lists:
7 H1, 20 H2, all 270 unordered H3-training differences and all 540 ordered
H3-validation differences. Use complete temporal blocks as resampling units.
For FULL8 and each of eight LOO7 subsets, preserve the accepted Philox stream,
continuous draw ordinal, uint64 rejection rule, within-vector shared selected
blocks and original-order accumulation of bootstrap means. No H1/H2 union,
independent column resampling, selected 54-member family or H3 selection occurs.

Use the existing binary64 log/contrast/mean and sample-variance conventions.
Bootstrap standard errors are square roots of the B-1 sample covariance diagonal.
The full common replicate vectors preserve joint dependence for max-T; the dense
off-diagonal covariance matrix need not be materialized. Two-sided maxima apply
separately to H1/H2, no critical applies to training, and the full ordered540
family uses the accepted one-sided maximum and inverse-ECDF95% rank. The existing
IEEE binary64 numerical convention is retained; this is not exact logarithm
arithmetic or an empirical covariance-accuracy guarantee.

An exactly constant original binary64 column has exact zero bootstrap variance.
Recognize that without epsilon so accumulation roundoff cannot manufacture a
positive standard error and a sufficient count. Retain all draws/replicates and
the unresolved required-zero-error outcome. Tiny nonconstant variation is not
clamped. Empty/zero quantiles prevent logarithms; retain all 36 unresolved rows
with zero evaluated replicates, without constructing a replacement observation.

Project each standard error as `s_j*sqrt(subset_n/r)`, applying its family critical
where required. Binary-search the smallest integer count meeting the original
forward width inequality `<=ln(21/20)/2`, with floors20/20/12/8. Check its immediate
predecessor rather than trusting a rounded square/ceiling. Retain unrepresentable
count outcomes. H1/H2 each keep the30 go/no-go limit; H3 inherits no30 ceiling.

Compare the nine prospective family scales, critical times maximum SE times
sqrt(subset_n), with exact factor5/4 sensitivity. Decode normalized binary64
significands/exponents and compare scaled uint64 significands, so rounded division
cannot turn an adjacent failing ratio into equality. The serialized quotient is
only a binary64 display value; the parent checks the exact Fraction ratio of the
decoded scales. No statistical tolerance or changed threshold is introduced.

Take each family's componentwise worst count over all nine valid subsets.
Failed sensitivity, required zero/undefined errors, unsupported count domains or
H1/H2 counts above30 leave common-pool sizing unresolved. Do not reuse only valid
subsets. Otherwise calculate the numerical candidate
`Rtotal=max(max(R_H1,R_H2),Rtrain+Rval)` and `180*Rtotal`, checking integer overflow.
All counts remain provisional and grant neither empirical adequacy nor selection.

Encode computed floating metrics as exact 16-digit IEEE754 binary64 bit strings,
preserving every bit without introducing JSON floats into strict integer controls.
The parent checks schemas, fixed membership/keys/B, error/critical dimensions,
finite metrics, exact sensitivity, forward count minimality, maxima and totals.
An unexplained unresolved count is rejected as an inconsistent report.

Retain only one B-by-family-width bootstrap working matrix at a time; maximum
payload is86,400,000 bytes. Return summaries/errors rather than copying that
working matrix through Result. This is a payload bound, not whole-process RSS,
scratch, disk, descendant supervision or operational-time admission. The separate
CLI has bounded regular metadata, nesting/output and original monotonic deadline
checks and cannot dispatch workers. The parent uses the existing pinned image,
sealed input, bounded-pipe and timeout/reaping implementation.

Original means, bootstrap estimates and treatment-effect estimates stay internal;
output contains variability/precision diagnostics and no H3 candidates. Actual
restricted access and independent scientific review remain unverified. Synthetic
trace scaling tests only software: copied indicators/settings are not independent
empirical repetitions and cannot qualify the proposed study.

Raw/cohort correctness, actual fixed-window pilot data and all empirical gates,
new-stage custody/access, whole resource/runtime budgets, release/readiness and
separate execution authority remain mandatory. No Stage17 rerun, source generation,
operational window or research measurement is introduced.

[Evidence and remaining work](../evidence/stage18/SIZING-D418-20261130-01/REPORT.md).
