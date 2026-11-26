# D380 stopped: resource admission exceeded the metadata deadline

Checked 26 November 2026 at 10:10–10:12 Moscow. Operator7 is failed with
MainPID=0, exit status 1 and zero restarts. The original invocation
76f87f17dd484e12a7a833075bc465c0 stopped on the first failure. No new run,
qualification, capture, hardware change or retry was performed during this check.

All times below are Moscow on 26 November, taken from preserved receipts and
service journal. File modification times locate publication, not exact internal
work durations.

| Step | Result | Publication/time |
| --- | --- | --- |
| Original 36-schedule/108-file verification and sealing | Complete; no regeneration | 05:04:37 |
| Near/far clock qualification | Passed | 05:10:43 |
| Q15 read/write | Q15_RW_VERIFIED; write restored, not quarantined | 05:11:37 |
| Qualification evidence index | Published | 05:13:16 |
| Scoped plan semantics and exact runtime bridge | Verified; original labels preserved | 05:14:53 |
| Resource admission | ResourceError: original resource deadline expired | 05:15:38 |
| Independent stop-post | Exit 0 | 05:15:41 |
| Scientific collection | Not started | 0/180 |

The repaired runtime bridge passed on the actual stand: the retained qualification
binding and S180 binding have exactly the same pinned 6,152,256-byte image hash
and source revision. The scoped plan proof records this explicitly. This is a
successful plan-semantics check, not signed EXT008 admission: no scoped journal,
authorization, admission-complete receipt or collection handoff exists.

The traceback reaches the final `_before(self._deadline)` of the resource
owner's initial `_observe()`. The orchestration shares a deadline of at most
120 seconds across platform verification, plan admission and resource admission
(`journal.METADATA_NS`); this deadline expired before the resource observation
could return. This establishes a software admission-time failure. It does not
establish insufficient disk or memory, a Q15 failure, or a failed scientific
capture. Per-operation timings were not emitted, so their exact shares remain
unmeasured. A bounded diagnosis of the combined admission path is the next
engineering step; scientific settings and deadline gates must not be silently
relaxed.

Restoration was independently rechecked through authenticated installed code.
Current root/CPU isolation, maintenance service states, CPU 0/1/8 MSR values
(all zero), compaction=1 and empty unlocked lease exactly match pre-hardware
observations. Experiment/recovery cgroups and the runtime recovery unit are
absent. The stop-post hook also exited 0. All completed calibration/source/clock/
Q15 evidence, original sources, and failed-attempt records remain on the stand.
Only bounded reports/manifests were copied to the PC.

The previous 13:25–15:25 Moscow finish estimate is withdrawn. Stage17 remains
incomplete; Stage18 execution is deferred. No automatic retry is enabled.

[Live status and traceback](failed-poll.json),
[independent restoration proof](failure-restoration.json),
[timeline and actual plan proof](timeline-and-plan-proof.json).
