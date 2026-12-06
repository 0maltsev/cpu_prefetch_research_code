# D509 — Preserve the original source metadata encoding

The first root-stand D508 SOFTWARE integration rejects authentic generated
source metadata before installation or any replacement Window. The retained-byte
helper wrongly applies the archive's exact JCS-I64 object parser to source
envelopes/derivations, whose original accepted encoding is different.

Retained custody must verify exact original identity, size and SHA256 and copy
those bytes without reencoding. It must not impose an unrelated canonical form.
Keep exact JCS checks on the actual operator's own root records; remove the
extra JCS parse only for the already hash-bound216 source artifacts. Their
content and accepted-generation semantics remain checked by the unchanged
independent replay into a new live bank before use. Invalid bytes cannot pass
that later semantic gate merely because they have a custody hash.

A focused regression preserves pretty source metadata byte-for-byte; it fails
on the old helper with the same exact-JCS error. All previous mutation, alias,
hash, ownership, census and bound checks remain unchanged. Preserve failed
SOFTWARE candidate c467e1ae and its report; it never received source/Window or
measurement admission. No scientific choice, D507 authority, native code,
source byte, seed, namespace or numerical convention changes.
