# Runtime09 stopped in Q15 before collection

Read-only observation on4 December2026 at22:42:58 Moscow confirms invocation
`dfa043625ff440cfa1c514e9583aa275` stopped at22:39:07, after36m53s.
The unit is failed with exit status1, main/control PIDs0 and Restart=no.
No repair, retry, experiment or hardware change was performed by this check.

Progress retained: all72 original sources passed independent replay and its
workers were reaped. Both near/far clock pairs passed the approved CLOCKv3 gate.
Near also passed the original strict gate; far failed the original strict
cross-core gate, and both verdicts remain in the original evidence. Q15 stopped
before its read barrier/result. No execution admission, native collection
namespace, acknowledged capture or archive transaction exists:0/360 captures.
The D526 collection-publication repair was not reached by this attempt.

The terminal's generic failure is`worker exited or pidfd is invalid`. Its retained
native console gives the earlier diagnostic: H0 probe evidence rejected onCPU0,
NUMA node0, expected12800 pages. The regular-stream probe counted one minor page
fault and zero major faults. Singleton affinity, entry/exit CPU, residency,
unchanged content and pointer-cycle checks all passed. The pointer-dependent
probe counted zero minor/major faults and passed its other checks. The unchanged
zero-fault gate correctly refused qualification. The origin of the one minor
fault is not established by this status check; no policy relaxation or automatic
repeat is justified by this observation alone. `sources/failure.json` propagates
this Q15 failure; it does not overturn the completed independent replay.

Q15 worker628481 exited1; cleanup reports leader reaped, process group gone,
no descendants and no cleanup deadline overrun. Its abnormal-exit cleanup warning
is retained. Root normal-restoration evidence has no errors: hardware state0 is
verified onCPUs0/1/8; compaction, CPU isolation, controller affinity and maintenance
restoration pass. Live compaction is1, lease length0, isolated CPU set empty, and
both service/recovery cgroups are absent. These restoration facts do not turn
failed Q15 into a pass.

All original stand evidence remains retained. Only bounded control metadata was
read/copied to this PC. The prior40–60h ETA is inactive. Stage17 remains
historically complete; Stage18 is stopped/incomplete. A future step must first
investigate the Q15 minor fault; this check does not authorize or start a retry.
