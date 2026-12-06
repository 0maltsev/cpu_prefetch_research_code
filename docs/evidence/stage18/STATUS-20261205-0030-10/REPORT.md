# Runtime10 stopped at the first checkpoint handoff

Read-only observation on5 December2026 at00:30:43 Moscow confirms invocation
`38b55c5737ea42e989a9a5caee40daec` stopped at00:05:23, after38m47s.
The unit is failed/exit1, main/control PIDs0 and Restart=no. This check made no
repair, experiment, hardware change or retry. Stage17 remains historically
complete; Stage18 is stopped/incomplete. The prior40–60h ETA is inactive.

Progress: all72 original sources passed independent replay and its workers were
reaped. Both clock pairs passed approved CLOCKv3. Near also passed the original
strict gate; far failed its original strict cross-core gate, with both verdicts
retained. Q15 completed asQ15_RW_VERIFIED with no failure, both signed results,
complete original MSR readbacks, exit0/reaped/group gone/no cleanup overrun.
The D527 setup-boundary repair therefore passed a fresh live Q15 invocation.
Execution admission and the actual native start grant were completed afterward.

The first5-second warmup and1-second measurement executed. The native checkpoint
reports native_returned/native_complete/callback_succeeded=true, one callback,
six successful original artifact publications, no unconfirmed capture write and
six verified capture bindings. These include four primary binaries, node order
and control JSON, totaling758,324,765 bytes. The D526 controller-thread publication
path was exercised successfully. Raw native metadata reports warmup accepted
2,087,283 and measurement accepted417,856, with zero FULL in those phases. These
unreconciled failed-run observations are retained evidence, not an accepted
zero-loss result or qualified research capture.

The controller rejected the first checkpoint request with
`Stage18 checkpoint channel: requested retention budget exceeds parent limit`.
The guard checks that the requested absolute deadline fits both the controller's
receive deadline and its maximum remaining retention interval. No checkpoint was
acknowledged, no capture receipt published, and no archive/release transaction
exists:0/360 retained captures. Native archive_attempted=true describes entering
the handoff, not successful archival custody. The native process was terminated
withSIGTERM(-15) and records channel-unavailable/interrupted/timed-out feedback.
No final native summary/session ledger was produced. The exact deadline arithmetic
or clock-basis cause is not established by this status check; no limit was relaxed.

All six original payloads plus the native attempt/checkpoint/record/worker-entry
remain on the stand, including failed evidence. No raw payload or16.8MB control
JSON was transferred to this PC; only bounded metadata/bindings were read.
`sources/failure.json` propagates the checkpoint failure and does not overturn
completed source replay or Q15.

Root restoration has no errors: hardware state0 verified onCPUs0/1/8,
compaction restored to1, CPU isolation/controller affinity/maintenance restored.
The native leader was reaped, its process group gone, supervision released and
no cleanup deadline overrun. Live compaction1, lease length0, isolated CPU set
empty and both service/recovery cgroups absent confirm quiescence. Component
isolation-only qualification flags are not promoted to global qualification or
used to deny the independently recorded actual native start grant.

Next work would diagnose the checkpoint deadline rejection and verify a repair
before another launch. No new run was started by this check. Saved receipts are
historical evidence and grant no live authority.
