# D405 durable version-2 archive software proof and lifecycle timing

**PASSED on the stand in 499.463 seconds (8m19s).** Four complete original
primary streams (2,222,380,392 canonical bytes) publish as durable version-2
archives after native and independent Python readbacks. Both original joined
identities (1,800,115,920 canonical bytes) reconstruct exactly before recipe
publication and through both backends after closing/reopening the store.
Every source/new physical and canonical hash matches. A subsequent fresh-process
check passes in 9.182 seconds. No research measurements or original-data changes
occur; both research services remain inactive/successful with zero restarts.

## Implemented software boundary

[Version-2 codec](../../../../tools/stage18_cold_archive_v2.py) uses distinct
`CP18AR02` magic, `CP18END2` footer, schema `/2` and an explicit image/code-bound
zigzag/byte-plane profile. It shares unchanged bounds, identities, compression
and predictor helpers with v1, while keeping separate framing write/read loops.
There is no automatic format detection/fallback. The original v1 codec file,
constructor/profile and historical archives remain unchanged.

The [software Store](../../../../tools/stage18_cold_store_v1.py) explicitly
accepts the original or v2 Codec. Scope/profile, immutable references, ownership,
quota, fsync, double independent readback, append-only commit and failed-intent
retention rules remain enforced. The new provider is explicitly selected for
this software proof; it is not a Stage18 production selection, custody exception,
working-copy release or measurement authority.

The [45 v2 cases](python-v2-final.log) include inherited corruption, dependency,
quota, interruption, fsync and reopening tests, plus cross-version/profile
refusal, both workers/partial blocks, image-binding failures, independent zigzag
corruption and interruption after a fully transformed primary frame. Original
v1 golden/profile cases remain covered. All [15 Stage18 suites](stage18-regression.log)
and [format/protocol/schema-fixture/canonical checks](repository-checks.log) pass.
Relevant native [predictor ASan/UBSan](predictor-asan-ubsan.log) and
[zigzag ASan/UBSan](zigzag-asan-ubsan.log) checks pass (593 and 6,702,725 checks).
Native source/images and measurement code are unchanged. The earlier
[44-case run](python-v2.log) also passed before adding the primary interruption case.

[Engineering contract](../../../decisions/0405-stage18-zigzag-durable-software-profile.md)
defines the scope, limits and prospective timing estimates.

## Exact retained-capture proof

The proof uses the same complete signed D386 capture0 as D392, with independently
retained original publication/validation hashes. It verifies every original
physical/canonical source, frame, footer/EOF and file epoch before accepting
new archives. Complete native and independent Python inverses cover the entire
clock/column/zigzag/byte-plane composition. Joined reconstruction retains the
original run identity, accepted-ordinal reconciliation and FULL handling; no
scientific validity or tail statistic is reassessed.

| Durable result | Value |
| --- | ---: |
| New primary archive files | 4 |
| New primary container bytes | 75,330,515 |
| D392 primary container bytes for the same originals | 126,654,248 |
| Size reduction versus D392 | 40.52% |
| Joined recipes / joined payload files written | 2 / 0 |
| Complete joined readbacks after reopening | 4 |
| Allocated store charge | 75,456,512 bytes |

The new private store is
`/home/omaltsev/stage18-d405-software-qfw1g__m/store`, on the original stand
filesystem. Its quota is 4 GiB, free reserve 16 GiB, object ceiling 2 GiB and
entry ceiling 256. All transactions finish without pending/uncommitted data;
charge and inventory stay unchanged after reopening. The qualification store
remains retained on the stand. No historical or failed data is deleted/released,
and no raw/joined payload is transferred to the PC.

Before launch, the communicated estimate was 8–12 minutes with a 1200-second
wall cap, 1080/1140 CPU seconds, 1 GiB address space and process-only requested/
verified CPU2 affinity. Actual runtime is within that estimate. These are finite
software-study bounds, not a pilot operational window or future resource budget.

[Full stand proof](stand-proof.json), [summary](summary.json),
[source/image bindings](source-bindings.json), [body](probe-body.py),
[hash-bound launcher](probe-launcher.py), [progress](stand-progress.log) and
[reproducer](verify_proof.py) preserve exact identities and outcomes.

The separate fresh process loads the same exact source/images/profile, replays
all six committed references and fully reconstructs the smallest primary object
(160,263,040 canonical bytes) with both backends. Both complete hashes match;
store charge and metadata stay unchanged. This strengthens fresh-process
reopening evidence but is not a power-loss test or a fresh repeat of every
joined stream. Estimate 20–60 seconds, cap 180 seconds; actual 9.182 seconds.
It writes no data. [Inputs](fresh-process-input.json),
[body](fresh-process-body.py), [launcher](fresh-process-launcher.py),
[result](fresh-process-proof.json) and [log](fresh-process-progress.log).

## Measured lifecycle costs and next bottleneck

| Exclusive top-level stage | Elapsed seconds |
| --- | ---: |
| Four primary publications, including source conversion and both readbacks | 146.697 |
| Two joined recipe publications, including both reconstructions | 171.032 |
| Four complete joined readbacks after reopening | 181.425 |
| Other setup/metadata/exit work | 0.310 |

The nested codec diagnostics measure only time inside generator `next`, excluding
suspended caller intervals. Each backend performs 12 complete archive reads,
decoding 6,667,141,176 canonical bytes across publication/reconstruction/reopen
passes. Native active reads take **43.122 seconds**; independent Python reads
take **304.629 seconds (61.0% of the full proof)**. Joined processing and stage
overhead outside those decoder calls take **120.180 seconds (24.1%)**. Encoding
plus original source conversion takes **30.763 seconds (6.2%)**. These diagnostic
figures are nested within the top-level stages and must not be added to them.

The next optimization target is independent verification and joined processing.
Smaller compressed files do not by themselves solve this serial lifecycle cost.
No verification, hash, retention, failure or scientific gate is relaxed here.
Timing runs are separate invocations, so the similar D392/D405 total runtime
is not a controlled speedup/regression comparison.

[Timing reproducer](verify_lifecycle_costs.py) and [exact output](lifecycle-costs.json)
retain the inactive D402 volume assumptions. A deliberately explicit linear
single-capture analogy gives about **45.69 serial days** for the eight pilot
blocks' primary/joined publication transactions, or **71.82 serial days** for
repeating this entire qualification proof, including its extra reopened passes.
Neither is a production ETA, necessary lower bound or future resource upper
bound. Source conversion differs from future raw input, contexts/entropy and
row geometry vary, repeated qualification passes are not all recurring work,
and no concurrency is credited. These numbers expose unresolved cost rather
than establish an operational estimate. Source generation, control/dependence
analysis, prospective/global inventory, access/restoration and whole-family
limits are still unqualified. The proposed seven-day pilot cap is not admitted.

## Stage18 plan and authority

This completes the retained-capture durable software slice. D404's separate
72-archive mapping proof and conditional 4.61 TB base / 5.04 TB at +10% primary
size forecast remain conditional; this one-capture test does not qualify every
future setting, count, memory budget or archive entropy. Larger counts and the
+25% scenario still exceed the illustrative storage allowance. Existing stand-only
Stage17 custody permissions are not silently extended to a Stage18 campaign.

Next: accelerate and requalify independent decoding/joined reconstruction while
preserving complete byte/hash checks, then measure the prospective full workflow
and integrate exact native/source/memory/global resource and access contracts.
[D402](../../../decisions/0402-stage18-eight-block-pilot-design-proposal.md)
remains proposed with exact owner-review bytes unchanged; its numerical/phase
decision still precedes affected scientific implementation. No active scientific
profile, Stage17 result, hardware setting or research run changes. Stage17 stays
complete; Stage18 collection remains blocked by its remaining readiness gates.

Changed/new Markdown links pass. [Global](document-check.log) and
[baseline comparison](document-baseline-check.log) retain 17 pre-existing errors
in eight unchanged historical files. [Evidence hashes](evidence-manifest.json).
