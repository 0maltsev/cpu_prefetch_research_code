# D433 — Prospective Stage18 recovery/application order

Date: 2026-12-01. Status: **PROPOSED — OWNER PROFILE SELECTION REQUIRED**.
No native implementation selection, source generation, qualification or launch.

The manuscript requires separately frozen recovery for controlled warm-start
carryover. Accepted D402/D406 specifies60seconds before each of16 pilot whole plots,
but does not place hardware-state application relative to that interval. D425,
D427, D431 and D432 explicitly leave this choice open. The next complete native
begin-plot implementation cannot silently choose it: AGENTS.md requires a versioned
amendment for a missing scientific decision. The unchanged numerical/ownership
software remains usable for its already approved software-verification scope.

Choose exactly one of these two prospective profiles before native implementation.
Both are specified completely below; choosing either is a scientific schedule
clarification, not evidence that recovery is adequate. All16 plots use the same
profile, including the first; no switch based on outcomes or runtime convenience.

| Profile | Fixed sequence before the next capture cohort |
| --- | --- |
| **A: BASELINE_H0_THEN_APPLY (recommended)** | Verify restored complete H0 → recover60seconds at H0 → recheck H0 and original window → apply/verify the declared H0 or H1 → existing5-second warmup, drain/reset and measurement. |
| **B: APPLY_THEN_RECOVER_TARGET** | Verify restored complete H0 → apply/verify the declared H0 or H1 → recover60seconds in that verified target state → recheck target state and original window → existing5-second warmup, drain/reset and measurement. |

A follows the existing S180 inter-plot sequence restore → recover → enter and uses
the same H0 recovery condition for both next-plot states. That is a precedent and
prospective design rationale, not Stage18 authorization or proof of absent carryover.
B additionally holds H1 active for the recovery interval before an H1 cohort. It is
a different prehistory with the same nominal duration; neither profile is selected
by software or by observed treatment data.

## Common frozen terms

Restore the preceding plot and retain its required archive/control observations
before the next entry; the first plot instead needs initial full H0 verification.
H0 means the original complete prestate on every accepted control CPU, with all
registered disable-mask bits zero. Preserve every non-treatment bit. Verify actual
CPU identity before any device access. Failed/unknown identity forbids MSR access;
no failed read or restoration can be relabelled verified or retried automatically.

The recovery is one controlled idle interval: no capture, warmup, source generation/
loading, arena preparation, archival/analysis or optional work is intentionally
scheduled by this family inside it. Necessary evidence/error handling and unrelated
OS activity are not a claim of a physically interference-free machine. Ordinary
cold setup remains outside the interval and must be budgeted and qualified.
Do not move work into recovery to hide overhead or count parallel work as recovery.

The prospective target stays60,000,000,000ns. Require at least that observed duration
in the existing MONOTONIC_RAW recovery-evidence domain; retain scheduler overshoot
and all begin/end samples/statuses. Preserve separate CLOCK_MONOTONIC original
operational-window checks; never subtract across clock domains or invent a
conversion. Timing/implementation and accepted-clock qualification remain separate.
Per-plot evidence must bind the selected profile, initial baseline observations,
application begin/end samples and independent readbacks, alongside the existing
recovery/capture/restoration intervals. Observe the application and recovery
intervals in the same accepted raw-clock evidence domain; a profile label alone
cannot attest the chronology. Retain every failed/unknown sample and actual value.
No capture begins until the complete chosen sequence and original-window checks
pass. Failure stops, retains the actual prefix and performs necessary restoration/
cleanup under the existing rules, without an automatic retry or a new window.

All other D402/D406 terms remain unchanged:8 independent non-confirmatory blocks,
180 settings per block/at most1440 captures, all18 fixed5–200s windows, the original
balanced plot orders/seeds,5s bootstrap warmup, warmup drain/reset/start semantics,
measurement-only zero-loss scope, retained FULL/low/undefined data, both effective-
count thresholds, diagnostics, covariance/bootstrap families/keys/counts, research
margin and the original prospective7-day cap. The existing recovery order-effect
diagnostic must still pass; this proposal makes no carryover/stationarity claim.
No main-study recovery regime, final horizon or confirmatory count is frozen here.

## Approval and implementation boundary

The exact [machine proposal](../../config/stage18/proposals/d433-recovery-order-v1.json)
and [draft amendment](../protocol-amendments/proposals/AMEND-2.0.0-pre.3-STAGE18-RECOVERY-ORDER-v1.md)
form the reviewable choice. Both profiles are bound now. An explicit owner selection
of A or B is required; silence, elapsed time or a generic earlier engineering approval
cannot select a scientific profile. Independent treatment-blind review remains a
separate requirement, even after owner selection.

After selection, preserve these proposal bytes, record the exact profile/owner
reply and hashes in a separate acceptance, and add an accepted versioned amendment/
composed selector. Keep the existing accepted D402 selector, historical contract and
immutable protocol snapshots unchanged. Only then implement/test the selected native
chronology and its original-clock/recovery/context/control/custody records.

Selection authorizes implementation/software qualification of that profile only.
It grants no clock/Q15/native or empirical qualification, accepted research source
generation, measurement, operational-window start/reset, working-copy release,
deployment or confirmation. Exact release/readiness, named trust/access, complete
memory/storage/time budgets and an approximate measured all-in time before launch
remain mandatory.26h41m20s remains a fixed-window/recovery floor, not an ETA.

Stage17 stays complete; Stage18 stays unlaunched and readiness BLOCKED.

[Evidence and preserved-source audit](../evidence/stage18/RECOVERY-D433-20261201-01/REPORT.md).
