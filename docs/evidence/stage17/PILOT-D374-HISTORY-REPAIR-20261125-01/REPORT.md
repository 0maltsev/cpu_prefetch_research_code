# D374 retained-history, failure-report and preflight repair

The owner requested "fix it" after the missing-recognized-plan failure.
[Engineering decision](../../../decisions/0374-s180-retained-plan-history-and-preflight-repair.md).
The stopped D372 invocation remains unchanged; no additional run/window or
qualification is authorized by this repair.

The auditor now recognizes only the exact original S180 plan for the approved
empty/unadmitted old reservation. It authenticates full original plan bytes,
exact approval/FAMILY/extension/reservation bindings, directory identity/owner,
empty contents, absent admission and original ledger tip. It retains the plan's
actual identity matches explicitly as approved historical reuse. All generic
public collisions and other missing-plan errors remain blocking; no exclusion,
unknown-family waiver or global-unused assertion was added. Supplemental reads
stay under the original limits, appear in I/O accounting and final stamp checks.
Stand report version is/2; immutable local antecedents remain/1.

The actual bounded audit is durably saved before namespace readiness rejection;
exceptions also get a bounded non-authorizing error report. The failed namespace
has no ready marker. Full history checking now runs early in service preflight,
before restart eligibility, and writes an exclusive metadata report for each
call without registering a namespace or creating a scientific window. A fresh
reservation-time audit remains required too.

The repaired audit is an authenticated package member and its actual import
must originate from that overlay. Native source/binary, generator, data, counts,
rates, settings, durations, analysis and frozen COMMON are unchanged.

The exact retained-plan positive regression fails on the original code with
only the reproduced missing-plan error, then passes on the repair. Both lost
failure-report regressions fail before the change. Negative cases retain blocks
for changed/missing plans, altered receipts/approval, old captures/admission,
later ledger records, unknown families, duplicate/public collisions, bounds and
mid-audit changes. Real preflight tests prove failure before restart inspection
and persistent distinct reports with no namespace/window construction.
[Original failure](d374-before.log), [failure-report baseline](d374-retention-before.log).

All five affected registered suites pass84cases:19 namespace admission,
16 source author,12 retained-bank,14 service and23 auditor cases.
[Registered checks](d374-affected-ctest.log), [full detail](LastTest.log).
All55 initial focused Python development-mode cases pass, and the binding
consistency check matches the existing exact D373 reservation boundary. All56 final development-mode audit/admission/service cases pass with stand
report/2 and the unchanged local/1 antecedents. Actual stand candidate
verification follows this checkpoint. [Final debug checks](d374-final-debug.log).
[Initial debug checks](d374-focused.log), [binding check](d374-binding-check.log).
Formatting, imported protocol integrity, schema fixtures and canonical checks
pass. No C++ changed; ASan/UBSan instrumentation does not apply to this Python
metadata-only repair. The native's previously retained sanitizer/codegen proof
is separate and conveys no new stand qualification.
[Contract checks](d374-contract-checks.log).

A separate clean candidate will be authenticated and its history preflight run
against the actual stand without modifying the failed production package/unit.
The full audit stays on the stand; only the summary/bindings are copied here.
No experiment is restarted. Stage17 remains incomplete; Stage18 is deferred.
