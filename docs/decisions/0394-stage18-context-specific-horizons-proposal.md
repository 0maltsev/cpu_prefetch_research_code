# D394: prospective matched-context measurement horizons

Status: **PROPOSED; OWNER DECISION REQUIRED; NOT ACTIVE**.
Proposed amendment ID:
`AMEND-2.0.0-pre.3-STAGE18-MATCHED-CONTEXT-HORIZONS-v1`.
Base: immutable `protocol/2.0.0-pre.3/` plus accepted D388/D389 amendments.
This proposal neither chooses numerical horizons nor authorizes measurements.

## Exact proposed change

For this explicitly amended study only, replace specification10.5's single
measurement horizon for the slowest valid pilot cell with18 prospectively
frozen measurement horizons, one for every `(placement,working_set,load)`
context. All10 package/hardware combinations in a context use the same horizon
in every applicable complete temporal block. Preserve all180 settings and the
original fixed descriptive offered rates; do not change a horizon by package,
hardware state, observed confirmatory results, capture completion or cell gate.

Before any confirmatory collection, a separately reviewed treatment-blind
horizon qualification must establish each context's fixed horizon using all10
required cases, the strict primary200000 effective-count gate, prospective
quantile-stability checks, event-block sensitivity and warmup/recovery rules.
The numerical selector, stability criteria, pilot design/counts, finite resource
caps and any supplemental-pilot authority must be separately frozen **before**
that qualification. Undefined/failed cases remain visible; no case is dropped
or topped up to make a context qualify. S180's conditional linear projections
are diagnostics and cannot be adopted as validated horizons by this amendment.

Matched packages/hardware within a context retain common schedule horizons and
paired seed families. All role/seed separation, complete temporal-block units,
7/20/270/540 sizing families, inverse-ECDF/D346 numerical compatibility review,
bootstrap/covariance/count freezes and access chronology remain mandatory.
The moving-event-block rule is unchanged; this proposal changes measurement
windows, not autocorrelation lag or bootstrap block length.

## Scientific interpretation that must change

All10 candidates/hardware states remain exposed to the same measurement
window within a context. H1/H3 compare those matched-window responses.
However, H2 compares contexts which can now have different measurement
windows. H2 is therefore a contrast of **context-specific finite-window
responses**, with duration included in the context regime. It cannot be
reported as isolating placement, working-set or load moderation at a common
measurement duration. The paper/results must disclose this qualification.
The finite-window targets for H1/H3 also follow the context-specific windows;
no identity with the original common-window target is asserted. No stationary
population or horizon-invariant treatment-effect claim follows merely from
passing effective-count gates. Any such stronger claim requires its own
prospective justification and approval.

D388's research-only margin `delta_star=ln(21/20)` remains unchanged.
Strict observed zero loss and primary/secondary effective-count requirements
remain unchanged. Valid FULL or low effective counts stay retained and block
affected inference; they do not authorize replacement, extension or retry.
No candidate, context, contrast or factor level is removed. Complete-block
replacement still applies only to genuine measurement/correctness invalidity.

## Resource evidence and limits

The [D393 worksheet](../evidence/stage18/NEXT-D393-20261129-01/REPORT.md)
compares unchanged-common and hypothetical matched-context cases using the
existing S180 projections and one retained capture's D392 compression ratio.
At20 confirmatory blocks, their archive analogies are about13.29TB and4.25TB,
respectively. These exclude the scientific adequacy of pilot counts and do
not establish actual compression, time or capacity feasibility. Four purely
illustrative extra pilot blocks raise the context case to about5.10TB before
workspace/scratch; the available space after illustrative reserves is only
about5.13TB. This narrow margin is not an admitted budget, and four pilot
blocks are **not selected or scientifically justified**. Additional required
pilot or confirmatory blocks may still make the study infeasible.

Approval would permit implementing/planning this exact amended horizon
architecture and the qualified finite-window interpretation. It would not
select a duration, pilot count, bootstrap convention, scientific tolerance,
final repetition count, storage/release policy or execution plan. It would not
authorize a pilot, clock/Q15 qualification, collection, restart, operational
window or deletion. The current selected-science configuration and all frozen
historical records remain unchanged until a separate accepted-amendment record
explicitly activates the approved scope. Stage17 remains complete.

Declining leaves the common-horizon contract intact. Further lossless storage
work or another explicit scientific/resource revision would be needed before
a feasible campaign could be admitted. No existing data is rerun automatically.
