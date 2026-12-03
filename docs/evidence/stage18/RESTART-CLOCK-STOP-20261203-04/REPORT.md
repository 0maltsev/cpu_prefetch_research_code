# Runtime04 stopped during far-clock qualification

Checked3December2026 after20:12 Moscow. Runtime04 stopped at20:11:08 Moscow,
after36m46s of service runtime. Invocation
`24e8c0dc63a14b4695ddfef4d9edf325` exited1; main/control PIDs are0, with no
remaining service or recovery cgroup. No restart was performed.

All72 retained sources passed independent replay and their workers were reaped
normally. Fresh near0/1 qualification passed completely. This is progress over
runtime03, which failed at near. Far0/8 then failed its cross-core limits;
both individual per-core checks passed. Q15 and execution admission never
started; the native directory is empty and **0/360 captures** were collected.

## Exact rejection

| Check | Near CPU0 / CPU1 | Far CPU0 / CPU8 | Required limit |
| --- | --- | --- | --- |
| Per-core p99.9 gap | 0.077 / 0.077us | 0.072 / 0.319us | <=1us |
| Per-core p99.999 gap | 2.560 / 2.092us | 2.822 / 3.683us | <=10us |
| Forward exchange interval widths | 139,140,140ns | 258,248,347ns | <=200ns |
| Reverse exchange interval widths | 128,128,128ns | 266,273,260ns | <=200ns |
| Forward midpoint range | 0.5ns | 52ns | <=50ns |
| Reverse midpoint range | 0ns | 4ns | <=50ns |

All six far intervals also fail containment within[-100,+100]ns. For example,
the first forward interval is[-111,+147]ns and the last is[-162,+185]ns.
Each direction retains three100000-exchange windows spanning at least60s,
with zero causal regressions. All four per-core observations retain10000000
deltas, with zero regressions or equal readings; prime/read/affinity checks
pass. The numerical source requirements are in
[qualification.cpp](../../../../src/timing/qualification.cpp).

Midpoint ranges above divide the console's `midpoint_range_twice_picoseconds`
by2000 to obtain nanoseconds. The forward far value104000ps therefore denotes
52ns, against the code's100000ps doubled-midpoint bound (50ns).

The generic wrapper error "clock helper failed or required abnormal cleanup"
does not identify a cleanup failure here: the far helper exited1 after printing
the measured rejection, was reaped normally, and its process group disappeared.
There were no descendants, wait timeouts, cleanup overruns or cleanup diagnostics.
The observed cross-core precision/drift does not satisfy the accepted gate;
these records alone do not establish its underlying hardware/software cause.
Passing per-core checks on this attempt also does not prove the earlier tail
failure's cause has been resolved.

## Restoration and retained evidence

The root platform capsule reports no restoration errors: hardware values0
verified on CPUs0/1/8; CPU isolation, controller affinity and maintenance are
restored; compaction is restored to1. The compaction lease is empty, the root
isolated CPU set is empty, and ExecStopPost exits0. The success observer is
inactive. Nested isolation-only records leave hardware/compaction authority
false by design; their separate root platform records verify those restorations.

All216 source/dependency files and failed qualification evidence remain on the
stand. Only the bounded metadata/console/restoration report is saved here;
no scientific raw data was transferred or deleted. `stopped-status.json`
retains the exact observations; `read_status.py` is the read-only extractor.
The previous40–60h completion estimate is inactive. The next technical issue
is far-pair cross-core precision; no tuning, threshold changes or new experiment
was performed by this status check. Stage17 remains historically complete.
