# D506 repair — local verification

## Confirmed

`stage18_demo_service_v1.py` now retains the Q15 preparation, executes it once,
and obtains its checked live completion through `completed()`. The execution
receipt is not passed as authority. Admission, scope and ownership checks remain
unchanged. No native or scientific design change is made.

The existing fixture was strengthened to separate receipt and completion and use
the real public `PreparedQ15.completed()` method. Q15 construction, dispatch and
hardware-dependent proof are SOFTWARE doubles in this orchestration test. The
separate existing Q15 integration suite uses the actual signed software ELF
peer, barriers, kernel process cleanup, file binding and completion proof, with
privileged hardware/platform observations explicitly doubled.

`regression-before.log` records six failures on the old service after this
boundary was tightened (15 cases at that point). The repaired final suite has
16 passing cases normally and16 with `PYTHONDEVMODE=1 PYTHONMALLOC=debug`.
`registered-tests.xml` records five passing CTests: service plan, admission,
service orchestration, real software Q15 session and Q15 authority. These are
software correctness results only, not hardware qualification or measurements.

Commands use the pre-provisioned toolchain and pinned Python dependency prefix
documented in the repository. No dependencies were downloaded.

## Sanitizer limitation, not hidden success

The ASan build intentionally does not register these bounded Python/native
integration tests. An exploratory direct invocation of its Q15/clock peers
failed38 setup cases, before exercising the changed handoff. The isolated clock
helper probe confirms LeakSanitizer's managed-ptrace failure: its production
launcher passes a closed environment, excluding inherited `ASAN_OPTIONS`.
The outer `detect_leaks=0` therefore cannot reach that child. No production
environment or resource contract was relaxed to turn this check green.
The build was refreshed successfully; this direct integration attempt remains
failed/environment-limited, not sanitizer qualification. Native code is
unchanged. Python's development/debug allocator passes the changed code.

## Run status

Attempt01 remains stopped and preserved; no repaired installation, clock/Q15
rerun, source operation, Window or native start was performed by this repair.
Fresh clean release/stand software verification can proceed independently.
Restart remains conditional on a versioned recovery policy selecting retained
source reuse versus a new realization, and the replacement's operational clock.
The proposed retained-source policy preserves all72 original sources byte for
byte, keeps the full360-capture matrix and existing article deadline, and would
allow just one new four-day Window. It is not silently inferred from a generic
continuation instruction. There is no automatic retry authority.
