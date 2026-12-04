# Runtime06 stopped at near per-core qualification

Runtime06, invocation `509a7293fa2946f28037928b2ef1ae2d`, stopped at12:15:00
Moscow on4December2026, after all72 sources passed independent accepted replay.
The near0/1 helper exited1 after normal worker cleanup. Per-core p99.999
consecutive-clock-read gaps were11.791us and11.969us, above the unchanged10us
gate; both p99.9 values were78ns and pass1us. Counts, read status, affinity and
monotonicity pass. Cross-core checks pass under both strict and approved D518
policies: forward intervals143–144ns and reverse129ns. No far or Q15 invocation,
execution admission or capture started. Captures0/360; all Store transaction
counts are0.

The12:25:56UTC (15:25:56 Moscow) read-only snapshot verifies failed/stopped state,
main/control PIDs0 and `Restart=no`. The platform restoration capsule has no
errors; CPUs0/1/8 have verified expected/observed MSR values0. CPU isolation,
controller affinity and maintenance restoration are verified. The enclosing
platform capsule verifies compaction restoration; live compaction is1, lease
empty, root isolated-CPU set empty and service/recovery cgroups absent. Inner
generic isolation flags do not replace the enclosing platform's MSR/compaction
readbacks. No unreported retry occurred, and all prior evidence stays retained.

This is the recurring per-core tail rejection, not the previous Store attribute
failure or a cross-core uncertainty failure. The repaired Store opened before
platform preparation, but runtime06 did not reach execution admission, so its
later physical integration remains unobserved. These records do not establish
the cause of the per-core tail. The previous completion ETA is inactive.

The owner subsequently requested "fix it and start new run". Diagnosis and a
verified repair precede any newly admitted attempt. No threshold relaxation,
sample exclusion, retry-until-pass or reuse of a closed qualification owner is
implicit in that instruction. Stage17 is historically complete; Stage18 remains
incomplete. Only bounded control reports are copied to the PC, with all raw and
failed evidence retained on the stand.
