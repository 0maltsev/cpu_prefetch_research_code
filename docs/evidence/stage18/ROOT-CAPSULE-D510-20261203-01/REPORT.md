# D510 — Preserved root-published isolation authority

Actual runtime02 check599c2c5a19bf4dd1aafb91b68449d2a1 rejects the legacy
isolation diagnostic's UID/GID1000. All bound source, Window, clock/Q15 and
platform records are root-owned0400; the isolated diagnostic is also0400 but
was published for the legacy user. No source permission02, replacement Window
or measurements were created. Compaction is1 and its lease empty.

The strict root-owned reader is unchanged. Admission uses the already fixed-SHA,
root-owned platform restoration capsule, whose embedded isolation value is
identical to the legacy diagnostic. Its canonical embedded digest is checked
explicitly. Do not treat the separately published user diagnostic as another
authority input. Its bytes, mode, owner and failed prefix remain untouched.

All18 changed admission cases pass normally and with Python development/debug
allocation. The new boundary case proves an unrelated legacy diagnostic cannot
replace authoritative root-published evidence. The existing root-capsule hash,
all hardware/compaction/isolation checks, source hashes and stopped-invocation
checks remain mandatory. No scientific input, native code, scope or D507
one-replacement authority changes.

The18 root software commands of clean4a410a49 passed, including original-bank
hashing in4.34s, actual retained-copy plus accepted replay, and the exact native
placement check that the PC cannot execute. Their receipt is retained here.
Only admission and its test change in D510; the next clean qualification must
compare all other implementation/config/test bytes to that actual root-verified
baseline, rerun the changed/adjacent checks and inspect the actual preserved
predecessor, then repeat actual service admission. Do not repeat unrelated
source/native suites merely to refresh a revision label.

The failed check/package remains preserved separately. Replacing failed
pre-admission software is not restarting a scientific family: the approved
replacement still has not consumed source/Window or measurement admission.
Installation bookkeeping failures are separate: an unnecessary reset-failed
call on a garbage-collected fresh unit and a reconciler's incomplete import
closure. The completed installation was byte-verified without changing any
production gate. No operational Window or hardware run was hidden by these
software failures.
