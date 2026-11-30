# D413 — Complete Stage18 original-source provenance

Date: 2026-11-30. Status: engineering implementation under accepted D402/D406.
No scientific method, source-generation authority or execution gate changes.

D411 declares 288 source slots across eight blocks and all 18 contexts; D412
can size their ceilings. Actual counts, original bytes and accepted generation
must be verified separately before native source integration. S180's verifier
binds 36 sources and its historical blueprint. Keep that entry unchanged.

Add a distinct Stage18 expectation mapper and point-in-time bank verifier.
Expectations derive exclusively from complete authenticated D411 replay. Preserve
each block's candidate master seed, each phase's seed/parent/namespace identities,
WARMUP/PILOT role, exact origin, duration and nominal rate. Convert events/second
to reduced events/picosecond using exact rational arithmetic. The native schedule
identifier is the D411 binary artifact identifier, as recorded in D412.

The inherited accepted generator represents `horizon_ticks` as a duration;
D411's `horizon_ticks` is an absolute endpoint. Project `duration_ticks` into the
generator specification. Do not copy the absolute endpoint into a duration field.
Original binaries retain `SCHEDULE-ABS-U64BE-v1`; the separate historical
little-endian archive recipe is not used or changed.

The caller supplies all 288 original binary/envelope/derivation bindings and
counts. Snapshot controls before original-file I/O, require exact record fields
and coordinates, count ceilings, unique artifact IDs/paths and checked `8N`
extents, and admit separate aggregate binary and metadata byte budgets before
the first original read. Counts are declarations until byte and generator replay
complete. Retain empty warmup and measurement sources; provenance success makes
no claim that an empty source passes later native or statistical gates.

Reuse the unchanged S180 verifier's per-source Philox/Decimal80 and original-file
checks. It verifies original metadata/self hashes, roles, ancestry, exact rate,
complete binary bytes, decoded hash and the first excluded terminal draw.
Truncation with freshly computed binary/envelope hashes must still fail. A local
reader bounds JSON nesting before the inherited parser, which already rejects
duplicate keys and noninteger numbers. Original paths must be absolute, regular,
not symlinked or group/world writable; distinct paths cannot alias the same inode.
Derivation record identities are unique across the whole bank and bounded to 256
UTF8 bytes before replay. This aligns output with its strict bounded schema.

Issue success only after all 288 sources, final original-file identity readback
and a final deadline check. The detached result binds the complete declaration
and exact counts/hashes. It explicitly distinguishes generator replay from
writing new source artifacts. It is point-in-time evidence, not a live owner:
no descriptor sealing, native vectors, namespace leases, source author, hardware
actions or admission are created. Native source ownership, fresh counts/layouts,
memory and complete time budgets remain separate work.

Software byte tests use disjoint SOFTWARE identities and explicitly substituted
tiny-rate expectations to keep fixtures finite. Actual D411 replay, accepted
generation and filesystem checks remain real. Unpatched tests cover all approved
288 expectations and reject those tiny-rate originals at the approved rates.
These tests qualify software behavior only; they do not verify approved-rate
research source bytes or randomization/namespace provenance.

[Evidence and remaining gates](../evidence/stage18/SOURCES-D413-20261130-01/REPORT.md).
