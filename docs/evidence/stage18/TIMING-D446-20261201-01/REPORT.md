# D446 stand archive-component timing

The bounded retained-data software proof **passes in33.31s supervised**. Eight
original streams (790,649,218 canonical bytes) reconstruct exactly from their
historical archives, and both joined targets (600,710,880 bytes per sweep) match
through native and separately implemented reference reconstruction. Every source
archive's complete physical/canonical hash, framing, footer, EOF and epoch passes;
the eight original epochs remain unchanged afterward. No research capture runs.

| Observed component | Seconds |
| --- | ---: |
| Legacy reconstruction and staged-file fsync |6.22|
| New archive publication and fsync |7.16|
| Two complete fused verification sweeps |18.08|
| Native stream span within verification |8.85|
| Reference stream span within verification |9.20|
| Worker total, including its preparation |33.21|
| Supervised interval, excluding pre-unit check/upload |33.31|

Publication plus verification costs25.23s for this byte volume. The per-backend
stream spans cover first decoded byte through last completed stream, including
joined processing between yields; generator-inclusive counters overlap and must
not be summed as exclusive decoder times. All eight originals decode exactly
once in each sweep. The store charges35,401,728 bytes and18 entries; unreleased
staged originals remain charged at790,675,456 bytes. Peak RSS is90.80MiB, CPU time
31.67s, requested/observed affinityCPU2. This does not measure isolated scientific
performance or establish a production upper bound.

The predeclared estimate was3–6min after launch, with720s worker wall,600 CPU
seconds,1GiB AS,2GiB staging/object bounds,4GiB archive quota and16GiB free reserve.
One worker completed with wait status0 and was reaped; no timeout/retry occurred.
The parent uses parent-death SIGKILL and timeout kill/reap. All52 enumerated
research services were inactive or historically failed with MainPID0 before and
after. The same boot and actual Python3.14.4 were observed. No MSR, CPU isolation
or experimental-runner command was issued.

The fresh retained output is
`/home/omaltsev/stage18-d446-software-py85mjby`. The archive engine/source bundle
comes from clean revision11d48729e31884c246de022027f046d119dd4378. All1708 extracted
source files and the five explicit sealed codec/join images are hash bound before
imports/use; the stand's zstd image is separately pinned. Original data remains
under the D386/D233 namespaces. Only completion reports, code manifests and text
progress return to this PC. Raw staged copies, new archives and the source bundle
remain on the stand. Redundant PC package copies are released after exact hash
checks against the verified transferred bindings; reports and scripts remain.

This is byte/resource evidence for one historical capture. Its software execution
ordinal0 labels the replay; the input's historical ordinal remains1. Its synthetic
scope hashes cannot replace a D411 declaration or authorize a Stage18 run. The
private plan is not read or transferred here; the pinned D386 family/capture
reports supply the original archive graph. Original LE schedules are retained
as their actual bytes. Prospective BE dependency pinning, D444 full analysis,
quarantine/release/ACK, native/final-family/exit work and full campaign sizing are
outside this timed slice. Stage18's26h41m20s fixed windows/recovery lower bound
still excludes these other costs. No complete Stage18 ETA is qualified.

Stage17 remains complete. Stage18 remains unlaunched and BLOCKED. D442 removes
the independent-reviewer requirement. The immediate implementation work remains
admitted copy release and workspace credits before v2 ACK, native entry and final
custody, followed by whole-pilot source/layout/resources/runtime/clock/Q15/control,
masked access and exact clean release/readiness admission.
