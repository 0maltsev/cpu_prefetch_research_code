# D381 stopped during the final authorization replay

Checked 26 November 2026 at 15:51–15:54 Moscow. Operator8 is stopped/failed,
MainPID=0, exit status 1, invocation dbafbc8cb41e4ca894d7abcfe88c4a67 and zero
restarts. The first failure stopped the attempt. No repair, new run, qualification,
measurement or hardware write was performed during this status check.

| Step | Preserved result | Moscow publication time, 26 November |
| --- | --- | --- |
| Original-source verification/sealing | Complete, no regeneration | 14:33:37 |
| Near/far clocks | Qualified | 14:39:02 |
| Q15 read/write | Q15_RW_VERIFIED; write restored, not quarantined | 14:39:08 |
| Qualification export | Index published | 14:39:17 |
| Plan proof and exact runtime bridge | Verified | 14:39:29 |
| Initial resource admission | Report published | 14:39:42 |
| Scoped EXT008/009 | Signed records and journal generations 1/2 published | By 14:40:33 |
| Authorization document | Published; final EXT010 still pending | 14:40:52 |
| Final authorization replay | ResourceError: original resource deadline expired | 14:41:24 |
| Independent stop-post | Exit 0 | 14:41:27 |
| Scientific collection | Not started | 0/180 |

These timestamps are file-publication times, not per-operation profiling. The
retained journal directory contains record-008/009 with their signatures and
journal-0/1/2. It contains no record-010 or journal-3; admission-complete and
controller-handoff do not exist. This check records that preserved publication
state; it does not reconstruct live owners or grant execution authority from
these historical reports.

The previous optimization was insufficient for the entire live authorization
path. It let initial resource admission and EXT008/009 publication finish, but
the original shared short deadline expired during resource semantic replay in
`book.append` for EXT010. The traceback reaches the final deadline check of
resource `_observe()` while rechecking the already-published EXT009 prefix.
Thus this is a later occurrence of the same cumulative admission-time limit,
not a Q15 failure or a failed scientific capture. Component software timings and
passing synthetic tests did not certify the complete production replay budget.
The next engineering diagnosis must cover that complete path with the actual
retained programme scale before another expensive attempt. No deadline was
extended or reset during this check.

The stopped state is more advanced than the prior empty, unadmitted families:
EXT009 binding and authorization preparation have occurred. Any future work must
preserve these records and distinguish publication from a successful collection
handoff; it cannot simply reuse an empty-reservation restart exception.

Independent readback at 15:54:10 Moscow confirms exact pre-hardware root/isolation,
maintenance and lease state; CPU0/1/8 MSRs are all zero, compaction is 1 and the
lease is empty/unlocked. The experiment/recovery cgroups and recovery unit file
are absent. Persisted restoration reports and successful stop-post agree.
The first read-only restoration SSH connection reset before returning a result;
its read-only repeat succeeded. This was a transport retry, not another experiment.
SSH inherited the existing direct physical-interface helper.

All original calibration, 36 schedules/108 source files, completed verification,
clock/Q15/admission reports, raw data and failed evidence remain retained on the
stand. Only bounded reports and manifests came to the PC. The earlier 22:55–00:55
Moscow finish estimate is withdrawn. Stage17 remains incomplete and Stage18
execution is deferred. No automatic restart or new experiment was started.

[Failure traceback and unit state](failed-poll.json),
[gate timestamps and journal publication](timeline-and-journal.json),
[independent restoration readback](restoration-readback.json).
