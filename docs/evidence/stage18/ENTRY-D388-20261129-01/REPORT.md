# Stage18 entry: approved margin and feasibility findings

Stage18 preparation is active. Stage17's signed scoped completion remains
final; no measurement or qualification has been restarted. The owner approved
the exact D388 factor1.05 research criterion. The
[acceptance](owner-acceptance.json),
[explicit amendment](../../../protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-RESEARCH-MARGIN-v1.md)
and [selected profile](../../../../config/stage18/research-margin-d388-v1.json)
record `delta_star=ln(21/20)`, no application budget/claim and a pending final
treatment-blind freeze. This is not an issued Stage18 readiness or authority.

The owner subsequently approved the exact D389 load/feasibility contract.
Its [acceptance](d389-owner-acceptance.json),
[explicit amendment](../../../protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-FIXED-LOAD-OBSERVED-LOSS-v1.md)
and [combined selected profile](../../../../config/stage18/selected-science-d388-d389-v1.json)
preserve the original descriptive rates and strict observed gates. Final
observed-risk/exposure and other freeze records remain pending. Neither
approval authorizes measurements.

## Actual stand observation

At00:54:43Moscow on29 November2026, the
[read-only observation](stand-state.json) found the unchanged boot,
5969067364352bytes free on the evidence filesystem and approximately265.9GB
total RAM. Operator12 and independent exit12 were both inactive/dead, with
success, exit0 and zero restarts. No controls or research payloads were read
or changed. Filesystem free space is not available archive quota; locked
programme accounting, workspace and scratch must be budgeted separately.

## The existing matrix feasibility requirement needs a decision

The unmodified D036 estimator gives an all-zero, equal-weight probe upper
bound `p_U=min(1,sqrt(ln(18000)/(2*n)))`. Use the most optimistic mathematical
positive exposure:20 blocks,180 cells and only one scheduled arrival in each
confirmatory capture. That is3600 future arrivals, not a real proposed plan.

With59 independent all-zero probes per cell, the original evaluator gives
`p_U=0.2881578992302643...` and whole-matrix probability lower bound **0**.
To reach0.95 in this optimistic equal-count example requires at least
**25,396,745,280 independent all-zero probes per cell**. Actual latency runs
contain many more arrivals. Unequal offered counts do not improve the
equal-weight minimum `sum(w^2)>=1/n`. A few additional calibration repetitions
cannot repair this statistical-design obstacle.

The [reproduction script](verify_planning_bounds.py) uses the existing public
`evaluate_matrix`/`p_upper` APIs with explicitly synthetic fixtures and checks
the required-count boundary using the original D038 outward arithmetic. A
separate direct formula at80/160 decimal digits agrees. These synthetic
mathematical inputs are **not stand calibration evidence or a new probe**.
The [machine diagnostic](planning-diagnostic.json) records all assumptions.
All11 existing calibration-arithmetic tests pass; see
[test output](calibration-arithmetic-tests.log).

Q16b's120 existing reports provide two runs per60 cells, rather than D035's
required59 for its95/95 tolerance claim. Q16c's180 reports remain descriptive
and platform-stratified. Do not convert either to a statistical freeze or
repeat them automatically. The
[D389 proposal](../../../decisions/0389-stage18-descriptive-load-and-observed-zero-loss-proposal.md)
selects the original descriptive rates explicitly and removes
only the impractical precollection whole-matrix probability guarantee. It
retains strict observed zero loss, all180 settings and effective-count gates.
**D389 was separately owner-approved; it does not establish a complete freeze.**

## Conditional resource worksheet, not an experiment budget

The original180-capture pilot binds44192728025 archive bytes. The following
analogy assumes20 blocks/3600 captures, five seconds of warmup, and unchanged
archive bytes per measurement/warmup second. The measured pilot has one second
of measurement and five seconds of warmup. Formula:
`archive_bytes=44192728025*20*(5+measurement_seconds)/6`.

| Hypothetical measurement window | Measurement +5s warmup only | Archive analogy |
| --- | --- | --- |
| 1 second |6 hours |0.884TB |
| 10 seconds |15 hours |2.210TB |
| 60 seconds |65 hours |9.575TB |
| 200 seconds |205 hours |30.198TB |

All durations exclude setup, source generation, qualification, drain,
recovery, archive verification, analysis and restoration. These are not
all-inclusive ETAs or selected horizons. Compression/resource behavior may
change, final counts may exceed3600, and future warmup may exceed5s. There is
no compression guarantee or capacity proof. The pilot's longest linear
effective-count projection is199.760485695s; using it uniformly would have a
30.163TB analogy against5.969TB free. Do not launch that plan on this evidence.
At1s the retained pilot's effective-count gates failed in every setting.

The [original plan's factor mapping](pilot-contexts.json), read only after
checking its exact family SHA256, also permits a diagnostic across18 contexts
(placement, working set, load), each containing all10 package/hardware cases.
The mean of each context's largest conditional duration is60.511485878s.
Even this hypothetical grouping has a9.650TB archive analogy under the uniform
bytes-per-window-second assumption. This is not an authorized alternative
design, stability proof, chosen horizon or reliable compression forecast.

Next: establish prospective horizon/stability and repeated-block covariance,
final counts,
an affordable measured budget, empirical runner/analysis integration and
independent trust/access authority. No new operational window has begun.
Only metadata/reports are on the PC; original raw and joined data stay on the
stand. StageB/C remain excluded.

Verification: the accepted-calibration arithmetic suite passes all11 tests;
the standalone synthetic proof and both precision boundary checks pass in
Python development mode. Existing protocol/schema-fixture/canonical/format
checks pass. No native or production admission code was changed. The global
documentation check retains17 pre-existing link errors in eight untouched
historical documents; changed/new document links are checked separately.
The owner selected the shortest feasible multi-day campaign using existing
storage; see [planning preference](budget-planning-preference.json). The old
Stage17 limits remain historical, and no exact Stage18 operational budget or
window has been frozen. A measured total estimate is required before launch.
