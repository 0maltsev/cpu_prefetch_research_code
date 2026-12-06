# D409: complete cold-capture lifecycle and bounded workers

The retained-data software qualification passes: one serial lifecycle for
capture0, followed by two isolated lifecycles for captures0/1. The serial trial
takes **329.586 seconds**, and the two-worker trial
**335.269 seconds**. All eight original artifacts and
both joined identities match in every lifecycle, including Python qualification
and complete reopening. Capture0's serial/concurrent canonical identities agree.
No experimental measurements or scientific source generation occur.

## Implemented scope

The [driver](../../../../tools/stage18_capture_cold_lifecycle_v1.py) requires all
eight original roles before creating a private root: four primary streams,
control, node order and both schedules. It validates run/phase, source/context/
parent and joined geometry bindings; each source factory is consumed once.
The three source payloads retain separate original-identity recipes. All13
publications per lifecycle use the existing Store without changing any codec,
transaction, ownership, receipt, dependency or complete-hash rule.

Both complete primary inverses remain mandatory before archive publication;
both complete joined reconstructions remain mandatory before recipe publication.
There are exactly six additional Python qualification paths per lifecycle:
both full joined streams, covering all four primary inputs, and the other four
originals. Closing/reopening then checks all eight originals and both joined
identities through both native/reference paths: twenty complete reads. No
verification frequency is reduced between serial and concurrent trials.
Separate capture stores duplicate their source payloads; every duplicate is
charged. D404's conditional shared-source campaign forecast does not apply
directly to this isolated-store proof. A future production sharing/shard design
needs its own complete custody and resource qualification.

The outer byte record is `capture-bytes.json`, with `status=VERIFIED_BYTES`
and an explicit requirement for an owned-worker completion and successful exit.
It never grants completion from file presence, including after a failed sync.
The [parent pool](../../../../tools/stage18_cold_qualification_pool_v1.py) requires
verified READY, gate release, bound DONE, zero wait status and a fresh complete
manifest hash. It accepts the explicit4MiB manifest bound with strict canonical
JSON parsing. All authorities remain false; this is byte/custody qualification,
not schedule/control semantics, raw scientific validation or D402 analysis.

## Ownership and resources

The sole-threaded parent forks at most two children. Each has a distinct private
capture/store tree, a new session, verified SIGKILL on parent death, finite
AS/CPU/file/core limits and one requested/verified CPU. Signals are masked
through fork/PID registration, so descriptor setup failures cannot orphan an
unregistered child. Individual deadlines apply only while each worker remains
pending; the batch also has its own deadline. Failure stops the batch, kills
owned live children and waits up to5s, reporting any unreaped PIDs. No automatic
retry, transaction repair, cross-store sharing or deletion is provided.

Before release, the parent checks the sum of full store quotas plus bounded
manifest/overhead allowances, free reserve and inode caps. Per-store quota and
free-space checks remain active. This is preflight arithmetic, not a kernel
filesystem/cgroup reservation or production resource admission. Sealed codec
images are inherited read-only; there is no concurrent mutation of one Store.
[Engineering decision and predeclared limits](../../../decisions/0409-stage18-complete-cold-capture-lifecycle.md).

## Verification and repaired supervisor

- [Lifecycle tests](python-lifecycle-corrected.log):14 pass, including all eight
  originals/two joined targets, input freezing, missing/malformed contracts,
  quota/source interruption, wrong hashes, failed joined/Python checks, changed
  objects, ancestor symlink replacement, sync failure and oversized capture ID.
- [Worker tests](python-pool-accepted.log):12 pass, including serial/two-worker
  equality, aggregate refusal before fork, first-failure kill/reap, missing DONE,
  individual/batch deadlines, completed-job deadlines, descriptor setup failure,
  large manifests, ignored SIGCHLD refusal and final DONE/EOF drain.
- [All23 Stage18 suites](stage18-regression-repaired.log) pass against the repaired
  implementation. [Focused final integration](lifecycle-pool-repaired.log) also
  passes. All [five native ASan/UBSan suites](native-asan-ubsan.log) pass; native
  code is unchanged and separate processes do not share mutable codec contexts.
- [Format/protocol/schema-fixture/canonical checks](repository-checks-final.log)
  pass. There is no measured-loop/native source change requiring new worker
  codegen or TSan qualification in this slice.

[Review findings](review-findings.log) record eight corrected ownership/deadline/
publication/boundary issues. The [initial pool log](python-pool.log) contains a
test-fixture error: its source callback raised before creating a generator;
the corrected test yields original bytes then fails and verifies actual retained
pending data. Earlier successful logs retain their actual intermediate scope.

A final wait-horizon edge case, `min(deadline,*empty_pending)`, was found just
after the first stand launch. The [deterministic public-pool regression](final-drain-reproduction.log)
reproduces its TypeError; the repaired empty-list case passes. The first software
invocation was deliberately stopped after **72.236 seconds**,
after archiving all eight originals and entering joined reconstruction. No trial
completed and no parallel trial started. Its worker was killed/reaped, with
zero unreaped PIDs. This was not a scientific run or a scientific failure.

The failed prefix remains at `/home/omaltsev/stage18-d409-software-v9lsl5hr`.
[Stopped output](stand-proof-aborted.json), [progress](stand-progress-aborted.log),
[stop record](stop-aborted.json), [exact body](probe-body-aborted.py),
[launcher](probe-launcher-aborted.py) and [bindings](source-bindings-aborted.json)
remain preserved. A separately frozen repaired invocation repeated the same
finite software design, with no scientific operational-window reset.

## Stand proof

The signed D386 family and original plan/capture graph supply two historical
captures. Header-only [inventory](inventory.json) covers16 originals. The
complete source reader verifies every original physical frame/footer/EOF,
canonical hash and original file epoch during each lifecycle. The private plan
stays on the stand; only code/reports/manifests return to this PC.

Completed outputs remain under `/home/omaltsev/stage18-d409-software-smo7rv9c`. There are three
completed stores,24 original-input verifications, six complete Python joined
checks,12 other Python checks and60 complete reopened reads. All original
source epochs stay unchanged. [Complete proof](stand-proof.json),
[progress](stand-progress.log), [source/image bindings](source-bindings.json),
[frozen body](probe-body.py), [launcher](probe-launcher.py),
[reproducer](verify_proof.py) and [summary](summary.json).

Predeclared estimate12–18minutes for the repaired serial+parallel invocation;
actual whole invocation **665.395 seconds**. Absolute wall cap1800s,
per-trial720s; child600 CPU seconds,1GiB AS,2GiB maximum file/object,4GiB store
quota,256 entries. Parent AS1GiB; maximum parent+two-child cap sum3GiB. Requested
and verified CPUs: serial2, parallel2/3, separate physical cores in package0.
All three prospective store quotas plus manifest/overhead allowances were
checked against free space before collection of software evidence, retaining
a16GiB free reserve. Both research services remain inactive/successful, MainPID0
and zero restarts. No MSR, isolation, native release or historical file changes.

The completed stores charge **241,127,424 bytes**;
the complete new output tree allocates **241,225,728 bytes**,
including outer manifests/results and directory blocks. Failed prior outputs
remain separately retained and already reduce available free space.
[Post-proof inventory](post-proof-inventory.json) checks both completed and
stopped output trees without reading raw payloads. All three completed stores
have13 committed transactions and no pending entries. The stopped store keeps
11 commits and12 intents, blocking completion, and allocates102,756,352 bytes.

## Measured lifecycle timing and limits

| Trial / original capture | Worker seconds | Publication seconds | Extra Python seconds | Reopen seconds | Peak RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| serial / 0 | 329.551 | 103.399 | 134.984 | 91.153 | 67.21 |
| parallel / 0 | 335.221 | 108.804 | 135.274 | 91.128 | 66.62 |
| parallel / 1 | 116.144 | 36.657 | 47.410 | 32.063 | 66.86 |

Publication includes source conversion, compression, both inverses and fsync;
source identity recipes and both joined recipes are included. Reopen includes
all20 complete target/backend reads and Store replay/close work. Other setup,
clock/report and final manifest publication are separately retained in the
summary. These phase times are exclusive; simultaneous workers' times must
not be added to estimate elapsed time. AS caps and measured RSS remain distinct.

Only capture0 has both serial and concurrent observations. Capture1 is smaller,
so two captures here are not twice the serial work; no equal-work2x speedup or
whole-matrix throughput claim is made. There is one historical context, fixed
short S180 windows, an existing warm cache and separately invoked trial modes.
Future entropy, long windows, source sharing, controls, scheduling, scientific
analysis and actual concurrency may differ. No seven-day feasibility, future
resource upper bound or whole-campaign ETA follows from this test.

## Next Stage18 work

D402 remains approved for implementation only. The next scientific-software
slice is the approved block-length/split-window stability diagnostics, followed
by prospective multi-block source/native inputs and repeated-block sizing.
The current S180 source path still fixes1-second measurement, and its numerical
helper's old input ceiling is not a prospective D402 long-window qualification.
Keep Stage17 code and all published results unchanged.

Full native/writer/control and scientific-analysis resources, global custody/
source sharing, independent access/trust and all-in storage/time/readiness still
need qualification before any pilot launch. This cold proof does not reassess
FULL, effective counts or any research result. Stage17 remains complete.

[Global documentation output](document-check.log) and
[baseline comparison](document-baseline-check.log) retain the pre-existing
historical link defects separately. Changed/new links pass.
[Evidence and source hashes](evidence-manifest.json).
