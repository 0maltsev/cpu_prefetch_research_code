# D404 reversible zigzag compression: complete retained-byte proof

**PASSED: 72 original primary archives across 18 contexts, 26,696,930,576
canonical bytes, 410.474 seconds (6m50s) on the stand.** All source physical
and canonical hashes, frame checksums, footer/EOF identities and original
file epochs match. Every candidate block agrees with independent Python
zigzag/byte-plane forward and inverse implementations and reconstructs the
original complete canonical hash. Retained FULL/error values remain unchanged.

No research measurement, source generation, hardware change, namespace use,
archive publication, raw transfer or data-file write occurs. Research services
remain inactive/successful with zero restarts. Existing default codecs,
historical originals and failed evidence remain unchanged.

## Implemented change and verification

The [native mapping](../../../../tools/stage18_zigzag_byteplanes_native_v1.cpp)
and [independent reference/wrapper](../../../../tools/stage18_zigzag_byteplanes_v1.py)
apply an unsigned 64-bit bijection to existing column/moddelta words, followed
by byte planes. Small negative differences map near zero, but the mapping
preserves every possible word, padding byte and sentinel without interpreting
or inferring an observation. There are no source/schedule dependencies.
[Engineering contract](../../../decisions/0404-stage18-reversible-zigzag-byteplanes.md).

The native image is separate, explicitly hash-bound/sealed and not linked into
the measured worker. Its fixed bounds are 4 MiB, 8192 rows and whole uint64
columns; null/wrapping/overlapping nonempty buffers and invalid directions or
geometry are rejected before access. It performs no allocation or I/O. Python
validates exact types and deadlines without fallback. Unsigned arithmetic keeps
all extreme values defined. The reference instead operates on packed byte lanes
with arbitrary-precision integers, checked against a scalar magnitude oracle
and explicit extreme-word goldens.

The [normal](native-normal.log) and [ASan/UBSan](native-asan-ubsan.log) native
executions each pass **6,702,725 checks**. All [six Python/native cases](python-native.log)
and [14 registered Stage18 suites](stage18-regression.log) pass. The
[normal build](build-dev-gcc16.log), [sanitized build](build-asan-ubsan-gcc.log),
[static analysis](static-analysis.log) and
[repository format/protocol/schema-fixture/canonical checks](repository-checks.log)
pass. No new concurrency or measured-loop behavior requires a TSan/codegen rerun.

## Screening result and complete proof

The first finite screen passed in 25.158 seconds. It verifies complete original
physical/frame hashes for all 72 archives but decodes only the first, middle and
last blocks: 216 blocks and 225,760,528 canonical bytes. Same-block level-3
payload falls from 12,071,209 to 10,465,394 bytes (13.30%). The screen explicitly
does not recompute complete current canonical hashes or establish a campaign
ratio. [Screen output](sample-comparison.json), [body](sample-body.py),
[launcher](sample-launcher.py), [progress](sample-progress.log),
[executed reference snapshot](sample-zigzag-reference.py) and
[initial four reference tests](python-reference.log) retain that limited scope.
The later public module adds the native wrapper; its full-proof bytes are
separately bound, with no claim that both source snapshots have one hash.

The subsequent complete proof uses the exact same 72 D403 originals, all four
phase/worker streams for every predeclared D397/D399 context. It processes every
block and verifies full physical/canonical sources and all reconstructed bytes.
The native library used on the stand is the exact image tested locally:
SHA256 `317390e9a5b7398a76c8e8239f1fefb9218dd4c7fef9cc060b8974197c248f37`.

| Complete 72-archive result | Accounted container bytes | Compression calls only |
| --- | ---: | ---: |
| D403 byte planes, level 3 | 1,410,670,651 | 24.010 s |
| D404 zigzag + byte planes, level 3 | 1,214,957,629 | 19.339 s |

Accounted size falls **13.87%** versus D403 level 3. It includes explicit new
codec/image/implementation metadata and existing frame/footer overhead. The
candidate is not a published durable container or production profile. Times
come from separate invocations, not a controlled speedup comparison; compression
calls and this read-only proof do not measure the complete production lifecycle.

[Full result](stand-comparison.json), [summary](summary.json),
[source bindings](source-bindings.json), [body](probe-body.py),
[hash-bound launcher](probe-launcher.py), [progress](stand-progress.log) and
[reproducer](verify_comparison.py) preserve exact identities. The proof also
records the before/after filesystem observations and final service state.
Before launch, the estimate was 6–10 minutes with a 1200-second wall cap,
1050/1100 CPU seconds, 512 MiB address space and process-only requested/verified
CPU 2 affinity. The screen had its own 1–2 minute estimate, 240-second wall cap
and 210/220 CPU-second limit. Neither is an experimental operational window.

Independent Python agreement here covers the new zigzag/byte-plane operations;
the subsequent column/clock inverse is the unchanged native implementation.
The original canonical identity is independently retained. This is not a
claim of independent reconstruction of the entire composed archival/joined
lifecycle. That production verification cost remains to be qualified.

## Revised conditional storage and time worksheet

[Exact reproducer](verify_budget.py) and [output](budget.json) retain D402's
inactive eight-block pilot proposal and illustrative 20/30/40 main-block
scenarios. All 180 settings, candidate horizons, final-count rules and old
run-ID widths are unchanged. Costs are scaled per context/phase/worker from
complete retained files. Every offered event is budgeted as accepted; no loss
credit is used. The old source-sharing/control analogies remain unqualified.

Illustrative available archive space is **5,127,116,513,280 bytes**, the smaller
of a 6 TB quota and the minimum observed before/after free space less 784 GiB
of workspace/scratch/reserve. These are planning assumptions, not an approved
Stage18 custody/resource policy.

| Conditional level-3 scenario | Archive bytes | Headroom after reserves |
| --- | ---: | ---: |
| Eight pilot blocks alone | 1,316,435,292,895 | 3,810,681,220,385 |
| Eight pilot + 20 main blocks | 4,607,523,525,130 | 519,592,988,150 |
| Same 8+20, primary costs inflated 10% | 5,041,417,298,214 | 85,699,215,066 |
| Same 8+20, primary costs inflated 25% | 5,692,257,957,840 | −565,141,444,560 |
| Eight pilot + 30 main blocks, base | 6,253,067,641,247 | −1,125,951,127,967 |
| Eight pilot + 40 main blocks, base | 7,898,611,757,365 | −2,771,495,244,085 |

The base 8+20 forecast now fits arithmetically, improving from D403's 5.312 TB
and 185 GB deficit to **4.608 TB and 520 GB headroom**. The 10% primary-cost
sensitivity also fits, with only 86 GB headroom. The 25% case and larger main
counts do not fit. No sensitivity factor bounds future entropy or all omitted
filesystem/custody/index costs. No final scientific count or whole storage
budget is admitted. Coverage is one old capture per context, not every treatment
or fresh longer-window data; do not reduce scientifically required counts to fit.

Serial compression-call proxies are 5.70 hours for the proposed pilot and
19.95 hours for 8+20, excluding all other work. The unchanged warmup/measurement/
recovery components are 26.689 and 93.411 hours. Source preparation, complete
independent/durable readbacks, publication, control/dependence analysis,
access/restoration and other costs remain unqualified. No concurrency gain,
all-in ETA or feasibility under D402's proposed seven-day pilot cap is established.

## Next required work and authority

Qualify a versioned durable archive profile/reader with corruption, interruption,
reopen, quota and complete independent reconstruction tests, then measure the
full archival/analysis lifecycle and bind the prospective native/source/memory
contracts. A base storage fit does not activate the codec or permit collection.

[D402](../../../decisions/0402-stage18-eight-block-pilot-design-proposal.md)
remains proposed; its exact review bytes and the active scientific profile are
unchanged. Its numerical/phase decision still requires owner approval before
affected scientific implementation. Independent access/review, exact budgets,
new-stage custody, readiness and separate execution authority remain required.
Stage17 stays complete. No Stage18 scientific run is active or started here.

Changed/new Markdown links pass. The [global check](document-check.log) and
[baseline comparison](document-baseline-check.log) retain 17 pre-existing errors
in eight unchanged historical files. [Evidence hashes](evidence-manifest.json).
