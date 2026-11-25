# D372 stopped before fresh source verification: historical plan not recognized

Checked25November10:15Moscow; the exact read-only diagnosis completed10:20:37.
Service4 failed at07:51:45 and stopped at07:51:46, about6m04s after its single
07:45:42 start request. Invocationc886cbaa7e32478f85179ca41c2a5d74 has zero
restarts, no main/control PID and no successful scoped exit. **0/180 captures**.
Fresh source verification, clock/Q15 qualification and hardware preparation
never began. The previous19:45–21:45 completion estimate is withdrawn.
[Actual service/failure](d372-check-current.json), [summary](latest-summary.json).

## Confirmed current reproduction and failure mechanism

The original failed namespace/history path raises a generic error before saving
its detailed report. Therefore `namespace/stand-history.json` is absent; that
original generic record is preserved and not retroactively rewritten.

One metadata-only reproduction using the same frozen stand auditor checked
91,726files in188.4seconds. It found **zero namespace collision matches** and
exactly one error: missing recognized original registered plan
217fcb12e771dbe44b9028c1158c99d993a6e7f2c868076b940f1bae45dd8122.
This is the empty/unadmitted FAMILY directory retained from the D369 failure.
The detailed21,779,388-byte audit remains on the stand with SHA256
74afd3b97eb456c11f6f2dcf0433c5037800489036180f7da628ca628122f755;
only its bounded summary was copied to this PC.
[Complete diagnostic summary and stand report binding](d372-readonly-audit-diagnostic.json).

The original plan actually exists unchanged at
`.../s180-d369-1/source-author/plan.json`,3,285,609bytes, with SHA256 exactly
equal to that FAMILY ID. Its schema is
`cpu-prefetch-stage17-s180-session-plan/1`,180captures and no formal `action_id`.
It is outside the selected historical roots, and the auditor's plan recognizer
accepts only the older formal-plan schema/action family. The new FAMILY is
noticed through the shared ledger, so the auditor requires a recognized plan
that its current discovery/recognition logic cannot obtain. This is a confirmed
restart/auditor integration gap, not evidence that the original plan was lost.
[Exact original plan/hash/schema inspection](d372-existing-plan-inspection.json).
Relevant readers: `tools/stage17_s180_namespace_audit_v1.py:122`,`:185` and
`tools/stage17_s180_namespace_admission_v1.py:385`.

The full restart preflight missed this interaction: it checked the exact empty
reservation/resource/recovery conditions, but the full historical namespace
audit ran only after the invocation/window began. That allowed this software
failure to consume the approved once-only invocation. The Q15 repair was not
reached by this attempt; it did not produce a new Q15 failure or any measurement.

## Abort and retained state

Stop-post PID425999 exited0. `PRE_HARDWARE_ABORT_VERIFIED` confirms zero hardware
writes, original owner gone and unchanged controls. Fresh independent readbacks
show MSR0x1a4=0 on CPU0/1/8, compact_unevictable_allowed=1 and empty isolated CPU
set; the new recovery cgroup is absent. No original source, calibration, raw
archive or failed evidence was deleted or changed. The diagnostic reproduced
only metadata auditing, registered no namespace, verified no source and started
no window or experiment. [Abort/current controls](d372-audit-failure-details.json).

## Remaining work

Correct the exact historical-plan recognition/review for the preserved empty
S180 reservation, retain failed audit reports before rejecting, and require the
full read-only history audit to pass before another actual start. Preserve the
existing generic historical collision rules and distinguish explicitly approved
reuse from fresh namespace claims. This status check changed no production code,
permissions, qualified package or service configuration and performed no restart.
The failed invocation/root/window remain preserved; D372's one start is consumed.

All180captures, complete Q15/scoped admission, independent scientific validation
and successful operational exit remain pending. Completed EXT007 calibration and
all original source data remain retained. Stage17 is incomplete; Stage18
execution remains deferred.
