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
