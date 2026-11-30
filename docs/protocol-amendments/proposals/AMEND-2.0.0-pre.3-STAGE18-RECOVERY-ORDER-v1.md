# Stage18 recovery/application order — proposed amendment v1

Amendment ID: `AMEND-2.0.0-pre.3-STAGE18-RECOVERY-ORDER-v1`.
Base: immutable `2.0.0-pre.3/` plus accepted D388/D389/D394/D402-D406 method.
Status: **PROPOSED — NOT APPROVED OR ACTIVE**. Selected profile: **none**.

The [D433 decision](../../decisions/0433-stage18-prospective-recovery-order-proposal.md)
and its [machine proposal](../../../config/stage18/proposals/d433-recovery-order-v1.json)
specify two fully prospective profiles for the existing eight-block pilot:

- **A / BASELINE_H0_THEN_APPLY:** verify full restored H0; perform the existing
  60-second controlled idle recovery at H0; recheck H0/window; apply and verify
  the next declared hardware state; then execute the existing warmup/captures.
- **B / APPLY_THEN_RECOVER_TARGET:** verify full restored H0; apply and verify
  the next declared state; perform the same recovery in that target state;
  recheck target/window; then execute the existing warmup/captures.

One explicit owner-selected profile must apply to all16 plots, including the first.
No profile is selected by this draft. Readbacks preserve original complete values,
unknowns/failures and non-treatment bits. The interval contains no intentionally
scheduled experiment work; cold setup/archival is separately budgeted. Retain all
clock statuses and overshoot, require at least60,000,000,000ns in the existing
MONOTONIC_RAW recovery domain, and preserve the separate original MONOTONIC window.
Per-plot evidence must bind the selected profile, baseline observations, application
start/end and independent readbacks to the existing recovery/capture/restore trace.
A profile label alone cannot attest observed chronology.
Any failure stops and retains the actual prefix, with necessary restoration/cleanup
and no automatic retry, top-up, source redraw or operational-window reset.

This amendment, if accepted for one profile, adds that recovery/application chronology and controlled-idle
boundary. The full D433 common terms and unchanged accepted D402/D406 method control.
It changes no counts, windows, plot orders/seeds,5s warmup/reset/cohort, zero-loss/
effective-count gates, diagnostic or bootstrap/covariance rule, research margin,
original7-day cap, storage or access requirement. It freezes no main-study recovery
regime and establishes no recovery adequacy, physical qualification or final count.

Acceptance must be a separate record binding this draft, D433 document and machine
proposal hashes, the exact selected profile and owner reply. Preserve all original
proposal/selector/protocol bytes. Acceptance permits implementation/software checks
only; it supplies no execution, source-generation, empirical/clock/Q15 qualification,
window start/reset, storage release/deletion, deployment or confirmatory authority.
Independent review/access, exact resources/release/readiness and measured total
runtime with a prelaunch estimate remain separate gates. No experiment is active.
