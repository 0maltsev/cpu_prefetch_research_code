# D390 read-only storage feasibility and lossless predictor proof

The owner-approved Stage18 target is the shortest feasible multi-day campaign
using existing storage. This packet contains software compression timing on
existing stored frames, **not new research measurements**, qualification or
archive-profile deployment. Original archives and joined outputs are unchanged.

## Metadata finding

The original family report and all180 publication/capture-validation bindings
were checked before summing joined metadata; no joined binaries were read.

| Original pilot phase | Accepted rows | Joined bytes |
| --- | ---: | ---: |
| Warmup |751530276 |180367266240 |
| Measurement |150325765 |36078183600 |
| Total |901856041 |216445449840 |

These are240-byte rows. Assuming unchanged accepted-event rates and20 blocks,
a hypothetical uniform200-second measurement window would imply about
147.920TB of uncompressed joined output, in addition to the earlier30.198TB
raw-archive analogy. These are conditional projections, not chosen horizons,
guaranteed sizes or admission budgets. Retaining joined binaries unchanged
therefore has to be addressed separately from raw compression. No joined
working copy or historical evidence has been removed.

## Baseline frame-level compression check

The first [bounded probe](baseline-storage-probe.json) read1288682 compressed
payload bytes across eight original frames, including node-order data and
three primary phase/worker classes. Higher zstd level19 saved18.53% versus
the original compressed bytes but used1.263s of compression-call elapsed time versus0.0301s
at level3. This mixed sample is not a representative whole-capture forecast.
It reconstructed every sampled payload and wrote no archive.

## Paired primary-frame predictor check

The second [bounded probe](predictor-storage-probe.json) covers exactly two
blocks in each class: WARMUP/MEASUREMENT × producer/consumer. It reads1539557
compressed payload bytes and completes in3.838s on CPU2. The actual shared
library is zstd1.5.7, SHA256
`060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80`.
The experimental predictor source SHA256 is
`0622f6b93e1217a857f026274007596709a2278716ea1e7f189580cde543d7eb`.

Every baseline level3 frame is byte-identical to its original. Every candidate
roundtrips to the original canonical block SHA256. The table includes8 bytes
of predictor-origin metadata per candidate frame.

| Paired variant | Encoded bytes | Reduction from original | Compression calls only |
| --- | ---: | ---: | ---: |
| Original columns/moddelta, level3 |1539557 |0% |0.0343s |
| Clock predictor + columns/moddelta, level3 |745612 |51.57% |0.0197s |
| Clock predictor + columns/moddelta, level9 |675966 |56.09% |0.1005s |
| Clock predictor + columns/moddelta, level19 |583809 |62.08% |0.9814s |

Python prediction plus its forward column transform costs another0.349s
across the eight samples. Those costs exclude other reconstruction checks,
original custody replay, inventory, file hashing, durability and platform
release work. Do not infer an archive speedup or a whole-run ETA from the
compression-call column. No deployed format/profile supports this predictor
yet, and the sampled ratio is not a capacity guarantee.

The source, exact in-memory launcher, baseline probe and output are retained
with hashes for reproduction. The scripts cap their own software work at60s,
50CPU-seconds/55hard and512MiB virtual memory, and use read-only original file
descriptors with source-stamp/frame-hash checks. Only reports and code are
transferred to the PC; original payload bytes stay on the stand.

## Verification and remaining work

The [candidate source](../../../../tools/stage18_archive_predictor_v1.py) and
[nine new tests](../../../../tests/test_stage18_archive_predictor_v1.py) pass in Python development mode. Independent producer/consumer
goldens, invalid-clock residuals, arbitrary bytes, FULL sentinels, modulo
wraps, maximum8192-row blocks and input/metadata bounds all pass. The new
registered CTest test and existing nine-case pilot metadata audit pass; see
[CTest output](ctest.log). Protocol, schema-fixture, canonical and format checks
pass; see [registered checks](registered-checks.log). No native measurement,
old codec/admission or imported protocol was changed. Native sanitizer/codegen
reruns are not applicable to this Python-only candidate.

The [post-probe stand observation](post-probe-stand-state.json) confirms both
completed services remain inactive/dead with exit0 and zero restarts. All new
documentation links pass; the full documentation check retains17 pre-existing
errors in eight byte-identical historical documents. See the
[full output](document-check.log) and [baseline proof](document-baseline-check.log).

Next, qualify a complete-capture cold implementation and a joined-data
retention/reconstruction strategy, then prove a finite resource/time budget
for the prospective horizon/covariance work. Horizon/stability, repeated-block
covariance, final precision/counts, independent review/access and actual
admission remain open. Stage17 stays complete. No new operational window or
scientific run has started. [Engineering decision](../../../decisions/0390-stage18-experimental-lossless-clock-predictor.md).
