# D371: honor the native Q15 restoration readback order

Status: IMPLEMENTED; verification evidence is recorded separately below.

The owner requested: "fix it and start again" after the D369 Q15 failure.
The repair and one requested restart remain distinct from authority to reset
the explicitly preserved operational deadline; D372 specifies that exception.

## Observed defect and exact correction

The native `HardwarePrefetchWholePlotControl::leave()` restores successful
writes in reverse order. In the actual complete Q15-W output, apply readbacks
are CPU0/1/8 =0xf and restore readbacks are CPU8/1/0 =0. The S180 Python gate
incorrectly compares restoration against forward-ordered CPU0/1/8 prestate.
The worker exits0, both probes pass and restoration is verified, but the outer
controller fails before full qualification or scoped admission.

Compare restoration to the exact reverse of the request prestate. Preserve
exact complete register values, CPU identities, order, row count, authorization,
session/R lineage and existing counter limits. Do not sort, normalize, weaken
value checks, edit old output or retroactively declare the failed run qualified.
No C++/measurement kernel, scientific setting or protocol version is changed.

Correct the synthetic successful peer fixture to use native reverse order.
Replay the actual failed output through the production gate, and reject forward
order, duplicate/missing/foreign CPUs, changed values, failed apply values and
excessive probe counters. The saved evidence regression must fail before the
repair and pass after it. Exercise the existing signature/pipe/process-cleanup
integration suite with the ASan/UBSan C++ peer.

Include the repaired Q15 session module in the authenticated service profile
and require that the imported module comes from the qualified overlay. A fix
only in the repository would otherwise leave the frozen COMMON copy active.
The original failed package and all evidence remain unchanged.

The neighboring authorization-schema test additionally exposed stale current
schema constants for the old34247ce native and original D310 evidence root,
although runtime verification now requires the already accepted55f4065 parser
repair and D369 root. Align the exact size/hash/revision/path constants with
those qualified bindings and include this schema in the
new package. Keep the authorization structure, scope and envelope version;
do not allow arbitrary images or modify the frozen historical package/schema.
The existing signed-schema positive and wrong-image negative cases cover this
binding correction. The authorization producer already emits these55f4065
bindings, as the original failed invocation's retained signed bytes demonstrate.

[Original failure and restoration](../evidence/stage17/PILOT-D369-STOP-20261125-01/REPORT.md).
[Repair verification](../evidence/stage17/PILOT-D371-REPAIR-20261125-01/REPORT.md).
