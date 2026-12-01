# D451 — Archive-backed final capture validation

Eight cases pass normally and with Python debug allocation: seven integration
cases (136.01s/164.72s) and one targeted combined-close fault (47.80s/57.17s).
The normal/debug integration suites ran before the final close-error branch fix;
that branch is independently tested after the fix. No native codec source or
measurement loop changes. Their existing sanitizer evidence remains applicable.
Formatting, protocol/schema fixtures and canonical checks cover493 schemas.

The new adapter obtains checkpoint, analysis and control metadata from the actual
owned version2 Store. Native and independent reference reconstruction match.
Exact declaration/source/replay/phase bounds, original identities, release chain,
original deadline, publication hashes/counts/checksums and numerical population
must agree. Prospective plain controls are frozen once; the whole declaration
retains D411's separate bound. Full controls/shared cleanup are checked by the
original D423 validator using the saved post-private-cleanup result and caller's
observed context cleanup. The returned D424 report and D425 frame exactly equal
full D429 validation of the original files in the software equivalence case.

Only three metadata objects are decoded through each backend. Raw decoding and
numerical analysis are explicitly forbidden during the equivalence call. The
immutable archived D444 raw/arena/numerical result is reused unchanged, with the
new wrapper explicitly reporting zero final raw analyses. This preserves all
observations, true FULL, low/undefined effective counts and original outcomes.
No whole-campaign speedup or runtime estimate follows from these PC tests.

Control reconstruction uses a fresh disjoint private namespace with separately
recorded original/regenerated physical identities. After full final guards and
self FD/mapping checks, durable validation/cleanup intent precede unlink and
directory fsync; completion follows. Authoritative archives/sources remain.
Corruption, altered frozen controls, late mutations, live aliases, quota failures
and repeated finalization stop and retain evidence. A primary metadata failure
survives a second close error, and all owned descriptors still close.

Initial tests exposed an overly strict canonical-key-order assumption for original
checkpoint JSON and the whole declaration incorrectly charged to the small
per-capture allowance. Both were corrected without changing original bytes or
scientific limits; the initial logs remain. No stand command, hardware/data/service
change, source generation, operational window or research measurement occurred.
All raw inputs here are constructed software fixtures; temporary test data is
cleaned by its owner. No independent review is claimed or required under D442.

Stage17 remains complete. Stage18 remains unlaunched and BLOCKED. This adapter
establishes recorded consistency, not physical qualification, process exit,
execution admission or final custody. Next integrate the native worker entry,
fixed supervisor/exact admission and actual native-ledger/family/observed exits,
then complete stand sources/layouts, resources/runtime/clock/Q15/control/masked
access and clean release/readiness. Give the complete measured estimate before
launching any experiment.
