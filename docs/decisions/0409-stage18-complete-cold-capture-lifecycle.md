# D409: complete cold-capture qualification with at most two workers

Status: ACCEPTED ENGINEERING WORK under CPU-research continuation. D402 is
approved for implementation/software qualification only. This slice changes
no scientific method, source, native executable, codec, store transaction or
retention rule. No measurements or operational window start here.

D408 qualified four primary streams and two joined recipes. Complete capture
custody also needs node order, both schedules and control. Measure that complete
cold lifecycle explicitly before extrapolating a resource/time budget. Reuse
existing v4 codec and single-owner Store without concurrent store mutations.

## Fixed lifecycle and scope

The new driver receives all eight caller-pinned original identities, both
original joined identities and the named original validation binding. It
validates the complete role/run/phase/source/context/parent contract before
creating a private proof root. Each original block factory is consumed once.
Source payloads publish with three separate original-identity recipes; the
four raw streams and control publish directly. No source is discovered,
regenerated, clipped, pooled between settings or transferred to the PC.

Keep both complete precommit inverses, dependency checks, postpublication
physical hashing, fsync and interrupted-transaction retention. Both joined
streams receive the full original Python decode/join qualification; explicitly
read the other four originals through the Python backend. Close/reopen and
completely reconstruct all eight originals and both joined targets with both
native/reference backends: six extra Python paths and twenty reopened paths.
These counts are fixed in both serial and concurrent software trials.

The driver writes `capture-bytes.json` with status `VERIFIED_BYTES` and an
explicit requirement for a separate owned-worker completion and successful
exit. It never writes a persisted PASSED capture record. A file left after
sync/exit failure cannot by itself establish completion. The parent also
requires a bound DONE message, zero child exit and a fresh complete manifest
hash/identity check before reporting the batch passed. This software record
is not a scientific capture validation, custody release, D402 diagnostic or
production readiness/authority record.

## Isolated ownership and finite resources

Use one sole-threaded main parent and at most two forked children, each with
its own new private capture/store roots and inherited read-only sealed codec
images. Each child establishes a new session, requests/verifies SIGKILL on
parent death, installs/verifies finite AS/CPU/file/core limits and its requested
single CPU, then waits for the parent gate. Release only after every required
READY packet verifies. No writer/owner lock, pending file or mutable codec
context is shared across workers; no cross-store recipe is accepted.

Before fork, account for the sum of full store quotas plus one bounded manifest
and1MiB overhead per job, a shared free-space reserve and all file/inode caps.
Both children retain their own quota/free-space checks. This is conservative
preflight arithmetic, not a kernel filesystem reservation or cgroup admission;
measured RSS, AS caps, allocated charge and directory blocks remain distinct.
The parent must already have the declared finite AS limit. Resource/state
failure stops the batch, kills unreaped owned children and waits up to5s for
cleanup, reporting any unresolved PIDs. There is no retry, pending transaction
repair, original deletion or reuse as scientific observation.

## Prospective finite stand proof

After targeted real-codec/filesystem tests, failure/deadline/worker-death tests,
all Stage18 suites and relevant unchanged-native ASan/UBSan checks pass, freeze
the source/image bindings. Recheck the original signed D386 capture0/1 graph
and every original archive envelope/hash/epoch. No private plan is copied off
the stand. Metadata-only inventory already confirms the16 original roles and
identities; actual complete source bytes must still verify during publication.

Run one serial software lifecycle for capture0, then only if it passes run two
isolated software lifecycles concurrently for capture0/1. Repeating retained
software input is not a scientific rerun. Compare capture0's canonical targets
across trials; do not compare different capture sizes as equal work. Account
for all three retained output stores and every failed prefix. Preserve every
Python/original/hash/reopen check in both trial modes.

Predeclared estimate12–18minutes for both trials together, including extra
Python qualification. Absolute parent wall cap1800s. Each child:720s wall scope,
600CPU seconds,1GiB AS,2GiB maximum file/object,4GiB store quota,256 entries;
serial requested/verified CPU2, parallel CPU2/3. Parent:1GiB AS and own CPU2/3;
sum parent+two child AS caps3GiB. Reserve all three prospective4GiB quotas plus
bounded manifest/overhead against available space before starting either
trial; shared free-space reserve16GiB. Per-trial aggregate quota limit9GiB.
The observed CPU2/3 topology is distinct physical cores in package0; this is
software process affinity, with no hardware/MSR/isolation changes. Research
services must be inactive/successful before and after. Any failure ends the
finite study without automatically running its remaining trial.

The first finite software invocation was deliberately stopped after72.236s
when review identified the empty pending-worker wait-horizon edge case. No
trial completed and no parallel trial launched. The owned child was killed
and reaped; the partial store stays retained. A deterministic public-pool
regression reproduces the TypeError before repair. After repair and fresh
targeted checks, one new finite invocation may repeat the same serial-then-
two-worker software design under the same limits and estimate. This is new
engineering qualification after a software fix, not a scientific retry or an
operational-window reset. Preserve the exact aborted launcher/body/bindings,
stop record and failed output separately; do not overwrite failed evidence.

Report publication, Python, reopen and whole wall time separately, requested
and verified affinity/limits, wait status, RSS, store/outer allocated charge,
original bytes/hashes and exact source/image bindings. Timing is software
qualification over two retained historical captures, not a research performance
claim, a prospective long-window bound or whole-campaign ETA. Full source/native/
writer/control/analysis, D402 diagnostics, access/trust, global custody and
all-in storage/time/readiness remain unqualified. The seven-day pilot cap is
not admitted by a shorter component test.

[Evidence and remaining work](../evidence/stage18/LIFECYCLE-D409-20261130-01/REPORT.md).
