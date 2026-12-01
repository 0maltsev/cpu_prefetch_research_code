# D459 — Bounded accepted schedule candidate encoding

Long D402 schedules cannot be prepared by retaining a Python integer list,
encoded artifact and decoded-hash preimage for every event. Add a cold streamed
candidate writer using the unchanged accepted Philox key/draw, Decimal80 context,
exponential transform, cumulative addition, floor/absolute mapping and exclusive
horizon. Preserve the terminal draw and all overflow/nonprogress failures. A
prospective count limit stops incomplete; it never clips, redraws or retries.

Use a caller-owned fresh private singly-linked read/write file, fixed monotonic
deadline and64KiB write/read blocks. Fsync the completed candidate, then reread
all bytes with epoch checks, verify the artifact hash and compute the exact
length-prefixed decoded hash after the final count is known. Extract only the
unchanged metadata construction from the materialized generator, so both paths
share identical envelope/derivation encoding and zero-self hash profiles. No
schema, RNG, rate, seed, scientific horizon or inclusion rule changes.

Eleven new cases pass normally and with debug allocation: exact oracle bytes,
all metadata/hashes across rates/origins/roles, empty sources, exact terminal
ordinal, finite count exhaustion, multiple64KiB boundaries, short writes/reads,
actual byte corruption, same-byte late epoch change, linked/nonempty/positioned
files, expired/regressing clocks, invalid bounds/RNG and Decimal nonprogress.
All eight original generator cases pass in both modes, including accepted
Decimal goldens and the independent pure-Python decimal implementation.495
schemas, formatting, protocol integrity, fixtures and canonical checks pass.
No C++ behavior changes; Python debug checks cover this boundary.

This library creates temporary software-test candidates, not an authorized
scientific bank. The future fixed source owner must establish namespace/seed-role
freshness and randomization provenance, actual per-child resource readbacks,
durable exclusive publication, complete unchanged accepted-generation replay,
all original epochs and actual child cleanup before using sources. The helper
confers none of those authorities. Failed candidates remain caller-owned.

Stage17 is complete. Stage18 stays unlaunched and BLOCKED. Next: parallel fixed
source author/verification and live ownership, measured complete source/archive/
analysis resources and time, fixed supervision/exact admission, physical/access
qualification and a clean release. Keep all1440 captures and the original7-day
cap; provide a measured whole-programme estimate before starting that window.
