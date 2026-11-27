# D384 stopped during Q15-R; restoration verified

The operator failed at03:17:38 Moscow on27November2026, with zero restarts
and0/180 pilot captures. It remains stopped. The prior11:32–13:32 finish estimate
is withdrawn. Stage17 is incomplete; Stage18 remains deferred.

The retained36 schedules/108 files completed independent verification/sealing at
2026-11-27T03:12:28.099683+03:00. Near/far clock qualification completed at
2026-11-27T03:17:25.545432+03:00. No original schedule generation was repeated.
Q15-R then exited1 before its sealed read barrier and before any Q15-W result:

```
S17-Q15R-CPU-DIAG identity_present=1 family=6 model=0x3e mapping_registered=1 cpu_set_accepted=1
runner: FAIL: Q15-R evidence publication failed
```

The outer wrapper reported `worker exited or pidfd is invalid`. This is secondary
to the native publication failure. The retained diagnostic does not identify the
specific publication operation/errno; its underlying cause remains unresolved.
No Q15-R output artifacts/result were published. Signed scoped admission,
pilot collection, archive-to-ACK handling and pilot analysis were not reached.
This run therefore provides no pilot evidence about the repaired archive path.

The Q15 terminal retains its failed native PID465104/start ticks and returncode1.
Mandatory cleanup reaped the leader and proved the process group gone, with no
descendants, wait timeout or cleanup deadline overrun. Stop-post exited0 at
03:17:38. At2026-11-27T07:49:17.304166+00:00, fresh read-only checks confirmed original
MSR/cpuset/maintenance/compaction values, an empty unlocked ownership lease and
absence of the operator/recovery cgroups and recovery-unit file. MainPID and
ControlPID are0. All failure evidence, completed calibration and original inputs
remain retained. Only small reports/manifests were copied to this PC.

No source change, qualification retry, new window or restart was performed during
this check. The run honored stop-on-first-failure. Next work is to diagnose the
specific Q15-R publication failure before qualifying any repaired release; no
further experiment is authorized by this status check.
