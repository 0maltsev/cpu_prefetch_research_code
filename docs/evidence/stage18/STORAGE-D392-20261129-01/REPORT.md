# D392 durable storage software qualification

**PASSED on the actual stand.** Four primary archives from retained Stage17
capture 0 were copied into a separate durable software-only store. Two joined
recipes reconstructed the exact original joined hashes with both native and
independent Python inverses before publication and again after closing and
reopening the store. Original archives and joined files remain unchanged.
No new research measurements, clock/Q15 qualification or working-copy release
occurred. Stage17 remains complete; Stage18 collection remains prohibited.

| Evidence | Observed result |
| --- | --- |
| Source canonical primary bytes | 2,222,380,392 across 4 archives |
| Original primary containers | 287,546,631 bytes |
| New primary containers | 126,654,248 bytes (55.95% smaller) |
| Exact original joined bytes reconstructed | 1,800,115,920 |
| Durable joined recipes | 6,270 bytes across 2 recipes |
| Allocated store charge including metadata/directories | 126,779,392 bytes |
| New owner replay and full joined readbacks | 4 passed: 2 phases × 2 backends |
| Stand software-check elapsed time | 493.788s; 20-minute hard cap |
| Local software checks | 22 real-codec/filesystem cases and 6 registered suites passed |

The store is `/home/omaltsev/stage18-d392-software-jdaaws2d/store`. Its pinned scope SHA256 is
`992eb362bed068ffb936cc9f9b04639eb64d812734de66e26f2cea78bd20d9c1`. The full [stand proof](stand-proof.json) records exact
source/code/image bindings, physical references, receipts, scope, observed
filesystem capacity and reconstruction results. [Summary](summary.json),
[progress](stand-progress.log), [source bindings](source-bindings.json),
[body](probe-body.py) and [exact in-memory source/image launcher](probe-launcher.py)
make the bounded check reviewable. No raw or joined payload was transferred
to the PC. The separate stand qualification copies remain retained.

The source family report is pinned to
`2676d398101652573a70265811c6ac869aeb6917272091246c8be2848e9b8b14`.
The selector authenticates capture 0 publication/validation bindings and fully
exhausts all 4 original containers, checking frame, physical/canonical hashes,
footer, EOF and before/after file identities. The source is the existing
signed D386 validation graph; this does not reassess its scientific validity.
The other original artifact roles remain retained under their existing policy.

The candidate native image is the unchanged D391 image
`06a35d983b3f86f9361b2ea5faca7c109a571697e4e2083139569c1c0d809be6`.
Both it and the exact zstd 1.5.7 image are loaded from sealed hash-bound memfds.
The nine-module source closure includes the independent Python column/predictor
inverse and joined reconstruction; no native facade replaces that reference.
The process requested and verified CPU 2 affinity only for itself, 1 GiB address
space, 1080/1140 CPU-second limits and a 1200-second wall alarm. These are
software-test caps, not a new experiment plan or operational collection window.
The qualification store used a 4 GiB quota, 2 GiB object cap, 256-entry cap and
16 GiB free-space reserve. None is an approved Stage18 campaign budget.

The [engineering decision](../../../decisions/0392-stage18-durable-software-custody.md)
and [format/custody specification](../../../STAGE18_COLD_STORAGE_FORMAT.md)
describe complete framing, quota admission, fsync/noreplace publication,
dependency pinning and provisional-until-EOF semantics. Failure cases cover
metadata/origin/payload/footer tampering, unsafe zstd images/frames, partial
failed evidence, source/inverse/durability failures, quota/space exhaustion,
missing/modified dependencies, aliases, lock/directory replacement and cross-scope
references. Interrupted publication retains evidence and blocks reopening;
there is no automatic recovery, deletion or release API.

[CTest](ctest.log), [Python development mode](python-development-checks.log)
and [repository checks](repository-checks.log) pass. The 593 native checks ran
again in the registered suite. Native sources and image are unchanged from
D391's retained normal/ASan/UBSan evidence; this change adds Python custody and
filesystem operations, with no timed-worker or concurrency changes. Full
repository document checking still reports 17 pre-existing link errors in 8
untouched historical files; changed/new documents are checked separately.
See the [document check](document-check.log) and [baseline check](document-baseline-check.log).
The [final stand readback](post-proof-stand-state.json) confirms both original
services inactive/successful with zero restarts and approximately5.969TB free.
Its [read-only script](post-proof-readback.py) reads no raw payload.

This confirms byte custody for one retained capture and the exercised software
failure boundaries. It does not establish whole-matrix compression ratios,
full campaign time/space feasibility, malicious-root/power-loss hardware
integrity, independent raw backup, scientific access/sealing trust or production
admission. No deletion or working-copy release is authorized. Final horizon,
covariance, count/precision and resource freezes, custody/access integration,
readiness and separate execution authority remain required. See the
[Stage18 preparation plan](../../../STAGE18_PREPARATION_PLAN.md).
