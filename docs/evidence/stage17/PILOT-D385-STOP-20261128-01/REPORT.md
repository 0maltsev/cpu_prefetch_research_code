# D385 stopped at capture179 archive acknowledgement; all raw retained

The operator stopped at00:24:14 Moscow on28November2026 with zero restarts.
The parent terminal reports `original archive deadline expired before
acknowledgement`. The outer controller correctly stopped with `native family
stopped; analysis and retries forbidden`. The previous02:00–04:00 finish estimate
is withdrawn. Stage17 remains incomplete; Stage18 is deferred.

178 captures crossed the native acknowledgement boundary. Capture179
(execution ordinal178,cell80,R2/NEAR/BEYOND_LLC/L075/H0) has a native-complete
checkpoint, durable lossless custody receipt and independent parent receipt,
both reporting ARCHIVED_AND_RELEASED. Its broker completed all25 fixed codec
processes normally, with returncode0, leader reaped, process group gone, no
surviving descendants and no cleanup deadline overrun. The deadline expired
before the subsequent native acknowledgement. The last capture therefore must
not be counted as acknowledged. Capture180 was never started; there are179
contiguous attempts/checkpoints/custody receipts and179 parent receipts.

All179 archived capture datasets remain retained on the stand. Their scientific
validity is still NOT_ASSESSED: no complete native session result was published,
and independent family analysis was never entered. Archival custody is not a
scientific validation or zero-loss verdict. The exact additional source of time
at the final acknowledgement boundary has not been profiled by this status
check; no particular codec, filesystem operation or OS condition is asserted.

Retained-input verification, both clock pairs, Q15-R/Q15-W and signed scoped
admission passed before collection. This is a later archive deadline failure,
separate from D384's Q15 rejection. Its original diagnostic remains preserved.

The launch terminal records successful hardware, CPU-isolation, maintenance
and compaction restoration with no errors. Native cleanup reaped the worker and
proved its process group gone. Stop-post exited0 at00:24:14. Fresh read-only
checks at11:26:38 Moscow confirmed all current controls match the original
prestate, the ownership lease is empty/unlocked and the operator/recovery
cgroups and recovery-unit file are absent. MainPID/ControlPID and restart count
are0. The independent success-exit service was never started; no signed complete
Stage17 exit is claimed.

This check changed no software, controls, data, deadline or running process.
No acknowledgement was replayed, no worker resumed and no new run was started.
Stop-on-first-failure is preserved. Only small metadata reports were copied to
this PC; research payloads and all failure evidence stay on the stand. SSH
succeeded using the previously verified VPN route with one-command ProxyCommand/
ProxyJump overrides; saved networking configuration was unchanged.
