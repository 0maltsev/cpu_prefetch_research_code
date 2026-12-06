# D427 — Separate Stage18 session control flow

The new cold controller follows1440 source-bound native definitions across16
hardware plots and48 shared contexts. It binds the original seven-day window,
checks finite prospective runtime against the derived fixed-window/recovery
floor, restores between plots, and archives every entered capture exactly once.
Known measurement FULL/low counts stop after retention; unknown effective counts
remain unresolved. Exceptions/expiration still reach retention, restoration and
cleanup. Partial plot entry is restored, and secondary exit failures remain visible.
Stage17's controller and D426 publication code remain unchanged.

Verification covers17 native cases, including all block orders and30 paired uses
per context, failures at89/90/179/180/1439, null thrown-capture outcomes, malformed
counts/enum values, archive/restore/cleanup/publication failures,24 clock-fault
boundary combinations, immutable window bounds and empty measurement rejection.
The registered selection also covers D426 publication/raw reconstruction, D415
capture binding and S180 publication/session compatibility. **All30 registered
checks pass normally and under ASan/UBSan**; targeted static analysis and
format/protocol/schema/canonical checks pass. Exact commands, exit
codes and normal/sanitizer results are in [verification](verification.json).

```sh
python3 -B tests/test_stage18_native_session_v1.py --native \
  build/stage17-s180-native/dev-gcc16/cpu_prefetch_stage18_pilot_session_tests
python3 -B docs/evidence/stage18/SESSION-D427-20261130-01/verify_packet.py
```

The first two builds exposed test-only GTest brace and JSON mutation/type errors.
The first runnable test fixture then added origin to an already absolute source
horizon, so the existing D415 parser rejected it before controller execution.
The fixture now preserves the original horizon directly. All initial diagnostics
remain retained. Targeted lint additionally corrected widening arithmetic and
uses bit_cast for a deliberately unknown fixed-underlying enum value. None of
these failures was a research observation or a reason to repeat an experiment.

This is **SCRIPTED_NATIVE_SESSION_CONTROL_FLOW_ONLY**. The input is an explicit
metadata fixture with two-event counts and dummy source hashes, not accepted
generation/provenance. It loads no source payloads and executes no capture
envelope, hardware/MSR operation, timed recovery, durable archive or stand command.
The scripted clock advances logical5–200s windows without sleeping. Callback
success is not physical readback/restoration qualification. COMPLETE reports
controller flow only; undefined effective counts still prevent scientific exit.

The callback interface has no production backend or dispatcher entry. It does
not interrupt blocking callbacks, enforce full per-phase time/memory budgets,
authenticate its original window, or grant authority. The60-second transition
contract leaves apply/recovery relative ordering unselected; the backend and
original D425 observations must be qualified before use. Evidence retention and
exit callbacks remain attempted after expiration, without admitting a new capture.

**Stage17 stays complete. Stage18 stays unlaunched and readiness BLOCKED.** Next:
native worker/D426 publication binding, original transition/context observations
and durable archive/frame custody through full D424/D425 validation; then complete
resource/runtime estimates, restricted access, independent review and readiness.
No new all-in ETA is established:26h41m20s remains only the fixed-window/recovery
floor. No capture count, gate, retry, storage-release or scientific contract changes.

[Engineering decision](../../../decisions/0427-stage18-bounded-cold-session-controller.md).
