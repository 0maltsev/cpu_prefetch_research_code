# D435 — Accepted recovery A, native boundary and reviewer designation

Date: 1 December 2026 (Europe/Moscow).

The owner explicitly selected D433 profile A, `BASELINE_H0_THEN_APPLY`, then
named `oleg` as the Stage18 reviewer and replied `just approve it` when asked
about independence and an account or signing key. Record the approved assignment
without treating that reply as factual evidence of independence, an authenticated
identity, restricted access or a completed review. No access requirement is
waived or silently amended.

The separate [accepted amendment](../protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-RECOVERY-ORDER-A-v1.md)
and [composed selector](../../config/stage18/approved-method-d402-d433-a-v1.json)
select only profile A for implementation/software checks. The D433 proposal,
draft and original D402 selector stay byte-identical. The
[acceptance packet](../evidence/stage18/RECOVERY-D433-ACCEPTED-20261201-01/REPORT.md)
records exact replies and their limits.

The fixed native `PilotRecoveryControl` owns the D431 hardware adapter and
implements that sequence for all sixteen plots, including the first. It binds
the exact family and original seven-day session window through the existing
controller descriptor. Complete H0 observations are independent read-only
checks, with every declared CPU attempted and failed values retained as unknown.
No mismatched baseline is repaired. Recovery cannot begin until a fresh check
after baseline reads confirms the full idle allowance remains.

Recovery uses relative CLOCK_MONOTONIC sleeps and retains CLOCK_MONOTONIC_RAW
begin/wake observations separately. If a successful sleep advances RAW less than
sixty seconds, another wait completes the same controlled idle interval, using
only its remaining duration. Every wait/status is retained; interruptions and
failed/regressing clocks stop without retry. This is completion of one fixed
idle interval, not a repeated experiment or an extended measurement. No source,
capture, archive or caller callback runs during the interval. Cold bookkeeping
and clock reads do not enter the measurement loop. Original-window checks after
idle and baseline/application work prohibit a late capture handoff.

Application and explicit restoration calls have raw-clock brackets. The platform
control can restore internally on failed application, before its `enter()`
returns. Such a failure therefore marks the restoration interval conservative:
its lower bound aliases the retained application-begin observation, while the
later actual explicit restore-call begin remains a separate observation. Never
claim that later readback alone timed the earlier restoration writes. Hardware
cleanup and timing validity are separate outcomes; failed clocks/window checks
cannot suppress required restoration. Cleanup is cached, including destruction,
and failures prevent later plots without retry.

This library has no runner command or runtime backend selector. It does not
publish a durable family record or satisfy D425 chronology by itself. Full
controller/custody integration and gate feedback, restricted reviewer access,
exact stand resource/runtime qualification, clean release and readiness admission
remain required before launch. Stage17 remains complete. No new experiment or
operational window is started by these records or software checks.
