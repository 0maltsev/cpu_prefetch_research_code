# D526 — Controller-thread cold publication; one requested runtime09

The owner requests "fix it and start new run" after runtime08 executes its first
warmup/measurement but cannot publish the first artifact. The native worker's
main thread620339 creates a thread-bound directory sink; the capture's controller
thread620352 invokes cold publication. Main-thread attempt/checkpoint/ledger
writes succeed, while the callback fails before an original file is confirmed.
The retained generic receipt error omits the underlying sink rejection.

Retain the default thread-bound sink factory and add an explicit serialized
same-process factory for the fixed native worker. Use a nonblocking recursive
mutex around each complete cold publication. Reject a fork before touching its
inherited mutex, reject competing threads without changing an active publisher,
and retain reentry's failure latch on the recursively owning thread. Keep failure
observation atomic. Preserve directory identity, quotas/reserves, exclusive names,
short-write completion, original deadlines,0400/file fsync/writer close/directory
fsync ordering and failed-prefix retention. No artifact reader/writer remains
open after success. This factory is selected in fixed native code, with no new
runtime dispatch option or ownership/measurement grant.

Cold callbacks execute after measurement; no measurement loop, observation,
allocation rule, clock read method, statistical limit or hardware setting changes.
Keep underlying sink errors in the native diagnostic ledger before the existing
receipt-failure diagnostic. Reproduce the original cross-thread rejection and
verify the directory sink plus actual journal/worker publication composition,
including six artifacts, subsequent main-thread checkpoint/ledger, corruption,
concurrency, fork/reentry and durability/cleanup failure behavior. Normal and
relevant ASan/UBSan/TSan checks and strict clean-image/generated-code verification
precede promotion. SOFTWARE doubles for hardware/capture results create no
empirical qualification or performance claim.

Qualify only the repaired native worker and separate SOFTWARE publication fixture
from a clean source revision. Keep12 other qualified production images and their
legacy aaac33b7 lineage, and the5f7b1e85 clock helper. Profile4 explicitly adds
worker_revision; the native program's source revision follows that worker while
Q15 keeps its independently qualified legacy revision. Execution-admission4 records
both identities. Protected image manifests must bind every selected byte; no
saved historical owner supplies live authority.

One fresh runtime09 is authorized after implementation, targeted verification,
clean worker/operator releases, stand SOFTWARE checks, protected actual no-Window
admission and disclosure of a complete calendar estimate. Preserve attempts01–08,
all retained first-capture failure evidence, D513/D521 diagnostics and D524 custody.
Verify runtime08's original stopped invocation, actual start grant, one failed
attempt/zero retained or archived captures, native cleanup and normal restoration.
Freshly replay the same72 original runtime04 source bytes under new ownership.
Keep CLOCKv3 and strict verdicts, all180 settings/two blocks/360 captures,5s warmup/
1s measurement, original offered rates,64KiB sink headroom, all correctness/loss/
control/custody gates and stand-only lossless raw policy. Total finite allocation
remains323120s within the96h ceiling; article target remains9December21:00UTC.
Stop and restore on first failure, with no automatic retry, top-up, source redraw,
low-count repeat, OS tuning, reboot, Stage17 rerun or formal confirmatory claim.
This engineering ownership repair makes no new scientific design decision.
