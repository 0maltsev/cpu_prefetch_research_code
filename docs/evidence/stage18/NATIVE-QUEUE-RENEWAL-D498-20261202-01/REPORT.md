# D498 — Queue receipt renewal for byte-identical reviewed disassembly

The clean D496 worker compiled and linked. Its queue gate correctly stopped on
the stale complete-probe receipt. All other completed strict reports are retained
in the native build evidence directory; this packet qualifies only the receipt
renewal and supplies no native release or launch authority.

The old/new operation dictionaries and exact body hashes match for all four
operations under both disassemblers. Both full disassemblies and negative-mutant
disassembly records match too. Main and the independent build agent reproduced
this comparison. The checker/rules and queue source/license/algorithm declarations
remain unchanged. The retained historical operation review therefore applies
to the same bytes; no new human review is claimed.

| Receipt | Prior | Current |
| --- | --- | --- |
| Probe SHA256 |`84551849f1244cd0c7e9d1b05fbb9f55e74e4ab6fa7d6058fdb6fa97baec840c`|`1b4004ce6c9be1ab7915190cc328d69a41ae06609b4bef65b3ed0263009315c2`|
| Mutant SHA256 |`d123671a0218b1d1b23b6a4c2c79991794ecffed95a876d4aa06b966e14ac577`|`646d3fcc6679562fd5dc39446fa5f8310288c569a44074e29881798f16d4b529`|
| GNU version |2.46.0|2.47|
| LLVM version |22.1.6|22.1.6|

`compiler-comments.json` records actual non-executable ELF compiler comments:
the new file additionally records GCC16.2.1; the old records16.1.1. The byte
hashes describe actual whole files even though their reviewed disassemblies match.

Before activation, the unchanged checker ran with the real new probe/mutant,
both actual disassemblers and prospective renewed receipts. It passed all four
operations and rejected the mutant under both tools. `strict-check.log` and
`queue_codegen_report.json` retain that PASS. The prior receipts/report and
prospective records are retained verbatim. Active records change only two ELF
hashes, the GNU version and the evidence-report locator. All reviewed operation,
full-disassembly and rule-set hashes, review state and source declarations stay
equal. Provenance/schema/fixture/canonical/format checks pass.

The same isolated source directory must now advance to this committed revision
and pass the original CMake queue target without substitution or relaxed rules.
Its actual probe hashes must remain equal to these renewed values. The native
worker's final image/source identity, other required reports and targeted tests
must be collected after that update. This prospective renewal alone is not final
native release qualification. No sources, physical clock/Q15 qualification,
Window or experiment started. Stage17 remains complete.
