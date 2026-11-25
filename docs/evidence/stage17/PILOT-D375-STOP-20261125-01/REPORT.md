# D375: stopped before Q15; restoration verified

The single approved service5 invocation stopped25November2026 at19:09:10Moscow
with zero restarts and0/180 pilot captures. No new invocation, repair/deployment,
qualification or experiment was performed during this status inspection.

Original retained-bank verification/sealing completed successfully around
19:02:43Moscow; it did not regenerate sources. Near and far clock qualification
also completed successfully. Q15 preparation then failed before publishing its
directory or starting native Q15-R/W: `FileNotFoundError` for the deployed
`config/schemas/stage17-q15-w-output-v3.schema.json`. No scoped admission or
pilot collection started. Completed EXT007 calibration is unchanged.

This is a confirmed packaging defect. The relocated Q15 module resolves schemas
relative to service5, while seven required files were omitted there. All seven
exist in the frozen common package. Authentication accepted all58 declared
members; startup preflight did not exercise the actual relocated schema loader.
The failure is a missing dependency, not a failed scientific measurement.
[Exact missing inventory and authenticated readback](failure-restoration.json).
A future fix needs the complete Q15 schema closure and a package-level load check
before expensive source verification; no production fix or restart was made here.

Cleanup passed: the original stop-post exited0, and recorded hardware/isolation/
maintenance/compaction restoration reports contain no errors. Fresh independent
readbacks at19:25:54Moscow match the original pre-hardware witness: CPU0/1/8
MSR0x1a4 all0, original CPU root/maintenance states, no isolated CPUs, compaction1,
empty unlocked original lease. The operator/recovery cgroups and recovery unit
file are absent. The operator has no main/control PID and no automatic restart.

Successful source/clock reports and all failed evidence remain on the stand;
only bounded reports/metadata were copied locally. The old process's live sealed
owners are closed; serialized reports alone do not reconstruct them or authorize
a continuation. Stage17 remains incomplete; Stage18 remains deferred. The prior
03:25–05:25 completion estimate no longer applies to this stopped attempt.

[Status poll and exact traceback](failed-poll.json), [stop-post/inventory](failure-inventory.json),
[restoration/read-only inspection](failure-restoration.json), [summary](summary.json).
