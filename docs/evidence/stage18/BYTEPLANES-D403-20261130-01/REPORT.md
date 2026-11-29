# D403 byte-plane compression proof and revised resource forecast

**PASSED:72 original primary archives/18 contexts,26,696,930,576 canonical
bytes,549.746s (9m10s) on the stand.** Every original physical/canonical hash,
frame checksum, footer, EOF, identity and file epoch matches. Every candidate
block reconstructs exactly at both levels3/7, including arbitrary values and
retained FULL outcomes. No raw data/container file is written or transferred;
no source generation, research measurement, hardware change or namespace use
occurs. Historical originals and failed evidence remain preserved.

## Implemented slice and measured result

The separate [native transform](../../../../tools/stage18_byteplanes_native_v1.cpp)
and [Python reference/wrapper](../../../../tools/stage18_byteplanes_v1.py)
transpose each column's uint64 bytes into eight byte lanes after the existing
clock predictor and column/moddelta. Geometry determines the inverse, including
partial blocks. Every bit remains represented; no field is inferred from a
schedule/permutation or dropped. The old predictor/default codec and qualified
measurement executable are unchanged. The candidate is not an admitted durable
archive format. [Engineering contract](../../../decisions/0403-stage18-reversible-byteplane-compression-prototype.md).

| Complete72-archive comparison | Accounted container bytes | Compression calls only |
| --- | ---: | ---: |
| Historical D401 clock/moddelta, level7 |1,806,172,565 |173.785s |
| Historical D401 clock/moddelta, level9 |1,760,041,030 |234.636s |
| Byte planes, level3 |1,410,670,651 |24.010s |
| Byte planes, level7 |1,576,954,878 |95.561s |

Level3 is smallest for these inputs:21.90% below historical7 and19.85% below
historical9. Levels are not assumed monotonic. Sizes include actual payload,
explicit candidate image/implementation profile metadata and existing framing/
footer overhead; **no new durable container is published**. Baseline and
candidate times come from separate invocations, not a controlled speedup study.
The9m10s proof includes source verification and two candidate reconstructions,
not the entire production archival/analysis lifecycle.

[Actual comparison](stand-comparison.json), [summary](summary.json),
[source bindings](source-bindings.json), [body](probe-body.py),
[hash-bound launcher](probe-launcher.py), [progress](stand-progress.log) and
[aggregate reproducer](verify_comparison.py) bind all source/result identities.
Every decompressed candidate block passes native **and independent Python
byte-plane inverses**, followed by the unchanged native column/clock inverse.
The full output hashes equal the independently retained canonical originals.
This does not claim an independent Python reconstruction of the entire composed
clock/column codec or the joined-data lifecycle; those costs remain separate.

The same18 predeclared D397/D399 captures as D401 supply all four phase/worker
streams per context. Coverage is not all180 treatments, future long windows,
new source randomness or confirmation. Estimate10–15minutes, cap1200s,
CPU1050/1100s, address space512MiB and process-only CPU2 requested/verified
affinity were declared before collection of this software evidence.

## Verification and image continuity

Both [normal](native-normal-final.log) and [ASan/UBSan](native-asan-ubsan-final.log)
native checks pass6,702,725 assertions. The [five Python/native cases](python-final.log)
and all [12 registered Stage18 suites](stage18-regression.log) pass.
[Full repository format/protocol/schema-fixture/canonical checks](repository-checks.log),
[final scoped format](final-format.log) and [final static analysis](static-analysis-final.log)
pass. There is no new concurrency or measured-loop code change.

Initial build logs ([normal](build-normal.log), [sanitized](build-asan-ubsan.log))
retain two test-only narrowing diagnostics; corrected builds
([normal](build-dev-gcc16-corrected.log), [sanitized](build-asan-ubsan-gcc-corrected.log))
pass. The [initial static report](static-analysis.log) then identifies two
compile-time multiplication type warnings. Final source uses size_t literals;
[final normal](build-dev-gcc16-final.log) and
[final sanitized](build-asan-ubsan-gcc-final.log) builds/tests pass.
These are software preparation diagnostics, not research failures or reruns.

The long proof had already started before the static literal cleanup. Its exact
[native source snapshot](stand-byteplanes-native.cpp) and embedded image stay
bound. [Continuity evidence](image-continuity.json) and its
[reproducer](verify_image_continuity.py) compare the final image: every allocated
section's bytes/flags/address/size matches, excluding build-ID metadata; whole
ELF hashes differ. The source difference is only the compile-time expression
for the same4194304-byte bound. This does not pretend the images have one hash.
An additional [final-image stand check](final-image-smoke.json),
[launcher](final-image-smoke-launcher.py) and [log](final-image-smoke.log)
pass12 independent-reference geometry/direction cases in3.202s, with no archive
reads or file writes. The research services remain inactive/successful with
zero restarts. [Pre-study state/capacity](pre-study-stand-state.json).

## Remaining resource gap

[Exact worksheet](verify_budget.py) and [output](budget.json) retain the inactive
D402 proposal's8pilot+20/30/40 illustrative main-block scenarios, all180
settings and unchanged horizons/count requirements. They scale each observed
context/phase/worker cost using the same source counts, old run-ID widths and
source/control analogies as D402. **Every offered event is budgeted as accepted**;
losses do not earn storage credit. The784GiB workspace/scratch/reserve and6TB
quota remain unapproved Stage18 planning assumptions, not custody authority.

| Conditional level3 scenario | Archive bytes | Headroom after reserves |
| --- | ---: | ---: |
| Eight pilot blocks alone |1,517,802,814,225 |3,609,313,838,319 |
| Eight pilot +20 main blocks |5,312,309,849,787 |−185,193,197,243 |
| Same8+20, primary costs inflated10% |5,816,682,255,337 |−689,565,602,793 |
| Same8+20, primary costs inflated25% |6,573,240,863,662 |−1,446,124,211,118 |

Observed available space after illustrative reserves is5,127,116,652,544B.
The base8+20 analogy improves from D401's6.574TB to5.312TB, but still **does not
fit**, before unqualified filesystem/custody/index/entropy effects or larger
scientifically required main counts. At30/40 main blocks, the base analogies
are7.210/9.107TB. This is not a lower bound on future lossless representations.

Compression-call-only proxies at3 are6.97h for the pilot and24.40h for8+20;
unchanged warmup/measurement/recovery components are26.689h and93.411h.
These omit source preparation, full independent/durable reconstruction,
publication, control parsing, dependence analysis, access/restoration and other
costs. No concurrency gain, whole-campaign ETA or7-day-cap feasibility is
established. The earlier D392 full-custody overhead analogy is not replaced by
this narrower proof.

## Next step and authority

Further lossless compression/custody and lifecycle qualification are needed.
Do not reduce scientific coverage, effective-count gates, preserved evidence
or reserves merely to turn this conditional deficit into a fit. Integrating a
candidate requires an explicit versioned envelope/reader and durable corruption,
interruption/reopen, quota and complete reconstruction tests before admission.

[D402](../../../decisions/0402-stage18-eight-block-pilot-design-proposal.md)
remains **PROPOSED**, with exact review bytes unchanged. Its numerical/phase
decision still needs owner approval before affected scientific implementation.
The active scientific profile remains unchanged. No measurements are active;
Stage17 is complete and Stage18 execution stays blocked by scientific, budget,
empirical/native, custody and access/readiness requirements.

Changed/new Markdown links pass. [Global](document-check.log) and
[baseline comparison](document-baseline-check.log) retain17 pre-existing errors
in eight unchanged historical files. [Evidence hashes](evidence-manifest.json).
