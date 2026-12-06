# D389 proposal: fixed descriptive loads and observed zero-loss gates

Status: **PROPOSED — owner scientific decision required; not active.**
Proposed amendment:
`AMEND-2.0.0-pre.3-STAGE18-FIXED-LOAD-OBSERVED-LOSS-v1`.

## Problem verified before further collection

The accepted D035 service estimator requires at least59 independent results
in each of60 cells. Approved descriptive Q16b has two per cell; it establishes
an observed minimum, not the old95/95 tolerance guarantee. D036 separately
requires a95% lower probability that the whole confirmatory matrix has no
FULL events. Descriptive Q16c does not establish that probability.

D036's accepted bound cannot clear with a modest additional probe even in an
optimistic all-zero example. For equal-weight probes with no FULL,
`p_U=min(1,sqrt(ln(18000)/(2*n)))`. At the minimum20 confirmatory blocks and
only one hypothetical scheduled event per capture, the matrix has3600 events.
With59 probes per cell, `p_U` is approximately0.288158 and the global lower
bound is zero. Equal counts need at least25,396,745,280 independent all-zero
probes per cell even in that optimistic one-event example. Real latency
captures have much greater exposure. This is a design feasibility finding,
not evidence of stand malfunction or an excuse to repeat completed work.

The [entry report](../evidence/stage18/ENTRY-D388-20261129-01/REPORT.md)
reproduces the result using the unchanged accepted outward arithmetic and a
separate high-precision formula. No research measurements were taken.

## Exact proposed replacement for the new Stage18 study only

1. Freeze a new load-reference method
   `STAGE18-DESCRIPTIVE-FIXED-Q16B-RATES-v1`, bound to the admitted original
   descriptive EXT007 and software/platform compatibility evidence. Its
   reference is the observed minimum1670571 events/s. It is **not** a qualified
   sustainable-capacity bound or the old statistical `mu_ref`.
2. Keep the existing global scale1 and exact offered rates
   `L025=1670571/4`, `L050=1670571/2`, `L075=5011713/4` events/s across all180
   settings. Interpret these as nominal fractions of the descriptive reference,
   not known fractions of true service capacity. Do not pick a favorable lower
   rate after seeing FULL or performance outcomes. No calibration is repeated.
3. Replace only the precollection D03695%-whole-matrix-zero-loss admission
   requirement with an explicit observed-risk acceptance record. It must bind
   the retained calibration/pilot FULL findings, complete prospective exposure
   and resource budget, and state that no prior whole-matrix probability
   guarantee has been established. D036 remains unchanged for unamended studies.
4. Retain the existing **strict observed `N_full=0` estimability gate** for every
   required cell. Any correctly reconciled FULL remains valid retained data
   but blocks dependent confirmatory claims. No nonzero-loss allowance,
   favorable-cell deletion, replacement, retry, rate adjustment or top-up follows.
   A complete campaign may therefore end with affected hypotheses unresolved.

This changes the load qualification claim and precollection feasibility
requirement. It does not prove that these rates will be loss-free or that H3
can pass. The paper and new study records must state the new load-reference
method, the absent global guarantee and the retained scientific limitations.
All historical calibrations and signed results keep their original scope.

## Conditions that remain mandatory

D388's approved research margin; all180 settings and registered contrasts;
prospective common applicable horizon and stability diagnostics; primary
`N_eff>=200000`; legitimate repeated-block covariance and final precision
counts; bootstrap/seeds/roles; complete-block access/replacement rules;
validated empirical software; independent trust/sealing; measured full runtime,
durable storage budget, qualification/admission and execution authority remain.
No final horizon or count is supplied by this proposal. The current storage
forecast is conditional, not a capacity proof. Do not launch an unaffordable
plan or describe a longer horizon as validated from linear extrapolation.

Approval permits implementing this separately versioned scientific handoff;
it grants no experiment, qualification, retry, new deadline, data deletion or
immediate Stage18 execution. Stand-only lossless custody remains a planning
requirement, with its exact Stage18 budget and authority still to be bound.
If this amendment is declined, retain the old guarantees and report the
present design infeasible/unresolved under the available evidence and budget.
