# D402: fixed eight-block Stage18 qualification-pilot design

Status: **PROPOSED — OWNER SCIENTIFIC DECISION REQUIRED; NOT ACTIVE**.
Proposed amendment: `AMEND-2.0.0-pre.3-STAGE18-QHCB8-v1`.
Approval would select this numerical/method contract for implementation and
software qualification. It would authorize no source generation, measurement,
operational-window start, storage release or confirmatory collection. Those
require separate, fully budgeted readiness/authority records. No current
selected-science configuration or immutable imported protocol is changed.

## Finite scope and fixed windows

Collect at most **eight complete temporal blocks,1440 captures**: all180
settings in each block. Each block has both90-capture hardware whole plots,
all five packages, both placements, three working sets and three fixed D389
loads. Pilot roles/seeds are disjoint from confirmation; these bootstrap
pilot observations cannot be reused as H3 training/validation or H1/H2 data.
Stage17 is not rerun. Eight is chosen to supply independent block variation
and four blocks per whole-plot order; it gives seven sample-covariance degrees
of freedom, **not a covariance accuracy/coverage guarantee**. Adequacy must
pass the diagnostics below and independent review; no four-block sufficiency
claim is inherited from the earlier storage illustration.

Use these single, fixed candidate windows in every pilot repetition and all10
package/hardware cases of the context. Values round D388's prior S180 linear
200000-effective-count projections upward to whole seconds. The projections
are exploratory planning inputs, not validated precision or zero-loss forecasts.
Fresh qualification decides whether these candidates can be frozen; failure
selects no larger window and authorizes no repeat/extension.

| Context | L025 seconds | L050 seconds | L075 seconds |
| --- | ---: | ---: | ---: |
| NEAR L2 |6 |200 |6 |
| NEAR LLC |8 |7 |200 |
| NEAR BEYOND_LLC |8 |5 |7 |
| FAR L2 |8 |171 |33 |
| FAR LLC |6 |7 |133 |
| FAR BEYOND_LLC |11 |200 |83 |

The exact proposal/configuration, original projection and predecessor hashes
are in [D402-QHCB8-v1](../../config/stage18/proposals/d402-qhcb8-v1.json).
All windows are fixed **before collection**. Passing contexts are not used to
drop failures or form an incomplete matrix. The fixed-time planned population
remains every scheduled measurement arrival, including accepted events whose
consumer action completes during normal drain. Do not apply Q16b's completed-
inside-window rate-counting rule to the latency cohort.

## Whole plots, warmup, recovery and phase scope

The first hardware states across blocks are `H0,H1,H1,H0,H1,H0,H0,H1`; the
second is its complement. Both orders occur four times and their block-index
sums are equal. Other within-plot orders use the separately frozen randomized
schedule/namespace procedure; they must preserve the complete matrix and
pairing. Fresh block seeds preserve within-context paired schedules, arena
and node data across all packages/states. Never reuse one block's seeds as an
independent repetition. Namespaces/sources must be authored and authenticated
only after the applicable precollection admissions.

Use exactly5s `PRE_FREEZE_BOOTSTRAP` warmup and60s recovery before each hardware
whole plot (two recovery periods per complete block). Preserve complete warmup
drain, logical reset, immutable arenas/mappings and start-barrier checks.
After all required pilot runs, apply the original rule
`W=ceil_tick(max(5s,10*h_max/rho_min))`, with `rho_min` the smallest actual
accepted measurement count divided by its fixed horizon. Every required
valid run contributes; runs are never concatenated or favorably filtered.
If this rule requires `W>5s`, the proposed pilot does not establish covariance
under the later warmup regime: report qualification unresolved, with no
additional pilot/recovery trial authorized by this proposal.

This proposal **explicitly clarifies and, where necessary, overrides D389's
phase scope**: strict zero loss is mandatory for the measurement cohort.
Warmup FULL observations stay retained and separately report their failed
warmup zero-loss flag; they do not alone invalidate post-reset measurement.
Any warmup correctness, drain, reset or integrity failure still stops the
family. No nonzero measurement-loss allowance is introduced. This phase
clarification is a scientific decision requiring approval, not an incidental
software default.

As a prospective recovery diagnostic, compute each package/context's coded
hardware log-ratio in each block. Compare the mean log-ratio of the four
blocks with each whole-plot order. Require the absolute difference to be at
most `ln(21/20)` in every package/context. This is a declared order-sensitivity
point diagnostic, not a simultaneous confidence interval or proof that
carryover is absent. A failure leaves recovery qualification unresolved;
there is no automatic longer-recovery rerun.

## Numerical and stability gates

Extend D346's exact inverse-ECDF ranks, strict tail indicator, fixed-N
correlation, exact ten-lag horizon and initial-positive-sequence conventions
prospectively to this pilot. Retain ties, undefined outcomes and exact fractions
for gates; never replace zero quantiles with an epsilon. Primary full-run
`N_eff>=200000` and strict measurement zero loss apply to every required run.
The secondary p99.99 threshold stays2000000 and may remain withheld without
substituting a different primary target.

Across all required full-run pilot series, define `ell=2*max(h)`. No required
undefined horizon is omitted. For `b=ceil(ell/2),ell,2*ell`, require `N>=20*b`.
Use the full-run p99.9 indicator `I_i=1[L_i>Q_full]`, `K=sum(I_i)` and every
consecutive overlapping b-event window's count `S_j`. Define the new diagnostic

`D_b = sum_j(N*S_j-b*K)^2 / ((N-b+1)*b*K*(N-K))`.

Require all three diagnostics positive/defined, and `max(D_b)/min(D_b)<=5/4`
in every required run. This is a prospective block-length sensitivity rule;
it **does not replace IPS effective count**, assert stationarity or provide
confidence coverage. The25% threshold is an explicit practical diagnostic
choice for review, not an existing theorem or normative source value.

For each same `b`, split the chronological accepted-event series at
`s=floor(N/(2*b))*b`. Compute exact p99.9 for the first s events, remaining
events and full series. Require all three quantiles positive/defined and their
largest/smallest ratio at most21/20, in every required run and all three block
lengths. This block-aligned split-window diagnostic tests sensitivity of the
run-level quantile without treating event windows as independent experimental
runs. It is not a bootstrap confidence interval or a general stability proof.
No extra effective-count claim is made for the diagnostic split quantiles.

## Repeated-block covariance and prospective sizing

Use only complete temporal blocks as the covariance/resampling units. Never
split one S180 trace, pool different settings or use event counts as independent
replications. Obtain the full eight-block estimate and all eight leave-one-
block-out seven-block estimates. Preserve H1's7-member, H2's20-member,
H3-training270-member and H3-validation540-member families separately.

For each subset/family use20000 complete-block bootstrap replicates with the
accepted `COMPLETE-BLOCK-PHILOX4X32-10-MAXT-ICDF95-v1` profile: exact inverse-
ECDF95% rank, existing Philox counter/draw/rejection algorithm and distinct
explicit seed words. The proposal JSON freezes36 full/leave-one-out family
keys, derived prospectively from its public versioned analysis-only label.
No workload seed derivation, main-study bootstrap freeze or validation access
is changed by these pilot-sizing seeds.

Let `s_j` be the standard error from the sample covariance of subset bootstrap
means and `n` its7/8 block count. Project `SE_j(r)=s_j*sqrt(n/r)`. Use separate
two-sided max-T critical values for H1/H2, no critical for H3 training's
standard-error criterion, and the full one-sided540-comparison critical for
H3 validation. Each family must also pass full/LOO sensitivity: its largest
prospective scale (critical times `max_j(s_j*sqrt(n))`, or that maximum without
a critical for training) may vary by at most a factor5/4 across the nine
subsets. Zero/undefined required standard errors or a failed sensitivity check
leave sizing unresolved; they do not authorize more pilot blocks.

Select each final prospective family count conservatively as the maximum
required over the nine subsets. Keep the original H1/H2 floors20 and separate
30-block go/no-go limits; H3 training floor12 and validation floor8, with no
inherited30 ceiling. Then `Rtotal=max(max(R_H1,R_H2),Rtrain+Rval)`. The practical
margin remains `ln(21/20)` and each existing precision target remains unchanged.
This sensitivity rule is an additional conservative diagnostic, not a
finite-sample covariance confidence guarantee. Independent treatment-blind
review and exact budget/admission must still approve the resulting counts.
No final repetition count is selected now.

## Access, stops, budget and approval boundary

Future pilot analysis must be treatment-blind under independently reviewed
roles, masking and access controls. The fixed program may compute the required
covariances/diagnostics but cannot release treatment effects or select H3
candidates to the operator. Pilot access does not open any training/validation
role; the original H3 chronology remains mandatory. Names, trust, restricted
accounts and enforcement must be qualified before launch, not inferred from
this proposed design or root access.

Stop on the first correctness/measurement failure or known measurement FULL/
primary effective-count failure; preserve all actual observations and failed
prefix evidence. End/global diagnostics can also leave an otherwise collected
pilot unresolved. No top-up, extension, replacement, source redraw, automatic
retry or default reduction in matrix is authorized. Missing required data
prevents a successful qualification; scientific FULL/low-count outcomes stay
valid, separately inestimable, not relabelled as measurement corruption.

The pilot has one prospective absolute7-day cap, covering qualification,
source preparation, collection, archival/analysis, restoration and exit.
Do not start/reset that window until a measured all-in estimate and exact
resource/custody/access plan pass. The cap is an operational ceiling, not an
ETA or permission to launch. Even warmup/measurement/recovery alone exceed
a day; source/cold/archive/analysis costs are additional. Stand-only raw
custody and new-stage working-copy release require their own explicit approved
scope; existing Stage17 permissions are not silently extended.

The [resource worksheet](../evidence/stage18/PILOT-D402-PROPOSAL-20261130-01/REPORT.md)
accounts for all eight pilot blocks plus a20-block confirmatory floor and
retains unqualified costs. Scientific adequacy chooses counts; a narrow storage
fit cannot establish it. If the whole campaign cannot fit qualified storage/
time, it remains infeasible/incomplete until a separately reviewed change;
no main count/horizon is reduced to rescue it. Genuine failure of these fixed
candidate windows may leave this research inconclusive.

Approval would permit implementing and software-qualifying this exact proposed
method. It would not activate the selected-science profile, generate scientific
sources, issue readiness or launch a run. AGENTS.md requires that a missing
scientific decision "requires a versioned protocol amendment"; this concrete
proposal supplies that decision for owner review before affected implementation.
