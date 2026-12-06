# D383 stopped during first-capture archive handling

Read-only stand check at 2026-11-26T18:29:39.394912+00:00 found operator9 failed, PID0,
zero restarts, invocation `395085a6f6eb4674ba9dbad6f81cdb01`. The controller reported failure
at 26 November 2026 21:13:40 Moscow; systemd finished stopping it at 21:13:43.
The previous 27 November 05:22–07:22 finish estimate is withdrawn.

Progress is material: original input verification/sealing completed at
2026-11-26T21:01:24.559669+03:00; near/far clocks passed at
21:06:49, Q15 completed Q15_RW_VERIFIED at 21:06:55, and signed scoped EXT008–010
admission completed at 21:09:29. Thus D383 passed the previous admission-timeout
boundary. These completed reports remain preserved on the stand.

The first native capture, execution ordinal0 / setting137, published a complete
checkpoint and eight artifacts totaling 2,365,118,524 bytes. Warmup/measurement
raw files remain in the original working directory. No parent custody receipt
was published: **1 native checkpoint, 0/180 archived and acknowledged captures**.
Scientific validity remains NOT_ASSESSED. The launch terminal reports:
`broker cleanup incomplete/descendant/deadline failure`.

That broker error combines several possible cleanup conditions. The available
launch terminal contains the separate native-worker cleanup proof, not the broker
proof; its normal group cleanup does not identify which broker condition failed.
The exact underlying cleanup or deadline cause is unresolved. The first capture
has a prospective 140-second archive budget. This observation alone does not
establish that the budget caused the stop. No source/test/configuration or
operational change and no reproduction experiment was performed during this check.

The native worker was terminated and reaped, its group is gone, and its cleanup
has no descendant or deadline-overrun flags. The retained environment restoration
proof has no errors and verifies MSRs, CPU isolation, maintenance and compaction.
Stop-post exited0; the service has no main/control PID or remaining control group.
Fresh MSR readback is0 on CPUs0/1/8; cgroup root/isolation values match the recorded
restored state. Fresh readback of the actual owned control
`/proc/sys/vm/compact_unevictable_allowed` is1, matching its original prestate.
The initial inspection also read `compaction_proactiveness`=20: that is a different
control and is not evidence of a restoration mismatch. The exact owned-path
readback is saved separately to make this distinction explicit.

All original schedules, completed calibration, qualifications, signed admission,
first-capture raw files and failed evidence remain on the stand. Only bounded
reports/checkpoints and metadata inventories were retrieved; no raw binary or
82.6MB control payload was transferred or deleted. No automatic retry or new
window was started. Next technical work is to recover/diagnose the broker cleanup
condition and verify any repair before considering another operational attempt.
Stage17 remains incomplete and Stage18 is deferred.
