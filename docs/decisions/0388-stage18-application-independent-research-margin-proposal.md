# D388 proposal: a research-defined practical margin for Stage18

Status: **PROPOSED — scientific decision pending; not active or executable.**
Proposed amendment ID:
`AMEND-2.0.0-pre.3-STAGE18-RESEARCH-MARGIN-v1`.

The owner has requested moving to Stage18. The repository and current paper
contain no application latency budget, and the owner instructed us to record
none if absent. The current specification10.2 requires an application budget
to choose `delta_star`. We cannot satisfy that requirement by inventing an
application or silently promoting the paper's sensitivity value.

## Exact proposed decision

Permit this platform-conditioned study to use an explicitly application-independent
research margin `delta_star = ln(21/20) = ln(1.05)`. It is a declared research
resolution, not evidence of application suitability, deployment benefit or an
acceptable user latency limit. Record `application_latency_budget = none`.

The ratio equivalence bounds are exactly `20/21` and `21/20` (approximately
0.952381 and1.05); they are symmetric on the log scale, not additive plus/minus
5% of latency. The existing H1/H2 practical-effect/equivalence and H3
noninferiority rules would use this same bound. All existing prospective
precision criteria remain `delta_star/2`. This selects no final repetitions.

Rationale: the factor1.05 was named in the immutable paper before confirmation
as a sensitivity resolution. Selecting it prospectively as a research
resolution avoids inventing an application budget or optimizing the margin
against observed treatment improvements. It does not establish that smaller
effects are useless, that larger effects justify hint/state/maintenance cost,
or that a specific deployment should adopt a policy. Reviewers may reject it
or select a different explicitly justified research margin before freezing.

## Normative change and implementation boundary

For the named amended study only, replace specification10.2's unconditional
application-budget requirement with this rule:

> If no application requirement exists, a prospective engineering/scientific
> review may instead declare an application-independent research resolution.
> It must state the absence of an application budget, the chosen log-ratio
> margin, rationale, reviewers, access history and limits on practical claims.
> Application suitability must remain unclaimed. The same review of clock
> capability, blinded baseline variation, hint instructions, platform-state
> complexity and maintenance cost remains required before the final freeze.

Update the corresponding practical-bound paragraph, checklist item and final
freeze in a separately versioned amendment/profile, with explicit lineage to
the immutable `2.0.0-pre.3` source. Do not modify any imported snapshot, original
PDF, legacy schema, signed result or prior gate. Before implementation, fix
the amended version/profile identity and its explicit admission binding;
the old unamended path must continue to reject an absent application budget.
This proposal alone changes no active protocol or issued readiness record.

The preparation agent has inspected pilot integrity, FULL/effective-count
diagnostics and numerical metadata. No confirmatory observations exist in
this workflow. Do not claim that all pilot outcomes were inaccessible or that
an independent treatment-blind review has occurred. The final freeze must
identify the actual reviewer, record their access history and verify the
required treatment-blind review. Approval of this proposal is not that proof.

## Explicitly unresolved after approval

- Final service-rate bounds, `mu_ref`, matrix exposure/zero-loss feasibility
  and offered-rate scale. Existing descriptive Q16b/Q16c results do not satisfy
  the legacy confidence/feasibility contract and cannot be relabelled.
- Stable measurement horizon, moving-block sensitivity, warmup/recovery,
  repeated-block covariance, all final precision/count calculations,
  bootstrap settings, disjoint namespaces/seeds and complete-block roles.
- Measured all-inclusive runtime and storage feasibility, archive custody,
  valid empirical collection/analysis integration, independent trust and
  technical access sealing, exact admission and execution authority.

No pilot/calibration/confirmatory measurement, qualification, retry, archive
deletion, data reinterpretation or new operational window is authorized by
approval of D388. FULL and genuine insufficient effective count remain valid
retained outcomes and never authorize repetition. All180 settings, exact
contrast families, effective-count thresholds and prior completed work remain.

## Decision requested

Approve the application-independent factor1.05 research margin and the narrow
scientific amendment above, or specify a different research criterion. If
neither is approved, keep `delta_star` unresolved and Stage18 collection blocked.
The owner's general instruction to move to Stage18 is recorded as preparation
authority, not as approval of this later numerical proposal.

Sources: [current specification](../../protocol/2.0.0-pre.3/EXPERIMENT_IMPLEMENTATION_SPEC.md),
[current paper](../../protocol/2.0.0-pre.3/main.pdf),
[D387 retained-data audit](../evidence/stage18/PILOT-PREPARATION-D387-20261129-01/REPORT.md)
and [Stage18 preparation plan](../STAGE18_PREPARATION_PLAN.md).
