# D381: verified repair deployed; one new run active

The new operator8 invocation started on 26 November 2026 at 10:53:58.537 Moscow.
At 11:04:48 Moscow it is active/running, PID 448778, invocation
`dbafbc8cb41e4ca894d7abcfe88c4a67`, zero restarts and no failure records.
Startup preflight and the fresh namespace audit passed. The new source plan,
preparation and namespace-ready receipts exist; verification of the unchanged
36 schedules/108 files is running without regeneration. Source completion,
hardware preparation, fresh qualification and collection remain pending.
Captures remain 0/180.

The actual window and verification bounds are in [launch-summary.json](launch-summary.json).
Wall-time projections of the authoritative monotonic bounds are:

- Controller window: 2026-11-26T10:59:54.383833+03:00 to 2026-11-27T10:59:54.383833+03:00.
- Source verification started: 2026-11-26T11:03:13.339641+03:00.
- Source verification/sealing cutoff, including prior namespace work: 2026-11-26T14:59:54.529295+03:00.


The clean source is fc4f8e1d3042cc257c561ba26cf92120c0ce4933. The authenticated
73-file package is `/opt/cpu-prefetch-s180-service-8`, profile SHA256
649550f2cca7d4cee3a9038322c58700b4545eacac079925d18ec36aa5dfa9b5.
All 25 affected synthetic test suites and protocol/schema/canonical/format checks
passed. The actual stand software comparison preserves exact resource bounds,
owner bytes and plan identity while removing repeated calculation/encoding costs.
The shared short admission deadline remains 120 seconds.

Full actual stand preflight passed in 346.822599447 seconds: 91,739 history files,
all four preserved exact empty/unadmitted original plans, zero errors/collisions,
all 180 retained-bank native layouts, original-calibration/current-software
compatibility, full resource/custody caps, actual bridged native identity and
signing readiness. Native55f4065, generator, helpers and archive implementation
remain unchanged. No performance measurement or source regeneration was used
for these software checks.

The unit-installation SSH session lost its result during the interruption.
Independent subsequent readback verified both installed unit bodies and loaded
properties exactly, with no PID, invocation, override or runtime/run directory.
A first start-delivery connection then timed out during SSH banner exchange;
readback again proved no invocation or run root existed. Only the subsequent
successful request sent systemctl start. These transport errors consumed no
operational invocation, scientific capture or retry. Original units/evidence
were not reinstalled, reset or adopted.

The loaded operator has Restart=no, KillMode=control-group, 120-second
startup/stop limits and 86,100-second external runtime; the independent exit unit
has 1,800 seconds. The new absolute 24-hour controller window is anchored at actual controller
entry. The original-source verification/sealing cap remains four hours
including namespace work, followed
by fresh clocks/Q15, signed scoped admission, all 180 captures and archives,
independent validation/restoration and signed exit. No manual action is pending.

Expected finish: 26 November 22:55 to 27 November 00:55 Moscow, approximately
12–14 hours after launch, conditional on passing all gates. Stop on first failure;
no automatic retry, top-up, extra window or dropped data. Stage17 is incomplete;
Stage18 execution remains deferred.

All original 36 schedules/108 files, calibration, completed source/clock/Q15/plan
proofs, old windows/reservations, raw data and failed evidence remain preserved.
Approved stand-only verified lossless custody and quotas are unchanged. Only
bounded reports/manifests came to the PC. Both authenticated redundant transport
copies were removed, including 13,557,760 bytes from the PC.

[Repair and tests](../PILOT-D381-IMPLEMENTATION-20261126-01/REPORT.md),
[full stand preflight](d381-stand-preflight.json),
[exact loaded-unit readback](d381-installed-units-readback.json),
[single successful start](d381-start-once.json),
[live status](d381-running-poll.json), [summary](launch-summary.json),
[PC cleanup](d381-pc-transport-cleanup.json).

Direct SSH polls at 11:00 and 11:04 Moscow confirmed the same healthy process.
Explicit ProxyCommand=none overrides had bypassed the PC's existing physical
transport helper and routed connections through VPN tun1. Inheriting normal SSH
configuration restored direct access, without changing VPN or routes. Future
checks must preserve that existing helper. The optional process-counter read
also encountered an automatic permission-review timeout; its permitted retry
succeeded as the handoff poll. This was not an experiment failure or an unsafe
action verdict, and no extra start or owner approval was required.
[Fresh handoff](d381-handoff-poll.json),
[SSH transport correction](ssh-transport-correction.txt).
