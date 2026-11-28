# Stage18 preparation from the completed descriptive pilot

As of29 November2026, Stage17 is **scoped operationally complete**. Stage18
confirmatory execution remains **PROHIBITED** pending scientific freezes and
separate authority. This plan introduces no new experiment or rerun. The
[D387 audit](evidence/stage18/PILOT-PREPARATION-D387-20261129-01/REPORT.md)
uses the existing signed D386 results; original data remains on the stand.

| Step | Work and completion evidence | Current status |
| --- | --- | --- |
| 1 | Preserve the180 captures,1440 verified originals, final restoration and signed exit. | DONE: [Stage17 completion](evidence/stage17/PILOT-D386-COMPLETE-20261129-01/REPORT.md). |
| 2 | Check the current paper and repository decisions for an application budget/approved practical margin; audit all180 numerical summaries against the signed source graph. | DONE: budget none found, margin unresolved;180 defined effective counts all FAIL, one measurement zero-loss failure retained. |
| 3 | Resolve the scientific practical margin without treatment effects. Under the present protocol this needs an application budget and treatment-blind engineering review. If no application exists, propose and approve a versioned amendment defining the research objective and its precision criterion first. | BLOCKED: no application requirement or approved replacement objective. The paper's5% sensitivity value is not a default. |
| 4 | Establish a prospective measurement horizon, quantile stability, half/double event-block sensitivity, warmup and recovery; obtain legitimate repeated-block covariance for prospective sizing. Any additional pilot must have an approved finite design and measured budget before launch. | PENDING: candidate2500-event block length only; S180 has one observation per setting, no repeated-block covariance. No additional collection authorized by this plan. |
| 5 | Freeze the full matrix and compute separate H1/H2 and H3 precision/counts using the chosen margin and blinded covariance. Freeze bootstrap settings, disjoint roles/seeds, replacement policy and a full stand/storage/time budget. | BLOCKED by steps3–4.20blocks/3600captures per platform is a protocol minimum, not a selected run count or runtime estimate. |
| 6 | Name the authorities, establish independent trust and technically enforce training/validation sealing. Bind the scoped descriptive exit explicitly without treating it as the incompatible legacy completion schema. | PENDING; no issued Stage18 readiness/authorization record. |
| 7 | Qualify/admit the exact frozen release and plan, give the measured total runtime, obtain separate execution authority, then collect the common block pool and follow the frozen access chronology. | PROHIBITED until all preceding requirements pass. No run is active. |

The scientific requirements come from the immutable
[implementation specification](../protocol/2.0.0-pre.3/EXPERIMENT_IMPLEMENTATION_SPEC.md)
sections4.4–4.5 and10.2–10.6, the
[freeze checklist](../protocol/2.0.0-pre.3/PROTOCOL_FREEZE_CHECKLIST.md),
the [current paper](../protocol/2.0.0-pre.3/main.pdf), and the
[access protocol](../protocol/2.0.0-pre.3/handoff/ACCESS_AND_SEALING_PROTOCOL.md).

`R_H1` and `R_H2` each start at20 and have a separate30-block go/no-go ceiling;
H3 training and validation require at least12 and8 disjoint blocks and their
own prospective precision calculations. `Rtotal=max(R12,Rtrain+Rval)` and
`Nruns=180*Rtotal` per platform. H3 has no inherited30-block ceiling. No final
count or credible total ETA exists before the preceding freezes and budget.

The pilot's primary effective counts span approximately1001.199–103422.269,
below the required200000 in every cell. The longest conditional linear
duration diagnostic is199.760485695seconds, assuming the same effective rate
as the1-second pilot. It is **not** a proposed horizon or validated prediction;
longer runs may change autocorrelation, load and storage needs. The retained
215 measurement FULL events also prevent assuming universally zero-loss
performance. Do not discard, tune away, repeat or extend observed failures to
manufacture passing gates. Completed calibration is not repeated.

Only reports/manifests belong on the PC. Any future measurement design must
explicitly cover its own stand-only archive custody, quota/workspace/scratch,
restore/stop behavior and sealing; do not infer Stage18 storage authority from
the scoped pilot approval. StageB/C and optional counters remain outside this
preparation. Report progress after each completed step and each actual run.
