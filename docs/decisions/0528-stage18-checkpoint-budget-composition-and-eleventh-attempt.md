# D528 — Compose the admitted checkpoint bound and one requested runtime11

Owner instruction: “fix it and start new run”, after runtime10's first checkpoint
was refused. Authorize a demonstrated software repair, exact SOFTWARE/admission
verification and one fresh runtime11. No automatic retry or scientific redesign.

Runtime10 passes source replay72/72, both approved clocks, Q15, exact execution
admission and native grant. Its first5s/1s capture completes and publishes six
original payloads. Parent receipt rejects “requested retention budget exceeds
parent limit”; no capture is acknowledged/archived. The native process is stopped
and root restoration verified. All failed originals remain on the stand.

Native journal deadlines are composed from the original marker: source_loading
then worker then checkpoint then feedback, each bounded by the original end.
The parent computes the same absolute feedback deadline from the source deadline.
But service construction sets the maximum remaining interval to worker+checkpoint+
feedback only. With the prospective20s+100s+400s+20s allowances this is520s, while
an early completion can leave unused source-loading time. At the retained
post-failure isolation-restoration start, the original source deadline was still
1,858,235,424ns in the future and the feedback deadline521,858,235,424ns away.
The rejected request necessarily preceded this restoration. This demonstrates
the omitted allowance without guessing the receive timestamp or mixing clocks.
The native journal and parent both use CLOCK_MONOTONIC for these deadlines.

Include the already-admitted source_loading_ns in the service's parent bound:
540s for this plan. Keep the original absolute source/worker/checkpoint/feedback
ends, original window/collection and service ceilings, channel credentials,
file identity, exact capture/scope/order, same deadline matching, retention,
reconciliation, archive/release and ACK gates. Do not reset a deadline from now,
clamp/extend the child deadline, add an allowance, weaken a gate, retry a capture,
release failed originals, or treat published-but-unacknowledged data as accepted.
The generic checkpoint receiver/native code need no behavior change.

A regression must fail against the old composition and prove the exact existing
plan's20/100/400/20 composition. Real local IPC tests must cover early completion
under an unchanged absolute deadline and continued rejection beyond the composed
bound, beyond the caller deadline and after expiry, preserving no-ACK evidence.
Use explicit SOFTWARE inputs/doubles for scientific/platform authority; these
checks grant no hardware/measurement authority. Python behavior requires focused
normal/dev/debug-allocation checks. Native images, fixtures and qualified source
revisions stay unchanged: runner9fc6e444, worker e203ea50, clock5f7b1e85 and eleven
aaac33b7 components. No new production native build or sanitizer run is justified by this
Python-only composition repair; byte/image/loader verification remains required.
An unchanged SOFTWARE-only IPC peer may be built from the existing clean9fc6e444
Release checkout with its own image manifest for actual archive/release/ACK tests;
it grants no capture/hardware authority and is not one of the14 production images.

Keep attempts01–10 immutable. Runtime10's retained state has19 pinned metadata
capsules (including its cold exit preparation), source reservation and six raw
artifact bindings:26 new history epochs,96 total. Its final directory exists
empty; exit contains preparation.json only, without completed final custody.
Its native directory has four metadata files and six original payloads, with no
final ledger. Hash the six payloads once under protected admission, then retain
file epochs for later guards. No raw transfer to this PC and no capture reuse.
Historical qualifiers remain closed; runtime11 needs its own fresh source copy/
independent replay, Window, clocks, Q15, native admission and grant.

Active paths use namespace11, authority12 and source permission11; profile5 and
plan3 retain their existing fields. Preserve all180 settings/two blocks/360 captures,
original72 runtime04 sources,5s warmup/1s measurement, original offered rates,
CLOCKv3 and strict verdicts, zero counted Q15 faults, all correctness/loss/custody
rules,5TB stand-only archive quota/reserves,321920s Window/323120s finite service
allocation inside96h,9 December21:00UTC target and first-failure stopping. Require
exact stand SOFTWARE checks, protected install, actual no-Window admission and
complete calendar ETA disclosure before one RUN. No Stage17 rerun or top-up for
low effective counts; no automatic continuation after failure.
