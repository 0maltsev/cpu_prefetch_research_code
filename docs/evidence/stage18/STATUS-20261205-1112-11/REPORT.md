# Runtime11 stopped in Q15

Read-only observation at 11:12 Moscow, 5 December 2026 confirms that runtime11
stopped at 02:00:30. Invocation `61ef33ece33f48899d8cc17b22374b17` exited1;
main/control PIDs are0, with no automatic restart. Independent replay of all72
retained sources and both selected CLOCKv3 pairs pass. The original strict far
clock rejection remains disclosed.

Q15 rejects H0 regular-stream evidence for exactly one minor fault (zero major);
pointer-dependent evidence has zero faults. CPU0, NUMA0, all12800 pages,
residency, content and pointer-cycle checks pass. No read/write result or barrier
is accepted; no execution admission or capture occurs (0/360). The D528 retention
repair is not reached. D527's boundary repair did not eliminate this intermittent
fault; runtime10 had passed Q15 with the same runner. The physical fault address
and instruction are unknown and must not be inferred from these metadata.

Native child exit1 is reaped, its process group is gone and cleanup does not
overrun. Root restoration has no errors: original MSRs on CPUs0/1/8, affinity,
CPU isolation, maintenance and compaction are restored. Live compaction is1,
its lease is empty, root isolated CPU set is empty and both cgroups are absent.
No Store transactions or native artifacts exist. The earlier running ETA is
inactive. No repair or restart is performed by this status observation.

`verify_status.py` validates `observed-status.json`; `verification.json` records
the capsule hashes. Stage17 remains historically complete; Stage18 is incomplete.
