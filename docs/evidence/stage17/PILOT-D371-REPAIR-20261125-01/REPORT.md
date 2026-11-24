# D371 Q15 controller repair verified

The owner requested "fix it and start again". The repair honors the existing
native reverse restoration order and keeps exact values, CPU identities, row
count, apply order, R/session/authorization lineage and counter limits. It does
not rewrite the failed output or promote its incomplete qualification.
[Decision](../../../decisions/0371-s180-q15-native-restoration-order.md).

The production gate rejects the retained actual Q15-W output before this fix
and accepts it afterward. The new negative cases continue to reject changed
registers, forward restore order, duplicated/missing/foreign CPUs, bad apply
readbacks and excessive counters. The successful C++ peer fixture now represents
the native order instead of the incorrect forward-order assumption.

All28 session cases pass in an isolated root/PID namespace under Python -X dev,
including the ASan/UBSan C++ peer. All12 final package/root-owned recovery-source
cases pass, as do16 real-signature authorization cases. Neighboring qualification
export passes15 cases (one optional separate sanitized export peer skipped),
and the actual coordinator passes23. The session's sanitized peer was exercised.
[Session](d371-session-tests.log), [package](d371-service-final.log),
[authorization](d371-authority-final.log), [neighbor details](neighbor-LastTest.log).
The combined neighbor CTest invocation retains its initial failed authorization
case; the exact binding correction's final16-case success is separately linked.

The neighbor check exposed stale current authorization-schema constants for
native34247ce and the old D310 root. Align them with already qualified55f4065
and D369. The actual retained signed Q15-W authorization validates against the
corrected schema. No authorization fields, permissions or arbitrary-image
allowance were introduced. [Actual schema check](d371-original-authorization-schema.log).
The initial non-root service test failed its root-owned source requirement;
the final isolated-root run passes. Both diagnostic failures remain retained.

The repaired module and exact current authorization schema are members of the
qualified service profile, and authentication requires the imported Q15 module
from that overlay. No C++ or measurement kernel changed, so its existing native
release/codegen proof remains applicable; local synthetic checks support
software correctness only. Formatting, imported protocol integrity, schema
fixtures and canonical JSON checks pass. [Checks](d371-contract-final.log).

The failed service remains stopped with its originals retained; no new source,
qualification or measurement has been started. Clean49-file candidate from revision dba5c721ac5f4d2bdeab8b8ec48a5fb43106c229
was packaged and installed at a separate protected stand path. Actual stand
authentication verified the repaired Q15 module was imported from that package;
it accepted the original Q15 output and signed authorization schema and rejected
six value/identity/order/extent/counter mutants. No operational entry was called
and the original failed service has zero processes/restarts.
[Actual stand proof](d371-stand-candidate.json), [clean package](d371-repair-package.json),
[fixed installer/replay](d371-install-check-candidate.py).

Restart timing remains a separate constraint. The existing D369 deadline is
25November16:16:55Moscow and cannot fit all71281seconds of declared work. Closed
sealed handles cannot be reconstructed from the old completion report. D372
proposes one new absolute24h window, one fresh verification/sealing pass over
unchanged originals, fresh qualification and all180 captures once, stop on first
failure and no automatic retry. Estimate12–14h from launch. Its window exception
is not yet accepted; source/calendar/calibration data have not been discarded.
[Exact restart scope](../../../decisions/0372-s180-q15-repair-restart-window-proposal.md).

A fresh post-candidate read-only check confirms the same stopped invocation,
successful stop-post, original MSRs0/CPU0,1,8, empty isolation set and restored
compact_unevictable_allowed=1. The full declared budget does not fit the old
deadline. [Fresh stopped/budget inspection](d372-stopped-stand-inspection.json).
The specific new-window decision was presented to the owner; acceptance remains
pending. No launch was requested and no deadline was changed.
