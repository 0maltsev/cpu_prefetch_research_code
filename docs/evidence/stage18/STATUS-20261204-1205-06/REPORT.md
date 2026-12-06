# Runtime06 status — 4December2026,12:05–12:06 Moscow

Runtime06 is active/running under the original invocation
`509a7293fa2946f28037928b2ef1ae2d`, main PID602239, with `Restart=no`.
It started at11:40:15 and its Window opened at11:41:06. Independent accepted
source replay is still underway, about25 minutes after Window start. All216
retained source/dependency files remain present. The12:06:31 worker observation
shows the controller, broker and16 runnable worker processes; each worker has
accumulated approximately1507 CPU seconds. There is no persisted partial-source
completion count, so no numerical replay percentage is inferred.

No failure record or journal error is present. `sources/verified-bank.json` is
not yet published. Clock/Q15, execution admission and collection have not started:
0/360 captures, no native namespace, no Store transactions and no execution
admission. The campaign contains only its start record and source preparation.
Compaction remains1, its lease is empty and CPU isolation is not yet applied,
consistent with this prequalification phase.

The remaining plan is to finish replay, qualify near/far and Q15 once, pass exact
execution admission, collect360 captures, then complete validation/analysis,
restoration and exit publication. Prior replay durations were approximately32
minutes; this is context, not a completion guarantee. The40–60h campaign planning
range remains6December03:40–23:40 Moscow, with hard96h ceiling8December11:40:15.
No restart, retry, repair, policy change, new measurement or raw-data transfer
was performed by this read-only status check. Stage18 remains incomplete.
