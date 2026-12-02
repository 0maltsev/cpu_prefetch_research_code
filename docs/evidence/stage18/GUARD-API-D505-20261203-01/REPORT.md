# D505 — Actual artifact guard API repair

The repaired signer and all original seven/resource/codec/budget preflight gates
pass in the second supervised check, but `_admitted` fails on a missing required
diagnostic label in the artifact digest guard. `failed-check-02.json` preserves
the exact invocation and restored state. No source permission or campaign exists;
the only Stage18 parent entry remains the original empty admission lock. This
is a software admission failure, not a failed research run.

Both call sites now use the actual two-argument API, and the orchestration tests
use the actual unchanged artifact validator instead of a permissive lambda.
All 14 service cases pass normally and with development/debug allocation; the
three registered CTests pass. Other plan/admission tests and all native inputs
are unchanged. D503/D504 packets remain historical for their named releases.

Next: fresh clean local release and bounded private-runtime stand checks;
preserve the second inactive software package, then verify actual admission.
Only a successful check permits switching to the approved once-only demo path.
The 40–60h planning range, 89.756h total finite allocation, four-day ceiling,
matrix, source count, durations and stop/restoration rules are unchanged.
