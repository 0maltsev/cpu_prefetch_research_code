# Stage18 cold-storage software qualification format

[D392](decisions/0392-stage18-durable-software-custody.md) defines this
engineering candidate. It is not an admitted scientific storage policy or a
working-copy release mechanism. The old CPFA2331 containers and all original
joined files remain unchanged. Refer to the
[qualification evidence](evidence/stage18/STORAGE-D392-20261129-01/REPORT.md)
for the tested source capture and limits.

The archive starts with eight bytes `CP18AR01`, a little-endian uint64 canonical
JSON header length, and that header (at most 65536 bytes). The header names the
complete canonical artifact identity, codec profile and exact implementation,
native image and zstd image hashes. Primary identities retain worker, run ID,
phase, canonical size/hash and row geometry. An explicit byte fallback retains
partial/invalid evidence and its context without claiming complete rows.
The predictor's inferred origin is codec metadata, not verified hardware state.

The fixed profile is clock-residual prediction, uint64 column/modulo-delta
transform and zstd 1.5.7 level 3, window_log22, no dictionary, one synchronous
worker, content size and checksum. Primary blocks contain at most 8192 complete
rows and 4 MiB; opaque blocks contain at most 4 MiB. Arbitrary source chunking must
produce the same archive. Empty artifacts have zero frames and a full footer.
The loader verifies each exact image's hash and seals it in a retained memfd;
it performs no library-path search for the candidate codec.

Each frame contains these fields, followed by the encoded payload:

| Field | Bytes |
| --- | --- |
| index, canonical offset, decoded size, encoded size, predictor origin | Five little-endian uint64 values, 40 bytes total |
| SHA256 of the preceding 40 bytes concatenated with encoded payload | 32 |
| SHA256 of the canonical decoded block | 32 |

Frame overhead is 104 bytes. The reader enforces exact order, sizes, profile,
single-frame zstd content, predictor metadata and canonical block hash. It
rejects concatenated/trailing frames. The 56-byte footer contains `CP18END1`,
uint64 frame count and canonical size, then the full canonical SHA256.
Success also requires exact EOF and externally pinned whole-container size
and SHA256. Yielded blocks remain provisional until all these checks finish.

The store is a new private directory with same-device `objects`, `recipes`,
`receipts`, `intents`, `commits` and `pending` directories. Scope binds root
identity, a nonce, store ID, codec profile and quota. It denies execution,
release and Stage18 authority. Owner lock identity, directory identities,
permissions and source stamps remain checked during use. Metadata is canonical
JSON and bounded to 65536 bytes. The bounded inventory charges at least actual
allocated filesystem bytes and detects new, changed, missing or aliased files.
Admission reserves worst-case encoded size, metadata, files/inodes and a free
space reserve. This is not a campaign-wide capacity or duration forecast.

For each publication the store durably creates an intent, writes and fsyncs
staging, and completely reconstructs the canonical bytes with both the native
and independent Python backends. It publishes the object without replacement,
fsyncs directory changes, verifies the final physical hash/stamp, then publishes
its receipt and hash-bound commit. Completed objects/recipes/receipts/commits
are read-only. A fresh owner replays the complete intent/commit graph and
checks all dependencies. Incomplete publication remains retained and blocks
reopening; it is not silently repaired, retried or adopted.

A joined recipe contains exact producer/consumer archive references, the
versioned reconstruction implementation, expected canonical joined size/hash,
run/phase identity and a named prior validation record binding. Source rows
reconcile by accepted ordinal; repeating record indices are consistency fields.
FULL observations remain in the producer stream. Both inverse backends must
reconstruct and hash the entire joined stream before recipe publication.
A caller must again exhaust every provisional read to establish success.
The prior validation binding records provenance; it does not reassess or grant
scientific validity. Original schedules, node order, controls, arena checks,
validation graph, tail gates and access policy remain separate requirements.

There is no deletion, garbage collection, original-copy release or production
adoption API. Loss of the stand filesystem can still lose every stand-only
copy. The software qualification adds no independent backup, scientific access
trust, final Stage18 plan, execution authority or total resource budget.

D395 adds source recipes under software-store scope version2
(`cpu-prefetch-stage18-software-custody/2`). It explicitly rejects version1
roots; the original D392 root/readers/evidence remain available under their
original versions. CP18AR01 payload framing and zstd/native profiles are
unchanged. There is no migration or automatic adoption.

A `cpu-prefetch-stage18-source-recipe/1` record points directly to one committed
opaque archive of `SCHEDULE-DEADLINES-U64LE-v1` or `NODEORDER-U64LE-v1` bytes.
It retains the distinct original artifact ID, exact canonical size/hash/format,
run/phase, registered context and parent-plan digest, plus prior-validation
binding. Prepared schedules retain their actual run/phase; node order retains
null run/phase. Whole uint64 byte lengths are required for this representation.
Partial evidence remains retainable in ordinary opaque archives and cannot be
promoted into a valid source by aliasing.

Every dependency must be a direct committed archive in the same store, with
matching canonical format/size/hash. Recipe chains, primary-worker dependencies
and cross-store references are rejected. The caller explicitly provides each
reference; the store does not discover matching content or silently deduplicate.
Both reader backends exhaust and hash the payload before recipe publication;
every later read is provisional until complete archive/target EOF validation.
Opaque payloads share one pinned zstd implementation between the two reader
backends; no independent-zstd claim is made. Original-byte reconstruction
qualification provides the separate authenticated source reference.

Source sharing preserves logical identities and introduces no new independent
scientific observations. Correct schedule generation, seed/role/block membership,
source pairing and all scientific gates remain independent-validator obligations.
There is no new permission to release sources, remove historical duplicates,
reuse a source with an incompatible plan, or admit production sharing.
See [D395's actual two-content stand proof](evidence/stage18/SOURCE-D395-20261129-01/REPORT.md).

D396 adds bounded explicit compression choices3/5/7/9 to the cold codec.
The default remains3 and retains its original profile ID/known bitstream.
An explicit choice is fixed through the constructor/public read-only property;
profile IDs use `-L3-`, `-L5-`, `-L7-` or `-L9-` and record that exact level.
Window, checksum, content size, dictionary, synchronous worker, image binding,
framing and canonical bytes remain unchanged. Unsupported types/levels fail.
A wrong-level reader/store profile is rejected even if zstd could decode it.
No per-block adaptive level selection or production default change is added.

The [D396 stand comparison](evidence/stage18/PRIMARY-D396-20261129-01/REPORT.md)
roundtrips a complete retained capture at each level. Its new sizes account for
encoded bytes plus framing; they are not new durable file publications.
Scientific counts, all-context/long-window ratio coverage, control-layout costs,
complete workflow timing and final production profile/admission remain pending.

D409 adds a separately scoped complete cold-capture qualification driver and a
pool capped at two isolated processes. It preserves the existing v4 codec,
Store ownership, transactions and inverse checks. All eight caller-pinned
originals publish: four primary streams, control, node order and both schedules.
The three source payloads also receive separate original-identity recipes;
both joined identities remain dependency-pinned recipes. Stores are private
per worker, so no cross-store source sharing or concurrent Store mutation is
introduced. Every duplicate fixture payload is charged.

The driver additionally checks both complete joined streams with the original
Python inverse/joiner and explicitly checks the other four originals. After
closing/reopening it completely reads all eight originals and both joined
identities through both native/reference paths. These fixed six Python and
twenty reopened paths are identical in serial and concurrent software trials.
This verifies bytes and custody, not scientific controls, source semantics,
D402 stability/covariance or run validity.

The outer `capture-bytes.json` records `VERIFIED_BYTES`, with an explicit
requirement for an owned-worker completion and successful exit. It grants no
success merely through file presence, including after an interrupted sync.
The parent requires the verified READY/gate/DONE/zero-exit sequence and a fresh
hash of that bounded canonical record. Requested and verified CPU/AS/CPU-time
limits are separate fields. A failed worker stops the batch and triggers bounded
kill/reap; partial roots remain retained. Aggregate shard-quota/manifest/inode
preflight is explicitly not a kernel filesystem/cgroup reservation or production
resource admission. [Decision](decisions/0409-stage18-complete-cold-capture-lifecycle.md)
and [finite retained-data evidence](evidence/stage18/LIFECYCLE-D409-20261130-01/REPORT.md).
