# D490 — Acquire the native child lifetime before fork

The existing pre-start wrapper forked without the process-supervision lease. The
lease rejects an existing child, so the future active controller could not acquire
safe process-family ownership afterward. Acquire one single-threaded main-owner
lease before actual Popen and retain it across the waiting boundary. Bind the
original spawn identity between bounded WNOWAIT ownership checks. Require the
original SIGCHLD/default wait ownership and reject nested lifetimes without waiting
on the caller's own lock. Expose a process view whose poll observes without reaping;
provide no public wait/communicate fallback or start/admission grant.

Keep the original leader unreaped until process-group and adopted-descendant
quiescence are proven. Check original PID/start/namespace and actual wait ownership
before signals; never replace the original binding with the current occupant of a
reused PID. Use bounded ownership-aware checks rather than the legacy retry-forever
wait helpers. Lost/reused ownership or an expired live-child cleanup quarantines
without guessing a signal target or restoring the supervisor. When an already
exited family is safely reaped after its deadline, retain those proven facts and
record overrun/failure; do not report ordinary success or extend collection.

Validate owner PID/thread before closing sockets or pins. Preserve the first
exception across independent descriptor/socket/family cleanup errors. Retain the
pin and cleanup capability until quiescence/release are proven. The OS isolation
owner must consume that completed lifetime/reap proof, never call process.poll()
to reap a leader behind its supervisor. Body exceptions survive secondary cleanup
failures. A failed setup cannot retry the native preparation or child spawn.

Pump stdout/stderr without blocking or unbounded communicate. Retain at most65536
raw bytes plus one overflow sentinel, and record incomplete capture. Forced cleanup
also drains pending diagnostics to EOF within its finite allowance. Ordinary close
allows20s grace,10s owned-family cleanup and a separate10s final console allowance;
the future outer budget must account for all three. Exceeded limits stop, with no
new operational window or experiment extension. These are engineering stop bounds,
not extra scientific observations. Native measurement code and all scientific
settings remain unchanged.

Verification uses17 actual-kernel local lifetime cases in normal/debug modes,
15 OS-isolation cases and34 platform compatibility cases through three registered
checks. The stand's private SOFTWARE-only package was hash-verified in full. Its
final source passes12 production pre-start cases,17 actual-kernel lifetime cases
and two simulated-placement cases. All12 pre-start cases also pass with Python
debug allocation. The retained clean optimized native image is unchanged and
receives no start grant; exactly the waiting entry is observed. Privileged
placement/control observations remain explicit doubles. No hardware qualification,
scientific source bank or research capture is performed. No C++ behavior changed;
no new native sanitizer or complete release/physical qualification is claimed.
All512 schemas/protocol/fixtures/canonical/format checks pass.

Independent source review identified lost-wait/reuse, early closure, descriptor
error and truncated-console gaps, followed by final identity/deadline gaps in the
replacement cleanup. All reported paths have fixes and regressions; the bounded
final source follow-up found no remaining P1/P2 and made no execution claim.
[Evidence, software staging and exact limits](../evidence/stage18/DEMO-CHILD-D490-20261202-01/REPORT.md).
The PC's sandbox cannot combine credential-bearing sockets and full procfs
visibility, and local passwordless sudo is unavailable. Actual stand software
checks cover that composition without weakening production ownership checks.

This component supplies no readiness, start grant, measurement or exact-release
admission. Next connect the actual qualified admission/start controller and final
archived family/exit/restoration, complete measured ETA/resources and exact clean
release/stand qualification before360-capture collection. Stage17 remains complete;
all180 settings, two blocks,5s/1s windows,60s recovery A and the four-day cap remain.
