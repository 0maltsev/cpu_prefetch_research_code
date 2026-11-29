# D402 prospective pilot method and resource review

Status: **PROPOSED; NOT ACTIVE; NO LAUNCH AUTHORITY**. A complete numerical
[method proposal](../../../decisions/0402-stage18-eight-block-pilot-design-proposal.md),
[machine-readable contract](../../../../config/stage18/proposals/d402-qhcb8-v1.json)
and [versioned draft amendment](../../../protocol-amendments/proposals/AMEND-2.0.0-pre.3-STAGE18-QHCB8-v1.md)
are prepared for owner review. [Content bindings](proposal-bindings.json) freeze
exact draft bytes for that review. Current selected-science metadata remains
unchanged, with its scientific durations/counts unfrozen.

The proposal retains all180 settings, eight independent complete pilot blocks
(1440 captures), fixed5–200s context candidate windows,5s bootstrap warmup,
60s whole-plot recovery and one prospective7-day operational cap. It adds
explicit block-length/split-quantile/order diagnostics, complete-block
covariance/leave-one-block-out sensitivity and20000 pilot-sizing bootstrap
replicates, preserving separate7/20/270/540 families and all final-count rules.
Eight is not an adequacy guarantee: failed stability, covariance, review,
budget or integrity gates leave qualification unresolved without top-up/retry.
Pilot data cannot become confirmatory training/validation data.

One explicit scientific clarification needs approval: strict zero loss remains
mandatory for measurement. Warmup losses would be separately retained/reported,
with full drain/reset integrity required before measurement. The proposal
makes this phase scope visible rather than silently changing a validator.
All other scientific choices, limitations, diagnostics and access conditions
are specified in the linked method. Approval would permit implementation and
software qualification only; no actual source/run/window/custody release follows.

## Exact conditional budget

[Reproducer](verify_budget.py), [output](budget.json) and
[stand capacity snapshot](capacity-snapshot.json) bind existing observations.
The helper checks all18 proposed windows against rounded D388 projections,
complete coverage, eight balanced whole-plot orders and36 unique explicit
bootstrap keys. Nine independent synthetic variance examples verify the new
overlapping-window diagnostic's written algebra; they do not establish its
scientific adequacy or activate its implementation.

The new [D401 comparison](../CONTEXT-CODEC-D401-20261130-01/REPORT.md) supplies
complete measured size/call costs for each context × phase × worker at7/9.
Old source counts and run-ID wire widths are scaled linearly to the proposed
windows; **all offered events are budgeted as accepted**. The source-sharing
cost uses42 old representative contents and the control-growth sensitivity
uses old physical controls scaled by `(5+context_seconds)/6`; neither is a
future upper bound. No extra memory saving is silently credited as archive
saving. The worksheet retains10%/25% primary-cost inflation and20/30/40 main-
block scenarios, with no claim these are the final scientific counts.

| Conditional base scenario | Level7 | Level9 |
| --- | ---: | ---: |
| Eight pilot blocks alone |1.922TB |1.878TB |
| Eight pilot +20 main blocks |6.727TB |6.574TB |
| Available after512GiB workspace,256GiB scratch,16GiB reserve |5.127TB |5.127TB |
| Deficit for8+20 |1.600TB |1.447TB |

The illustrative archive allowance is the smaller of a6TB archive quota and
observed free space less reserves. It is a planning assumption, **not an
extension of Stage17 custody authority to Stage18**. Earlier originals and
failed evidence stay retained. Missing wrappers, custody/index, filesystem
charges and future entropy can worsen the forecast. Four earlier illustrative
extra blocks are not reused as a scientifically justified pilot count.

Warmup/measurement alone require11890seconds per complete block. With two
60s recovery intervals per block, the proposed pilot's **unavoidable
windows/recovery component is26.689hours**. This is not its ETA. Single-core
primary-compression-call proxies add49.79h at7 or67.19h at9 for the pilot,
excluding all other work. At8+20, those call-only proxies are174.28h and235.16h,
respectively, in addition to93.411h of windows/recovery. No concurrency gain
is inferred or admitted.

The old D392 full durable/reopened custody proof took493.788s for2.222GB of
primary bytes plus its joined reconstruction checks. A deliberately explicit
linear full-proof cost analogy gives about71 serial days for the pilot's
27.61TB canonical primary volume. That proof includes extra independent/
reopened joined checks and is **not a recurring production-lifecycle estimate,
necessary lower bound or a whole-pilot ETA**. It exposes how far a call-only
estimate can miss custody/reconstruction costs. The actual production lifecycle,
concurrency, analysis/control costs and exact full time budget still require
qualification. No qualified all-in estimate has been established for the proposed7-day
cap; a cap alone never permits launch.

## Decision and next work

The numerical contract is ready for scientific review; it is not an affordable
execution plan. Further lossless archive/lifecycle work or a separately reviewed
resource/scientific change is required before launching this whole campaign.
Potential cold predictors may remove redundant source-defined fields while
retaining observed residuals, but no new codec, data deletion, loss allowance
or such size saving is selected/proved here. Do not promise this gap is solved.

D402 approval would resolve the proposed numerical choices for implementation/
software qualification. Independent treatment-blind trust/access, a distinct
Stage18 empirical/native input contract, new-stage custody, exact source
budgets, production release/readiness and measured whole-campaign costs still
precede separate execution authority. Genuine FULL or low effective count is
retained and never repaired by changing data or rerunning for a pass.

[Current Stage18 plan](../../../STAGE18_PREPARATION_PLAN.md). Stage17 is complete;
no Stage18 scientific run or source generation has started. Changed/new links
pass; [global](document-check.log) and [baseline](document-baseline-check.log)
checks retain17 historical link failures in eight unchanged files.
[Evidence hashes](evidence-manifest.json) bind the exact proposal/worksheet.
