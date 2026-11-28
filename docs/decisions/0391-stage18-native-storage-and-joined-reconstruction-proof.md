# D391: isolated native storage primitives and joined reconstruction

Status: ACCEPTED ENGINEERING WORK under the owner's Stage18 continuation,
archive-optimization and existing-storage instructions. This introduces no
scientific design change, admission, data deletion or new experiment.

The D390 Python predictor preserved bytes but had material preprocessing cost.
Implement the identical operation in an isolated cold shared library, linked
with the unchanged D252 column inverse. This library is not linked into the
qualified measurement executable. The old archive encoder, source profiles,
all original artifacts and frozen native AE221 remain unchanged.

The native ABI rejects invalid geometry, oversized blocks, unsupported workers
or directions, null/wrapping/overlapping buffers and misaligned/aliased metadata
before touching them. It accepts disjoint unaligned byte buffers. The caller
still owns accessible object lifetimes; integer range checks cannot establish
memory accessibility. There is no allocation, I/O or mutable global state in
the native primitives. Unsigned modulo arithmetic preserves arbitrary values.

`NativePredictor` takes an explicitly owned, hash-bound, sealed `NativeInverse`
image. It does not search for a library or install a global replacement.
The new image exports the original inverse plus predictor and forward-column
functions. The existing loader retains the sealed descriptor for the image's
lifetime. The wrapper bounds inputs and checks deadlines before/after calls;
there is no Python fallback. The nonsanitized image depends only on libc.

Implement a separate provisional joined-byte reconstruction stream for the
existing S180 primary format. Its24 words, run-ID prefix/padding and unsigned
latency differences exactly follow the original independently validated join.
Join by accepted ordinal; check repeating record indices only for consistency.
FULL is retained in the source and produces no consumer/joined event. Unknown
flags, mismatched counts/identities, missing/extra rows and nonrepresentable
differences fail rather than being repaired. All-FULL and empty streams yield
the original empty joined byte sequence without granting scientific validity.

This stream is a **reconstruction codec, not independent run validation**.
Its bytes remain provisional until callers authenticate and exhaust both raw
sources and compare the complete expected joined size/SHA256. It opens,
publishes, releases and deletes no files. It does not replace provenance,
arena/schedule/control checks, tail gates, access controls or archive custody.

Qualification evidence:593 native checks pass normally and with ASan/UBSan;
five native/Python parity and seven reconstruction cases pass, together with
the existing18 Python cases. Static analysis passes after explicit size-type
fixes. Three scoped test-only annotations cover deliberately forged addresses
used to exercise rejection before access. Initial diagnostics remain retained.
Format/protocol/schema-fixture/canonical checks pass. No concurrency is added;
ThreadSanitizer and timed-worker codegen reruns are not relevant to this change.

On the stand, the same eight D390 frames give identical encoded results;
forward predictor/columns time falls from0.348895s to0.007235s. A separately
bounded complete-capture proof then reads and verifies four original primary
archives, roundtrips1834 archive blocks/2222380392 canonical bytes, and reconstructs both
joined streams/1800115920 bytes in memory. Every complete physical/canonical
source hash and original joined publication hash matches. The proof takes
49.134s and writes no raw/joined files. It does not reassess scientific validity.

This establishes full-capture byte equivalence for the retained capture only.
No new archive envelope, durable publication, dependency-retention/recipe
provider, independent complete codec inverse/release workflow or quota budget
is admitted. Future source-backed joined storage must pin every dependency
and exact reconstruction implementation, enforce sealing/custody and verify
complete byte/hash reconstruction before releasing working copies. Invalid
or partial evidence requires its own lossless representation. Existing joined
outputs and failed evidence are preserved; no release authority is inferred.

See [actual proofs and limitations](../evidence/stage18/STORAGE-D391-20261129-01/REPORT.md)
and [the Stage18 plan](../STAGE18_PREPARATION_PLAN.md).
