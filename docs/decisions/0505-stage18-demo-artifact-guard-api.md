# D505 — Use the real artifact-binding guard API

The second no-experiment admission check (clean `d8ffdfbc`) successfully returns
from actual original-trust, signer, resource, codec and complete-budget preflight,
then stops at the outer binding guard. `stage17_formal_archive_v1.sha` requires
both a digest and a diagnostic label; the new service supplied only the digest.
Its orchestration double incorrectly accepted that incomplete call.

Pass explicit labels at both service call sites. Replace the permissive test
double with the unchanged actual artifact module, so its real argument contract
and digest validation are exercised by the existing positive/failure cases.
No native or scientific behavior, trust, parameters, source namespaces or budget
changes. Preserve the failed check and inactive software installation. There is
still no source permission, Window, qualification or experiment attempt to retry.

[Failure, focused verification and remaining admission](../evidence/stage18/GUARD-API-D505-20261203-01/REPORT.md).
