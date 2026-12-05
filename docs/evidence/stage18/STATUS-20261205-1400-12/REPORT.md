# Runtime12 stopped at its first analysis checkpoint

Read-only observations on5 December2026 at14:00–14:02 Moscow confirm runtime12
stopped at12:47:39. Invocation1bf088adddde4a46b369cc3661d576fe exits1;
main/control PIDs are0, with Restart=no. The previous running ETA is inactive.
No fix, retry, measurement or stand mutation is performed by this status check.

There is progress beyond runtime11: all72 retained sources pass independent
replay, both selected CLOCKv3 pairs pass, Q15-R/W verifies, exact execution
admission passes and the native start grant is sent. Original strict clock
failures remain recorded; selected policy success is not strict-policy success.
The first warmup/measurement completes and publication succeeds for six original
artifacts. No capture is acknowledged or archived (0/360); these originals do
not establish accepted data, final custody or inferential validity.

Retention/live analysis rejects “checkpoint byte quota exceeded.” The installed
analysis configuration sets maximum_checkpoint_bytes=16777216 (16MiB) and
maximum_metadata_bytes=8388608 (8MiB). The live-analysis entry guard requires the
checkpoint ceiling not exceed the metadata/original ceilings; this fails before
parsing the checkpoint or performing analysis. This is a confirmed configuration
mismatch, not evidence that the disk is full or the actual checkpoint exceeds
its ceiling. Later guards have not been established by this failed attempt.

Six originals remain on the stand, totaling758324577 bytes. File existence,
regular-file type and published sizes are checked, without reading payloads or
recomputing raw hashes. About5.927TB remains free. No raw payload is transferred
to this PC, released or deleted. Store manifests, receipts and release records
are empty; final custody is not verified. The propagated sources/failure.json
records the downstream checkpoint error, not failure of the completed replay.

Native cleanup terminates the waiting worker with SIGTERM and verifies leader
reaped/group gone without overrun. Root restoration has no errors: original
MSRs onCPUs0/1/8, affinity, CPU isolation, maintenance and compaction restore.
Live compaction is1, lease is empty, root isolated CPU set is empty and service/
recovery cgroups are absent. Inner isolation-only records make no independent
hardware/compaction claim; the enclosing platform restoration verifies both.

observed-status.json and retained-metadata.json preserve bounded control
metadata; verification.json records checked invariants and capsule hashes.
Stage17 remains historically complete; Stage18 is stopped/incomplete. The next
repair requires addressing the quota mismatch and validating the affected
retention path; this read-only check neither chooses new limits nor starts work.
