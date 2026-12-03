# Runtime03 stopped during near-clock qualification

Checked3December2026 at18:00 Moscow. The requested attempt stopped at
15:57:02 Moscow, after34m48s of service runtime. Invocation
`6ff0c248105e47df8980bdd3b7f10a6f` is failed with exit1; main/control PIDs
are0 and no service cgroup remains. No restart was performed.

All72 retained sources completed independent replay successfully. Their workers
were reaped normally. Fresh near0/1 qualification then failed:

| Check | Producer CPU0 | Consumer CPU1 | Limit |
| --- | ---: | ---: | ---: |
| Successive deltas | 10000000 | 10000000 | 10000000 |
| p99.9 gap | 0.078us | 0.078us | <=1us |
| p99.999 gap | 11.841us | 11.870us | <=10us |
| Regressions / equal readings | 0 / 0 | 0 / 0 | 0 / <=10 |

Prime counts, read status and affinity pass. The corrected cross-core gate is
also false; the retained console does not identify its failed subcondition.
The software repairs did not resolve the observed per-core tail rejection.
The underlying interruption mechanism is not established by these records.

The wrapper's generic "clock helper failed or required abnormal cleanup"
message is a qualification rejection here: helper exit1, leader reaped, process
group gone, no descendants, no wait timeout and no cleanup overrun. It is not
evidence of another cleanup defect.

Far-clock qualification and Q15 never started. Execution admission is absent,
the native directory is empty, and **0/360 captures** were collected.

The root platform capsule reports no restoration errors: hardware values0
verified on CPUs0/1/8, CPU isolation/controller affinity/maintenance restored,
and compaction restored to1. The compaction lease is empty. ExecStopPost exits0;
the success observer remains inactive. All216 retained source/dependency files
remain on the stand, along with failed evidence. No scientific raw data was
transferred to or deleted from this PC.

`stopped-status.json` retains the bounded control records, decoded console,
source-verification summary and unit/restoration observations. The previous
completion estimate is inactive. Automatic retry remains disabled; no new
experiment, threshold change, OS tuning or source redraw was performed.
