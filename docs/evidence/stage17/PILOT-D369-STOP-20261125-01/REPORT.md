# D369 stopped during Q15-W result admission

Checked on 25 November at 00:27–00:28 Moscow. The approved operator-3 stopped
on 24 November at 22:22:55 Moscow. It has zero restarts, no main/control PID and
no pilot collection or scoped admission. Stage17 remains incomplete; Stage18
execution remains deferred. The earlier whole-run completion estimate is withdrawn.

The full original 36-source bank passed its first independent accepted-generator
verification and sealing at approximately 22:16:01 Moscow, after 3h30m38s from
the recorded verification intent and before the 22:42 cutoff. Generation was not
repeated. Both near/far clock qualifications then passed. The Q15 native process
exited0 and its process group was reaped normally. The outer controller rejected
the Q15-W output before publishing successful qualification: **0/180 captures**.
[Actual service, completion and failure snapshot](d369-check-20261125.json).

## Confirmed failure mechanism

`tools/stage17_s180_q15_session_v1.py:174` compares the restoration list directly
to the request prestate list, requiring CPU order0,1,8. The native restoration
implementation walks applied writes in reverse order and records CPU8,1,0
(`src/platform/q15_msr.cpp:95`). The actual Q15-W artifact contains exactly these
three reversed rows; all values are original0. Apply readbacks are in order0,1,8
and are exactly0xf as requested. Native output reports restoration verified,
complete and unquarantined; the regular/pointer counters are33/32, below the
existing2000 limit. This is a controller comparison defect; the observed failure
is not a nonmatching register value. Historical output remains failed and is not
promoted to qualified evidence.

[Original bounded metadata, exact hashes and documents](d369-failure-details-20261125.json).
[Read-only comparison replay](comparison-replay.json) reproduces the rejected
list equality and confirms exact reversed-row and applied-value equality. This
replay changes no source, runs no experiment and establishes no successful
qualification or performance claim.

## Restoration and stopped state

The independent stop-post command exited0 at22:22:55. Original restoration
records have no errors and verify CPU isolation, hardware and maintenance
restoration. Both original owner PID405145 and Q15 PID407793 are absent; the
recovery cgroup is absent. Fresh read-only MSR0x1a4 values on CPU0/1/8 are all0;
root isolated CPU set is empty. The exact controlled sysctl
`/proc/sys/vm/compact_unevictable_allowed` is restored to1.
[Stop-post result](d369-failure-inventory-20261125.json),
[process and original compaction metadata](d369-stop-check-20261125.json),
[exact live compaction control readback](d369-restored-control-20261125.json).

The first live diagnostic also read `compaction_proactiveness` as20 under its
legacy short `compaction` key. That is a different sysctl and is not evidence
about the experiment's compact_unevictable_allowed control; the later exact-path
readback above resolves the distinction.

## Remaining work and boundaries

1. Complete: original source generation and its first independent verification;
   near/far clocks; mandatory failure cleanup.
2. Blocked: successful full Q15 qualification and scoped EXT008–010 admission.
3. Pending: all180 captures, independent scientific/archive validation and signed
   successful operational exit.

Repair and verify the Q15 comparison against the native restoration-order
contract before proposing any continuation. Preserve original source files,
calibration, qualification/failure records and all failed roots. No repair,
deployment, retry, window reset or additional hardware action was performed by
this status check. D369's single invocation is consumed; its failure remains
latched FAILED_NO_RETRY. Serialized completion cannot reconstruct the closed
live source owner or authorize another invocation.
