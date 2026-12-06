# D407 separate native reference inverse and explicit v3 software profile

**PASSED on the stand in 343.392 seconds (5m43s), including 105.316 seconds
of extra full Python qualification.** Excluding that additional qualification
stage, the comparable retained-capture proof takes **238.077 seconds (3m58s)**,
versus D405's 499.463 seconds in its separate invocation. All original/new
canonical and physical hashes match, including both joined identities after
reopening. A fresh process also passes metadata replay and complete three-way
readback in 10.805 seconds. No research measurements or historical-data changes.

## Implemented and verified independence

The [new native inverse](../../../../tools/stage18_reference_decoder_native_v1.cpp)
is compiled from only its own source. It gathers zigzag byte lanes directly
into cumulative column sums and restores clock pairs separately. It calls or
links no existing predictor/column/zigzag inverse. [Linkage evidence](native-linkage-final.log)
records its dynamic dependencies and exported symbol. The original native
decoder chain remains unchanged; both paths must reconstruct the same complete
canonical identities. Shared zstd/framing/hash helpers remain explicit.

The [sealed image owner](../../../../tools/stage18_reference_decoder_v1.py)
requires exact image bytes/hash, retains a sealed memfd and validates bounded
geometry, metadata and deadlines without image search or fallback. The kernel
has no allocation, I/O or mutable shared state; it preserves arbitrary uint64
values, wrapping clocks, prefix bytes and FULL/error evidence. Its factor1000
is the archive's fixed clock-pair mapping, not a hardware frequency.

The [v3 codec](../../../../tools/stage18_cold_archive_v3.py) uses distinct magic,
footer, schema and a profile binding the reference image/source. Backend
`native` uses the old native chain; `reference` uses the separate combined
implementation. `python-reference` retains the original complete Python
inverse for explicit qualification. Existing v1/v2 files, constructors/defaults
and historical containers remain unchanged. There is no automatic migration,
format detection, fallback or scientific gate change.

The [software Store](../../../../tools/stage18_cold_store_v1.py) explicitly
accepts v3 alongside its existing types, preserving quota/ownership checks,
scope/identity bindings, fsync, both complete precommit inverses, append-only
publication and interrupted-intent retention. This is a new explicit software
profile, not a silent change to v2's Python-verification contract. No release,
custody exception or execution authority is granted. Independent implementation
is not a claim of statistical independence or compiler-failure immunity.

## Local evidence

- [Native normal](native-normal-final.log) and [ASan/UBSan](native-asan-ubsan-final.log):
  296 checks pass, covering original-forward roundtrips, arbitrary/wrapping
  words, workers/prefixes, partial/maximal geometry, explicit byte golden,
  rejection before access and guard/source preservation.
- [Four Python/native cases](python-reference.log) and the registered regression
  rerun verify the full original Python inverse on arbitrary encoded words and
  extreme origins, image seals/hash/ABI rejection, valid loading after rejection,
  metadata/deadline failures and empty geometry.
- [47 v3 custody/fault cases](python-v3-corrected.log) and all
  [18 Stage18 suites](stage18-regression.log) pass, including cross-version
  refusal, both workers, partial blocks, three-backend byte agreement, reference
  substitution/corruption, full primary interruption and all inherited custody
  failure/reopen cases.
- [Final static analysis](static-analysis-final.log) and
  [format/protocol/schema-fixture/canonical checks](repository-checks-final.log)
  pass. [Normal](build-dev-gcc16-final.log) and
  [sanitized](build-asan-ubsan-gcc-final.log) builds pass. No measurement code or
  concurrency changes require worker-codegen/TSan qualification for this slice.

The [initial v3 test log](python-v3.log) retains one inherited fixture's old
magic expectation; the corrected v3-specific assertion passes without a format
behavior change. The [initial static diagnostic](static-analysis.log) flags
adjacent positional C ABI worker/origin arguments. A scoped annotation documents
their fixed ABI order and the keyword-only validated public Python interface.
The final source/image is rebuilt and tested before the stand proof; there is
no source/image drift during execution. Initial [normal](build-dev-gcc16.log),
[sanitized](build-asan-ubsan-gcc.log), [native](native-normal.log),
[sanitizer](native-asan-ubsan.log), [format/protocol](repository-checks.log) and
[linkage](native-linkage.log) outputs remain retained with their actual scope.

## Full durable proof and fresh process

The same complete signed D386 capture0 as D405 supplies four primary streams,
2,222,380,392 canonical bytes and both independently retained joined hashes,
1,800,115,920 canonical bytes. Every original source/frame/footer/EOF and file
epoch is verified. All four v3 archives publish after both native inverses;
each additionally passes the original full Python inverse. Two joined recipes
publish after both reconstructions. Both original joined identities pass both
native backends after closing/reopening, with unchanged charge and no pending
transactions. This reassesses no scientific validity or statistics.

The new retained stand-only store is
`/home/omaltsev/stage18-d407-software-0710tdub/store`. Four containers total
**75,331,563 bytes**; allocated charge is **75,456,512 bytes**, including custody
metadata. There are two joined recipes and zero joined payload files. Limits:
4GiB quota,16GiB free reserve,2GiB/object,256 entries on the original filesystem.
Historical data and failed evidence stay retained; no raw data returns to PC.

Before launch: estimate4–7minutes including the extra Python pass,900s wall cap,
780/840 CPU seconds,1GiB address space and process-only requested/verified CPU2.
Both research services remain inactive/successful with zero restarts.
[Full proof](stand-proof.json), [summary](summary.json), [bindings](source-bindings.json),
[body](probe-body.py), [hash-bound launcher](probe-launcher.py),
[progress](stand-progress.log) and [reproducer](verify_proof.py).

A separate fresh process replays all six committed references and completely
reads the smallest primary archive (160,263,040 canonical bytes) with all three
backends. Every hash matches and charge stays unchanged; no data is written.
This is fresh-process evidence for one complete object, not a power-loss test
or a repeat of all joined data. Estimate20–60s,180s cap; actual10.805s.
[Inputs](fresh-process-input.json), [body](fresh-process-body.py),
[launcher](fresh-process-launcher.py), [result](fresh-process-proof.json) and
[log](fresh-process-progress.log).

## Timing result and next bottleneck

| Exclusive top-level stage | Seconds |
| --- | ---: |
| Four durable primary publications, including source conversion/both inverses |60.057 |
| Four additional complete original-Python qualification reads |105.316 |
| Two joined recipe publications, including both reconstructions |84.283 |
| Four complete joined readbacks after reopening |93.425 |
| Other setup/metadata/exit work |0.312 |

Excluding the extra Python qualification, proof time is238.077s versus
D405's499.463s, an observed52.3% reduction. Each native backend completes12
reads/6,667,141,176 canonical bytes. The separate reference's active time is
**43.740s**, versus **304.629s** for D405's Python reference; the existing native
path takes43.035s here. These are separate invocations, not a controlled
performance or generalized speedup claim.

Unchanged joined processing and stage overhead outside decoder calls take
**119.450s, about50.2% of the core proof**. Encoding plus original source
conversion takes31.131s. Native/reference active times and encoding are nested
within the stage totals and must not be added to them. Extra Python-oracle
active decoding is99.635s within its105.316s qualification stage. Timers exclude
suspended generator intervals, so joining work is not counted as decoder time.

The [exact timing reproducer](verify_lifecycle_costs.py) and
[output](lifecycle-costs.json) retain explicitly conditional one-capture analogies:
about20.76 serial days for publication transactions across D402's proposed pilot
volume, or34.24days for repeating the core proof including extra reopening.
Neither is a production ETA, necessary lower bound, future resource bound or
evidence that the seven-day pilot cap can pass. Contexts/entropy/row geometry,
future raw-source I/O and verification frequency differ; global inventory,
source preparation, controls/dependence analysis, access/restoration and actual
concurrency remain unqualified. Do not use these analogies to launch a run.

The next target is joined reconstruction, preserving accepted-ordinal
reconciliation, repeating-index validation, FULL handling and complete original
joined identities. No count/window, verification, retention or scientific
requirement is reduced to make the workflow faster.

## Stage18 state

[D402's accepted method](../../../protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-QHCB8-IMPLEMENTATION-v1.md)
remains implementation/software-qualification scope only. This proof selects
no production codec/custody policy, prospective scientific/native/source/memory
contract, full-family budget or empirical/access/readiness authority. D404's
4.61TB base storage analogy remains conditional. Stage17 stays complete; no
research measurement, source generation, operational window, hardware change,
data release or deletion occurs here. [Engineering decision](../../../decisions/0407-stage18-separate-native-reference-inverse.md).

Changed/new Markdown links pass. [Global](document-check.log) and
[baseline comparison](document-baseline-check.log) retain17 pre-existing errors
in eight unchanged historical files. [Evidence hashes](evidence-manifest.json).
