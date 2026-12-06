# D395: software qualification of shared immutable source payloads

Status: ACCEPTED ENGINEERING WORK under the owner's explicit approval to
continue source-sharing/compression qualification and pilot-budget preparation.
This grants no scientific numerical choice, new experiment, production custody
admission, historical recompression or working-copy release.

The D394 census finds540 existing schedule/node-order archives with42 distinct
canonical contents. Implement a source recipe pointing directly to one immutable
payload archive while retaining each original artifact ID, canonical format,
size/hash, run/phase, registered context and parent-plan hash. Preserve the named
prior-validation binding as provenance metadata; it does not grant scientific
validity or prove correct seeds/schedules. Only whole uint64 prepared schedules
and node orders are eligible. Other/partial evidence stays losslessly retainable
in the existing opaque archive representation and cannot be promoted by aliasing.

There is no automatic discovery/deduplication, path adoption, hardlinking of
committed payloads, recipe chaining or cross-store dependency. The caller must
explicitly choose a committed direct payload with the exact canonical binding.
Source identities remain distinct. The independent scientific validator still
must establish pairing, source generation, role/seed/plan membership and every
other run gate. Identical hashes do not manufacture independent observations.

Store scope version2 recognizes joined recipes and the new version1 source
recipe. Version1 scope roots are rejected rather than silently migrated; their
original embedded readers/evidence remain available unchanged. The archive
container/profile and native image remain unchanged. New source closures are
explicitly hash-bound before qualification. Sharing is reference-based; it does
not add filesystem hardlink aliases or deletion/garbage-collection capability.

Use the existing fsync/noreplace intent/receipt/commit protocol and quota checks.
Before source-recipe publication, fully exhaust its payload under both reader
backends and verify the complete expected canonical size/hash. Reopen and check
all dependency bindings/stamps and recipe hashes. Every read remains provisional
until EOF. For opaque payloads the two backends share the same pinned zstd
implementation; this is not a claim of two independent zstd implementations.
The actual stand proof also checks original CPFA source reconstruction and its
externally authenticated full physical/canonical hashes.

Acceptance requires real-filesystem tests for exact distinct identities,
reopening, malformed metadata, missing/changed dependencies, no chaining,
interrupted inverse/publication, quota exhaustion, partial evidence, provisional
EOF and old-scope rejection. Then perform a finite stand software check using
separate copies of one full10-way schedule group and one30-way node-order group.
Preserve every original and failed artifact. Actual compression/recipe/metadata
costs from this proof apply only to those retained sources, not all future
long-window sources or an admitted campaign budget.

No numerical horizon, pilot count, bootstrap convention, stability tolerance,
final count, storage policy or operational window is chosen here. The D394
profile remains planning-only. Record actual evidence and limitations in
[the qualification report](../evidence/stage18/SOURCE-D395-20261129-01/REPORT.md).

Actual software acceptance:34 real-filesystem/codec cases and six registered
Stage18 suites pass. The three-minute-capped stand check completes in24.537s,
fully verifies40 originals, publishes2 shared payloads/40 identity recipes and
passes80 complete reopened readbacks. Allocated derivative-store usage is
8,126,464 bytes versus157,629,482 original container bytes for these contents.
No original changes or scientific measurements occur. These results qualify
only the exercised software/data; main-study storage policy, all-context
compression coverage and complete scientific/resource admission remain pending.
