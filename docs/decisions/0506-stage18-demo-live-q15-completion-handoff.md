# D506 — Retrieve the live Q15 completion before exact admission

## Decision

Keep the actual `PreparedQ15` returned by preparation, execute that owner once,
then call its existing `completed()` method. Pass only that checked
`CompletedQ15` to exact execution admission and the downstream session. The
terminal receipt returned by `execute()` remains evidence, not live authority.
Do not weaken admission's strict type, scope, proof or lifetime checks. A failed
or missing completion must restore without admission or native spawn.

The first exploratory demo attempt stopped at this boundary, after its72 sources,
near/far clock checks and Q15 succeeded, before execution admission or collection.
[Retained failure and cleanup](../evidence/stage18/DEMO-STOPPED-20261203-01/REPORT.md).

## Verification

The tightened orchestration fixture returns a terminal dictionary, exercises the
actual `PreparedQ15.completed()` method and requires the distinct completion
identity at admission. Its construction/dispatch/proof are explicit SOFTWARE
doubles, not physical qualification. Before the fix, six cases fail at the
wrong argument/proof boundary. After the fix,16 cases pass normally and with
Python development/debug allocation. They include missing-completion and failed
proof stops before admission/spawn. Five registered integration checks also
pass, including the actual signed Q15 software peer and completion proof suite.
[Repair evidence and limitations](../evidence/stage18/Q15-HANDOFF-D506-20261203-01/REPORT.md).

This changes no scientific inputs, statistical methods, native code, thresholds,
original observations or source bytes. It does not restart an attempted Window,
mint a completion from saved evidence or grant source-reuse/replacement authority.
The user's restart request requires a separately recorded exact recovery policy
because the accepted initial amendment forbids redraw/reset and the production
admission deliberately rejects an existing prefix. Preserve that prefix.
