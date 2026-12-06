# D449 — Release-backed checkpoint acknowledgement

Keep the authenticated v1 request unchanged: it names the exact original
checkpoint, independently reconciled counts and original deadline. Receive and
validate it before archiving or releasing originals. Add a separate v2 response
and fixed native `create_encoded` factory; neither side negotiates or falls back
between local-original retention and encoded release. The v1 factory and parent
retain their original behavior.

The v2 parent owns the exact release-capable Store and prospective admission
digest, and holds the original authenticated pending request. It accepts only an
actual D447 live release completion from that same Store and the identical pinned
worker object. Saved JSON, a separately pinned copy of the same PID and an
otherwise valid release from another admission cannot acknowledge this request.
Check pending seals, scope/root/inodes, original deadline, outcome and primary
gate against live completion twice, including immediately before atomic send.
The completion itself rechecks durable receipt bytes, archived records, absent
original names and actual live aliases. Finish D448's operation context before
ACK. The fixed caller must also finish source/replay cleanup before ACK so cold
work does not spill into the next recovery interval.

The new strict response binds the transaction, Store scope and admission hashes,
and records actual release and committed workspace credit. Its receipt reference
is the immutable transaction-named D447 release receipt. Native validates those
bindings, exact response version/status, receipt name/hash/size, count equation,
primary gate and false execution/final-custody/raw-release authority fields.
Native returns the release receipt's correct artifact role and schema identity.
FULL and primary FAIL are retained and stop continuation; genuinely UNRESOLVED
is preserved. A protocol or integrity failure stops without ACK or retry.

No scientific choice changes. This implements the already approved custody and
continuation conditions; it adds no public production admission issuer, full
native session selection, durable file sink, final family/exit custody or stand
qualification. Software test binaries use fixed compile-time peer variants and
constructed fixtures; no production software-mode override is introduced.
