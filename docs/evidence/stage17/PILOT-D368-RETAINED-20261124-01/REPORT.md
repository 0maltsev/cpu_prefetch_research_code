# D367 retained-bank continuation implemented and software-verified

The owner accepted D367 with "continue" after its explicit approval question.
[Acceptance](../PILOT-D367-ACCEPTED-20261124-01/owner-acceptance.json),
[exact implementation/release decision](../../../decisions/0368-s180-retained-bank-implementation-and-release-bindings.md).

The new process owns the original retained lease/epochs, creates a separate
namespace and consumes one verification/reuse permit. It requires all 36 original
source records to pass the existing independent accepted-generator verifier before sealing.
The new operator never calls original generation or resets the failed owner.
Both source and namespace boundaries enforce the same four-hour deadline,
including ownership preparation. Original directories and all 108 files remain
unchanged; failures retain evidence and forbid automatic retry.

All 13 affected registered suites have passing final evidence: 214 collected
cases, 213 passed and one optional native sanitizer fixture skipped. The final
retained-bank suite additionally passes all 12 cases in Python development mode,
including the newly added independent namespace-deadline guard. This gives 215
distinct collected cases, 214 passed and one optional skip. The changed behavior
is Python control/metadata handling; no native kernel or C++ source changed.
The earlier D366 native normal/ASan/UBSan proof remains separately retained.
[Per-suite records](d367-registered-results.json),
[final 12 retained-bank cases](d367-retained-complete-debug.log).

The initial normal-user invocation could not establish root fixture ownership;
subsequent checks use isolated root user/PID namespaces. The first fixed approval
reader incorrectly treated pretty JSON as canonical; it now reads only its
exact hash-bound human-readable receipt. The initial 13-suite run found the new
machine policy was also pretty-printed. Its control file is now exact canonical
JSON, with a newly pinned digest, and the affected admission suite passes.
All initial logs and complete final records remain visible. No stand execution
or qualification occurred during these software corrections.

Format/protocol/schema-fixture/canonical checks and current Python syntax pass.
Every changed guide/decision link exists. The global document checker still
reports 17 broken links in eight historical copied documents; each affected
document is byte-identical to the pre-change HEAD. No historical evidence is
rewritten. A checker invocation inside the clean `build/` snapshot skipped all
Markdown and is explicitly not counted as baseline verification; the original
Git-byte comparison provides the actual classification.
[Classification](d367-document-baseline-classification.json).

The clean 55f4065 native and complete 1,044-file source closure were installed
at separate protected `/opt` paths on the stand, preserving every previous
package. All nine library archives retain the previous pilot candidate's exact
bytes. Version-2 compatibility/policy files and the D367 packet bind the repaired
native, unchanged calibration ancestry and fresh monitoring locators. Both helper
images and prefetch support remain bound to their actual unchanged bytes.
[Actual software installation](d367-stand-native-install.json),
[source inventory](d367-native-source-manifest.json).

The verified redundant 32,481,280-byte PC transport was deleted after stand
publication/readback. Research data, source/build trees and reports remain.
[Cleanup receipt](d367-native-cleanup.json).

At this checkpoint the qualified controller package, full stand preflight and
launch still remain. No research source payload has been verified, no new
operational window or qualification started, and 0/180 scientific captures ran.
After clean controller packaging and exact readiness gates, the approved
continuation verifies the existing bank once, qualifies, admits EXT008–010,
collects all 180 settings, validates results and independently verifies exit.
Expected runtime remains 12–14 hours after launch, with one absolute 24-hour cap
and stop on the first failure. Stage17 is incomplete; Stage18 execution is false.

[Verification summary](verification-summary.json).

Final packaging supplement: review of the relocated environment loader found its
unchanged frozen isolation-core neighbor was absent from the controller profile.
The unstarted package was not launched. The profile now includes the exact
23,863-byte core and authentication actually loads/hash-checks it before entry.
All 10 service cases pass in Python development mode, including an actual
relocated-module missing/present-neighbor regression. There are now 216 distinct
collected cases: 215 passed and one optional skip. No scientific or native change,
window consumption, hardware preparation or source verification occurred.
[Final service/core proof](d367-core-service-debug.log).
