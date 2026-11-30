# Stage18 pilot recovery order A — accepted amendment v1

Amendment ID: `AMEND-2.0.0-pre.3-STAGE18-RECOVERY-ORDER-A-v1`.
Base: immutable `2.0.0-pre.3/` and the accepted D402/D406 pilot method.
Status: **OWNER ACCEPTED FOR IMPLEMENTATION AND SOFTWARE QUALIFICATION**.

The owner selected **A / BASELINE_H0_THEN_APPLY** in the exact
[D433 proposal](../decisions/0433-stage18-prospective-recovery-order-proposal.md).
The [acceptance record](../evidence/stage18/RECOVERY-D433-ACCEPTED-20261201-01/owner-acceptance.json)
binds the unchanged proposal, machine contract, draft and selected profile.
The [composed selector](../../config/stage18/approved-method-d402-d433-a-v1.json)
preserves the original approved D402 selector.

For all sixteen plots, including the first:

1. Independently verify the original complete H0 baseline on every declared CPU.
2. Perform sixty seconds of controlled idle recovery at that H0 baseline.
3. Recheck complete H0 and the original operational window.
4. Apply and independently verify the next declared H0 or H1 state.
5. Execute the existing warmup, drain/reset and captures.

All common evidence and stop requirements in the exact D433 machine proposal
apply. Record actual raw-clock recovery and application boundaries, complete
baseline and hardware readbacks, statuses and overshoot. Keep CLOCK_MONOTONIC
operational limits separate from CLOCK_MONOTONIC_RAW evidence. Unknown or failed
observations prohibit capture; necessary restoration remains required. Do not
infer physical chronology from a profile label.

This acceptance changes only the prospective pilot recovery/application order.
It changes no counts, sources, seeds, horizons, warmup, loss/effective-count gates,
analysis conventions, storage/access rules or seven-day operational cap. It does
not freeze the main study's recovery regime. The original proposal and draft
remain unchanged historical records.

Acceptance permits implementation and software checks. It does not attest
independent review, physical/source/clock/Q15 qualification, exact resources,
runtime, release or readiness. Launch, window start/reset, measurement and
storage release are not granted by this amendment. The owner's separate request
to continue until experiment start remains subject to those actual gates.
