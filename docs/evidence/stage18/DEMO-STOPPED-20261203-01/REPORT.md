# Stage18 demo stopped before collection

Checked on3December2026 at09:58 Moscow (06:58UTC), with a second read-only
evidence capture retained in `stopped-status.json`. The original invocation
`38f3c8fb04ab4bc2a53d59b28d849748` exited1 at **02:10:08 Moscow** after starting
at01:05:05. No automatic retry or restart occurred. Stage17 remains complete.

## Progress retained

- All72 sources were authored and independently verified; the original live
  source proof records source_count72 and the frozen declaration binding.
- Near and far clock qualification completed with `clock_pairs_qualified=true`.
- Q15 completed with `Q15_RW_VERIFIED`, no failure, zero retries and normal
  worker/group cleanup. These are qualification results, not demo measurements.
- Exact execution admission was not published. The native output tree contains
  no files: **zero of360 demo captures collected**.

## Confirmed software defect

The traceback stops in `Prepared.admit_execution` at its strict live-owner type
check: `actual native, Store and successful physical owners required`.

In operator425db6fc, `tools/stage18_demo_service_v1.py` assigns the return of
`components.q15.prepare(...).execute(...)` to `q15` and passes it to admission.
The real `PreparedQ15.execute` implementation returns a terminal-receipt
dictionary, not `CompletedQ15`. Its successful live completion is retrieved
separately through the prepared object's `completed()` method. Thus the strict
admission correctly rejects the receipt instead of treating saved evidence as
live execution authority. This is an orchestration/API mismatch, not a failed
clock/Q15 result or a low-effective-count outcome.

The smallest repair direction is to retain the actual prepared Q15 owner,
execute it, obtain its checked live completion, and pass that completion onward.
The service tests currently double the preparation/execute boundary and did not
detect the real return-contract mismatch. A regression must distinguish the
receipt from the live completion. **No production code or tests were changed in
this status check.** Do not weaken the type/owner gate or reconstruct a live
qualification owner from the saved terminal receipt.

## Cleanup and next boundary

The platform restoration record has no errors, verifies full MSR restoration
to0 on CPUs0/1/8, and verifies compaction restoration to1. The isolation record
verifies CPU-isolation, controller-affinity and maintenance restoration with no
errors; its hardware/compaction flags are intentionally not that layer's proof.
Fresh readback finds compaction1 and an empty lease. MainPID and ControlPID are0,
the service cgroup is absent, and ExecStopPost exited0. The independent success
observer did not run, so no successful operational-exit claim is made.

The earlier40–60h forecast is no longer an active completion estimate. Preserve
the original failed prefix, sources and qualification evidence on the stand.
Only this small report was copied to the PC; no raw data was transferred or
deleted. A software repair and verification can be prepared separately, but
this status check authorizes neither a source redraw nor a new Window, retry or
reuse of closed live owners. A safe continuation/replacement must resolve that
boundary explicitly before another launch.
