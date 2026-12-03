# Runtime02 stopped at the near-clock qualification gate

Checked3December2026 at14:28 Moscow (11:28UTC); the retained detailed snapshot
contains its own observation timestamp. Invocation7cfb937a7db14c278ae12fe5ea2e195e
started13:32:06 and exited1 at **14:06:58 Moscow**, after about35minutes.
It is failed/stopped with MainPID0. No automatic retry or restart occurred.

## Progress and exact failure

All72 retained sources were copied unchanged and independently verified into a
fresh live bank. Source-verification workers were reaped. Exact preparation and
Store initialization completed. Near-clock qualification then rejected measured
per-core read-gap tails on CPUs0/1; far qualification and Q15 did not start.
Execution admission is absent and the native output tree contains no files:
**zero of360 demo captures collected**. Stage17 remains complete.

The helper's decoded original console reports, independently for both roles:

| Metric | Producer CPU0 | Consumer CPU1 | Accepted condition |
| --- | ---: | ---: | ---: |
| Successive read deltas | 10000000 | 10000000 | 10000000 |
| Regressions / equal timestamps | 0 / 0 | 0 / 0 | 0 / at most10 |
| p99.9 read gap | 0.081 microseconds | 0.082 microseconds | at most1 microsecond |
| p99.999 read gap | **11.789 microseconds** | **11.821 microseconds** | **at most10 microseconds** |
| Maximum read gap | 13.049 microseconds | 13.109 microseconds | descriptive, not a separate gate here |

Prime/read-status/affinity checks pass, as does the cross-core test. Both per-core
tail-limit checks fail. The unchanged evaluator in `src/timing/qualification.cpp`
enforces these limits. This is a measured qualification rejection, not the earlier
terminal-receipt/live-owner handoff error. It establishes excessive observed
read-gap tails under the accepted rule, not a proven defective clock source or
an identified OS/firmware interruption. The cause of the gaps remains unproven.

The outer error says "clock helper failed or required abnormal cleanup". Its
first branch applies: the helper returns1. The actual cleanup is normal, with
leader reaped/group gone, no descendants, no deadline overrun or timeout. Do not
misreport this as leaked processes or failed cleanup.

## Restoration and custody

The root-published platform restoration has no errors and verifies full MSR
restoration to0 on CPUs0/1/8, compaction restoration to1, CPU-isolation,
controller-affinity and maintenance restoration. Fresh compaction readback is1
and the lease is empty. MainPID/ControlPID are0, the service cgroup is absent,
and ExecStopPost exited0. The independent success observer did not run; no
successful operational-exit/completion claim is made.

All failed evidence and both source banks stay on the stand. Only this small
status/qualification/restoration report is retained on the PC; no raw source or
measurement payload is transferred or deleted. No production code, threshold,
hardware configuration or tests were changed by this status check.

D507's single replacement has now stopped. The previous40–60h completion forecast
is inactive. Preserve the failed prefix; do not repeat clock qualification until
it passes, relax limits, redraw sources, reset the Window or launch another
family automatically. Further investigation/recovery is separate from this
read-only status check and must resolve any scientific method changes explicitly.
