# D391 native storage and complete-capture reconstruction proof

The next Stage18 storage substep passes: native primitives match the D390
reference, and all primary archives of one retained capture roundtrip at block
and full-file level. Its two joined streams reconstruct exactly from retained raw
primaries. **No new research measurement, qualification invocation, archive
deployment, original-data write or deletion occurred.**

## Native component

The [isolated native implementation](../../../../tools/stage18_archive_predictor_native_v1.cpp)
and unchanged D252 inverse form a separate shared library, never linked into
the measured worker. The [wrapper](../../../../tools/stage18_archive_predictor_native_v1.py)
uses an explicitly supplied hash-bound/sealed image with no path search or
fallback. Its ELF needs libc only. The image SHA256 is
`06a35d983b3f86f9361b2ea5faca7c109a571697e4e2083139569c1c0d809be6`.

593 native checks pass normally and with ASan/UBSan. They include independent
goldens, arbitrary bytes/wraps, actual FULL sentinel flags, disjoint unaligned
buffers, the4MiB/8192-row bounds, malformed geometry and rejected pointer
ranges/metadata aliasing. Five Python parity/image tests and seven streaming
reconstruction tests pass. All five registered Stage18 suites pass, including
the earlier18 Python cases. See [CTest](ctest-final.log),
[sanitizer result](asan-final.log) and [development checks](python-development-checks.log).
The [strict sanitizer execution](strict-sanitizer-check.log) also passes all593
checks with halt-on-error enabled. LeakSanitizer stays disabled as required
by the managed ptrace environment.

Targeted static analysis and format/protocol/schema-fixture/canonical checks
pass. Initial size-type diagnostics and intentional invalid-address test
diagnostics were corrected and retained in the initial logs. The three
test-only `performance-no-int-to-ptr` annotations explain the deliberate
forged addresses; production checks were not disabled. Timed-worker codegen
was not rerun because no timed worker or its linked libraries changed.

## Same-frame stand timing

The [native frame probe](native-frame-probe.json) uses the exact eight archive
name/block pairs from D390. Candidate byte sizes and reconstruction outcomes
remain the same. Predictor plus forward-column elapsed time is0.007234736s,
versus0.348895182s for the Python reference, about48.2times lower in this small
sample. The entire probe is1.540s. These are cold component timings, not a
queue-performance claim or a complete archive/campaign ETA.

## Complete retained capture

The [full-capture probe](full-capture-probe.json) completed in49.133798907s
against original capture ordinal0. It had a600s wall cap,540/550CPU-second
limits and512MiB address-space limit. Own-process CPU2 affinity was both
requested and verified. Originals were opened read-only; filesystem stamps
and full physical/canonical hashes were checked against the source graph.

| Verified quantity | Actual result |
| --- | ---: |
| Complete primary source archives |4 |
| Canonical primary rows |15014284 |
| Archive blocks roundtripped |1834 |
| Canonical primary bytes |2222380392 |
| Original compressed payload bytes |287424600 |
| Candidate payload +8-byte origin/frame |126473909 |
| Warmup joined rows |6248428 |
| Measurement joined rows |1252055 |
| Total reconstructed joined bytes |1800115920 |

The candidate payload reduction is about56.0% at level3. The figure counts
per-frame origin metadata but is not a published archive size: a complete
versioned container/header/provider is still required. Forward transformation
is1.308s and compression calls4.185s across the capture; the whole49.134s also
includes source verification, inverse checks, streaming row reconstruction and
joined hashing. Do not add interleaved source lifetimes as independent timings.

Each source's complete physical SHA256 and canonical SHA256 match the
authenticated original. Every new frame reconstructs byte-for-byte. Warmup
and measurement joined output sizes and complete SHA256 values each match
the original published joined artifact. All joined bytes were streamed and
hashed in memory; no joined cache or new archive file was written.

The [joined reconstruction primitive](../../../../tools/stage18_join_reconstruction_v1.py)
is explicitly not a scientific validator. It authenticates no source on its
own and grants no status/authority. The outer probe verifies source bindings,
consumes both streams through full file/hash checks and only then accepts the
expected joined bytes. No quantile, effective-count or treatment effect was
recomputed, and the original pilot's FULL/low-count outcomes stay unchanged.

## Remaining storage gates

This proof covers one retained capture and a specific implementation; it is
not a whole-matrix compression bound or a final long-window quota forecast.
There is no admitted durable archive format, source-reference recipe/custody
provider or working-copy release workflow. Those must enforce authenticated
origin metadata, pinned immutable dependencies, complete reconstruction,
access sealing, retention and capacity before any release. **All historical
raw, joined and failed evidence remains retained.**

Nonprimary schedule, node-order and control objects keep their existing codec
and custody. No input deduplication or garbage collection occurred. The
[post-proof readback](post-proof-stand-state.json) confirms both completed
services remain inactive/dead with exit0 and zero restarts. New documentation
links pass; [the full link check](document-check.log) retains17 pre-existing
errors in eight unchanged historical documents, verified by
[the baseline comparison](document-baseline-check.log).

Stage18 still needs that storage integration, a prospective stable horizon,
legitimate repeated-block covariance, final precision/counts/budget and
independent review/access/execution authority. D388/D389 and the multi-day
planning preference remain accepted; no operational window has begun.
See [D391](../../../decisions/0391-stage18-native-storage-and-joined-reconstruction-proof.md)
and [the updated plan](../../../STAGE18_PREPARATION_PLAN.md).
