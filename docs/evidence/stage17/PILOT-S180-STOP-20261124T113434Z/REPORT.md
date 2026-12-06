# S180 stopped after all36 original sources; native identifier mismatch

At14:34:34 Moscow on24November the single approved operator failed and stopped,
without restart. Observation at14:52:21 and independent readbacks at14:54:26
confirm the terminal state. MainPID/ControlPID are0; the operator and recovery
cgroups, recovery unit file, isolation evidence, clock qualification and scoped
journal are absent. No qualification or pilot capture occurred (0/180).

The generator completed all36 jobs and108 bank files successfully in
12283.456 seconds (about3h24m43s), exited0 and was reaped with its process group
verified gone. All inputs and failed metadata are retained on the stand.
Independent accepted-generator verification had not started: generation must
not be described as fully validated or admitted research inputs.

## Confirmed failure

The actual post-generation call to `planning.prepare(exact)` failed inside the
frozen native read-only layout command with:

`CROSS_FIELD S17-S180-INPUT $s180/input: formal identity is not a bounded opaque ID`

The approved source artifact IDs contain slash-separated namespaces, e.g.
`CPU-PREFETCH-V5-D310-S180-1/PILOT/SCHEDULE/FAR/L2_RESIDENT/L075/WARMUP/ORIGINAL-U64BE`.
`stage17_s180_input.cpp` parses a realized phase's artifact_id using the generic
`opaque_text` helper, whose grammar rejects `/`. This is an engineering interface
mismatch, not a failed experimental observation. Do not rename approved IDs to
silently bypass the mismatch.

Coverage gap: the full stand preflight used prospective null source_artifact
bindings. The native parser bypasses the artifact validator in that branch.
The source-author unit fixture also replaces native_layouts with a software
layout double. Neither proves compatibility of the approved realized IDs with
this native parser. A future repair needs an actual source-ID/native contract
check before any expensive generation, plus relevant release verification.

The stop-post hook separately failed because `recover()` unconditionally opens
`compaction/owner.json`, which does not yet exist before hardware preparation.
The actual stack and absent isolation/guard evidence place this abort in source
planning, before environment preparation. Any repair must distinguish a proven
pre-hardware abort from ambiguous partial preparation; retain quarantine for
unknown ownership, rather than treating every missing owner as harmless.

## Fresh read-only server observations

CPU0/1/8 MSR0x1a4 each reads0, exactly matching its original prestate in the
hash-bound D362 packet. Compaction is1; the root isolated-CPU list is empty.
The recovery service is not loaded, inactive/dead, with no main/control PID.
The original3838-byte journal still hashes to
9a7766e806b872133dbd0f6a746d75ae315dae69bc8c5e7b9bad9f95c9c003e0.
These observations establish current prestate/quiescence, not a successful
stop-post or signed operational exit. [Readbacks](readback.json).

## Remaining plan and limits

Preserve the original failed root/window and all36 source schedules. Correct
and verify the native identity boundary and supervised pre-hardware error path
before any continuation. Reuse must first satisfy independent source verification
and an explicit continuation design; never adopt failed live owners from reports,
regenerate completed sources, reset the window or restart automatically.

This status/diagnosis made no production change, hardware write, new experiment,
source regeneration, retry or raw transfer. The previous03:00 completion estimate
is withdrawn because execution stopped. Stage17 is incomplete and Stage18
execution remains unauthorized.

[Status/failure receipts](stand-status.json), [exact logs and retained bank metadata](failure-details.json).
