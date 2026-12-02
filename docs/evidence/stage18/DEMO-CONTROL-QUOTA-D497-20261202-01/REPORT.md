# D497 — Explicit resident metadata quota

The control reader now accepts a frozen positive `resident_nodes` quota.
Its legacy10,000,000 default, existing positional calls, wire bytes, usage
records and all other validation remain unchanged. No current limit is raised
automatically. The qualified launcher must explicitly select its complete
resource limits before collection.

The unchanged D495 requested monitoring plan has87 sources and permits
18,407,616 raw-byte values across the requested sample groups. That alone can
exceed the former implicit resident-node ceiling. This is a declared capacity,
not an observed stand size or complete memory qualification. Rejecting a quota
still rejects the entire control; no sample or metadata field is clipped.

All11 reader cases pass normally and with Python debug allocation. The added
checks reject a complete environment array under a small quota, retain every
value under an adequate explicit quota, preserve the default, reject invalid
quota types/zero and enforce the separate page-spool scratch limit. All three
registered reader, control-validation and archived-final-capture suites pass
in245.7s. Existing hash, source-ownership, scratch-integrity and expiry cases
remain covered. No C++ measurement behavior changes or native sanitizer credit
is claimed.

`planning.json` records the capacity comparison. Its inputs are the pinned
D494 declaration and D495 pure request compiler, using explicitly declared H0
words rather than claiming current hardware observation. `verify_packet.py
--planning` reproduces this metadata-only comparison. It generates no source
data and starts no native code, qualification, Window or experiment.

Native qualification is running independently from the clean D496 checkout.
The worker linked and other strict gates proceed; the queue receipt is being
renewed only after preserving its byte-identical reviewed operation bodies
under both disassemblers. No stale receipt is treated as a passing gate.
The fixed service and complete measured admission remain necessary before the
scientific bank and physical qualification/collection can start. Stage17 is
complete and is not rerun.
