# Runtime08 stopped during first capture publication

Checked 4 December 2026 at20:50–20:51 Moscow. Runtime08 stopped at20:21:22 after
38m37s of service runtime, invocation `138e3e09454a455ca91498803a82ade1`.
Main/control PIDs are0; Restart=no; service and recovery cgroups are absent.
No code repair, restart or new measurements occurred during this status check.
The previous40–60h completion estimate is inactive.

| Plan step | Result |
| --- | --- |
| Independent replay of72 original sources | PASS |
| Near and far clock qualification under approved CLOCKv3 | PASS; original strict failures retained |
| Q15 read/write qualification and signed execution admission | PASS |
| Native prestart waiting boundary and controller start grant | PASS; grant sent |
| First capture warmup/measurement | Executed; failed publication afterward |
| Validated/retained/archived captures | 0/360; zero Store transactions |

## Exact failure boundary

The repaired64KiB sink headroom passes actual campaign prestart. The first
capture executes its five-second warmup and one-second measurement phases.
Native metadata records2,087,283 accepted warmup attempts and417,856 measurement
attempts accepted, with FULL=0. These unreconciled counters establish activity,
not a usable scientific result or a qualified zero-loss claim.

Publication then fails on its first artifact attempt. The checkpoint reports
native_returned=true, native_complete=false, one callback invocation, callback
failure, one publication write attempt, no verified capture artifacts and
unconfirmed_capture_write_may_exist=true. The native capture record reports:

> native sink receipt missing or different; partial write retained

The ledger repeats that diagnostic and says no eligible complete on-time worker/
checkpoint exists. Native stdout reports attempted1/completed0/retained0/analyzed0,
stop6 (capture_failed), followed by process exit1 with empty stderr. The parent
sees `Stage18 checkpoint channel: native exited before channel completion`.
The checkpoint JSON was durably retained, but a successful live checkpoint
handoff and accepted capture did not occur. No archive feedback or Store release
is established. The exact underlying sink/publication defect remains unresolved;
this check does not claim a root cause beyond that recorded boundary.

Retained native files are the worker waiting entry, first-attempt intent,
failure checkpoint, native capture record and session ledger. Their original
hash/size bindings agree. No verified raw capture artifact is established; any
partial-write evidence is retained as-is. The record's first-write failure is
materially later than runtime07's prestart rejection and does not invalidate the
D525 budget repair or its preceding software tests.

## Restoration and next step

Normal root restoration reports no errors: hardware value0 is verified on
CPUs0/1/8; compaction is restored to1; CPU isolation, controller affinity and
maintenance restoration pass. Direct observations show an empty compaction
lease and root isolated CPU set. The native leader is reaped, its process group
is gone, its supervisor is released and no cleanup deadline overrun is recorded.
The isolation subrecord's no-start-grant flag covers that component; the actual
controller grant receipt and terminal correctly record that the native grant was
sent. It must not be interpreted as a prestart-only failure.

Near p99.99911.873/11.881us passes approved20us but fails original10us. Far
per-core2.791/3.735us passes both; far cross-core227–338ns passes approved500ns
but fails original strict criteria. Both verdicts remain retained. No clock
policy, timestamp correction or scientific interpretation changed in this check.

The next repair needs the first publication/receipt boundary investigated and
covered with an actual native publication integration case before another
campaign. Current native prestart tests intentionally send no start grant and
therefore do not cover publication after measurement. No automatic retry occurs.
All retained failed evidence remains on the stand; only bounded control/native
metadata is copied here, without raw sample arrays or data deletion. Final
analysis/custody and successful operational-exit publication were not reached.
Stage17 is historically complete; Stage18 is stopped and incomplete.
