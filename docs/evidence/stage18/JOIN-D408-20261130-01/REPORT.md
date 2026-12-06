# D408: bounded native joined reconstruction

The complete retained-capture proof passes in **283.440 seconds**, including
133.687 seconds of extra full Python qualification. Excluding that extra check,
the core proof takes **149.753 seconds**, versus D407's 238.077 seconds: an
observed 37.1% reduction across separate invocations. All original primary and
joined hashes match. A fresh process passes a complete joined reconstruction
through all three backends in 30.706 seconds. No research measurements start.

## Change and preserved checks

The [native batch](../../../../tools/stage18_join_native_v1.cpp) and
[ABI](../../../../tools/stage18_join_native_v1.hpp) replace per-row Python joining
only under the [explicit v4 profile](../../../../tools/stage18_cold_archive_v4.py).
Primary serialization retains the v3 magic/schema; complete profile equality
also binds the joined image, source and reconstruction profile. Existing v1/v2/v3
codec implementations and the original Python joiner remain byte-identical to
D407. This is an explicit software provider, with no migration or default switch.

The batch checks run identity, producer sequence, accepted ordinal, repeating
index, FULL fields and all original 24 joined words. Nine timestamp differences
reject negative results. FULL consumes only producer input; output/consumer
backpressure resumes at the exact next event. Inputs are bounded to 4MiB and
8192 rows each, output to 4MiB and 4096 rows. Long UTF8 prefixes reduce only
output chunk size. Geometry/range/alias/overflow failures precede access or
counter changes; record failures may leave provisional output that is rejected.

The [stream adapter](../../../../tools/stage18_join_native_v1.py) verifies the
sealed SHA-bound image, actual ABI size/offsets, native progress, deadlines and
complete source EOF. Caller-owned live accessible buffers are required. Its
native kernel allocates nothing, performs no I/O and has no mutable global state.
[Linkage](native-linkage.log) records only libc and the two exported ABI functions.
The original Python implementation remains the independent joined oracle.

The [Store integration](../../../../tools/stage18_cold_store_v1.py) explicitly
accepts v4. Both native primary inverses use the same new joiner; the
`python-reference` backend uses the original full Python decoding and joining.
There is no claim of independent native join algorithms. All custody, dependency,
quota, fsync, precommit double reconstruction, complete hash, failed-intent and
no-release rules remain. [Decision and predeclared limits](../../../decisions/0408-stage18-bounded-native-joined-reconstruction.md).

## Local verification

- [Native normal](native-normal-accepted.log) and
  [ASan/UBSan](native-asan-ubsan-accepted.log): 26 checks each, including explicit
  golden output, FULL/backpressure, 8192-row batches, long prefixes, ordinal
  overflow, malformed records, guard preservation and ABI/alias rejection.
- [Python adapter](python-join-final.log): 12 cases, including original oracle
  checks, 17001 mixed events, arbitrary source partitions, 4097-row buffering,
  maximum UTF8 prefixes, EOF completion, progress tampering and image/ABI refusal.
- [V4 custody/fault tests](python-v4.log): 51 cases, including inherited custody
  failures, reopening, all three joined paths, v1/v2/v3/v4 profile refusal,
  source/image binding and propagated native/Python failures without fallback.
- [All 21 Stage18 suites](stage18-regression.log) pass. Final
  [normal build](build-dev-gcc16-accepted.log),
  [sanitized build](build-asan-ubsan-gcc-accepted.log),
  [static analysis](static-analysis-accepted.log), [format](format-accepted.log)
  and [format/protocol/schema-fixture/canonical checks](repository-checks.log)
  pass. No measured worker or concurrency behavior changes in this slice.

Initial [static diagnostics](static-analysis.log) identified the header guard
and forged-pointer test constant widths. The [second diagnostic](static-analysis-final.log)
identified another test-only width; these are corrected before the accepted
build/tests and stand run. Earlier build and test logs retain their actual scope.
No source/image changes follow the frozen stand bindings.

## Complete retained-data proof

The same signed D386 capture0 as D407 supplies four complete primary streams,
**2,222,380,392 canonical bytes**, and both original joined identities,
**1,800,115,920 canonical bytes**. Every source byte/hash/frame/footer/EOF and
file epoch is verified. Four archives publish after both native primary inverses;
two recipes publish after both native joined reconstructions. Both full joined
streams additionally match the original complete Python decode/join path. After
closing/reopening, both joined streams again match both native paths. All source
archives are fully read by the Python oracle; no joined payload file is written.

The retained stand store is
`/home/omaltsev/stage18-d408-software-4_2ix0sm/store`. Four primary containers total
**75,332,663 bytes**; allocated charge is **75,460,608 bytes**, including custody
metadata. Charge is unchanged by reopening. Historical/failed data remain on
the stand; no research raw data or private plan is transferred to this PC.

Predeclared estimate: 3–6 minutes including the extra Python oracle, with a 720s
wall cap, 600/660 CPU seconds, 1GiB address space, process-only CPU2 requested and
verified, 4GiB quota, 16GiB free reserve, 2GiB per object and 256 entries.
Both research services remain inactive/successful with zero restarts.
[Full proof](stand-proof.json), [progress](stand-progress.log),
[bindings](source-bindings.json), [body](probe-body.py), [launcher](probe-launcher.py),
[reproducer](verify_proof.py) and [verified summary](summary.json).

A fresh process replays all six committed references and completely reconstructs
the smallest joined recipe with `native`, `reference` and `python-reference`.
All three complete hashes match the original; charge stays unchanged and no
data files are written. This covers one complete recipe, not all data or power
loss. Estimate 30–90s, 180s wall cap, 150/160 CPU seconds, 1GiB and own CPU2;
actual 30.706s. [Input](fresh-process-input.json), [body](fresh-process-body.py),
[launcher](fresh-process-launcher.py), [proof](fresh-process-proof.json) and
[progress](fresh-process-progress.log).

## Timing and remaining work

| Exclusive top-level stage | Seconds |
| --- | ---: |
| Four primary publications, source conversion and both inverses | 59.873 |
| Two joined publications, both reconstructions | 40.251 |
| Two extra complete Python decode/join qualifications | 133.687 |
| Four joined readbacks after reopening | 49.316 |
| Other setup/metadata/exit work | 0.314 |

Joined processing and stage overhead outside decoder calls fall from D407's
119.450 seconds to **30.372 seconds**, now 20.3% of core time. Each native decoder
processes 12 complete reads / 6,667,141,176 canonical bytes: existing native
43.487s, separate reference 44.159s. The Python oracle decodes all four primary
archives once: 2,222,380,392 bytes / 101.368s active decoding within its 133.687s
joined qualification. Encoding with old source conversion takes 31.014s.
These nested timings must not be added to stage totals. This is a software
qualification comparison across separate invocations, not an empirical research
performance claim or a bound for unseen long-window data.

[Exact lifecycle calculation](verify_lifecycle_costs.py) and
[output](lifecycle-costs.json) retain conditional serial volume analogies: 14.40
days for publication transactions across the proposed pilot volume, or 21.53 days
for repeating the core proof with extra reopen checks. Neither is a production
ETA, necessary lower bound or resource upper bound. One retained context does
not qualify future entropy, geometry, raw-source I/O, concurrency or verification
frequency. The seven-day pilot cap has **not** passed a complete runtime budget.

The next preparation step is to define the complete prospective capture lifecycle
and its verification frequency, then qualify bounded concurrency and resources
against that lifecycle. Decoding is now the largest measured component of this
serial proof. Source/native/memory contracts, control/dependence analysis, global
custody/inventory, access/trust, restoration and the complete storage/time budget
remain required before readiness. Do not infer an ETA by multiplying this slice.

[D402 is approved for implementation/software qualification](../../../protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-QHCB8-IMPLEMENTATION-v1.md).
It is not pending owner reapproval. This work changes no scientific choice or
rate/count/window, starts no operational window and authorizes no collection,
working-copy release or hardware change. Stage17 remains complete.

Changed/new Markdown links pass. [Global document output](document-check.log) and
[baseline comparison](document-baseline-check.log) retain the existing historical
link defects separately. [Evidence hashes](evidence-manifest.json).
