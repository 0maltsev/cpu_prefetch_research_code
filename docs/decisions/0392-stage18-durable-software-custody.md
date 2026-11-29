# D392: durable archive and joined-recipe software custody

Status: ACCEPTED ENGINEERING WORK under the owner's Stage18 continuation and
archive-optimization instructions. This qualifies a separate software store;
it changes no scientific design, admits no collection and releases no copy.

Implement `stage18_cold_archive_v1.py` and `stage18_cold_store_v1.py` around
the D391 cold primitives. Preserve original CPFA2331 files and all joined
outputs. New stores are private, append-only software-qualification roots.
Their scope, receipts and recipes explicitly deny execution, release and
Stage18 authority. D233's scoped storage approval is not extended implicitly.

The new CP18AR01 container binds the complete canonical identity, source/code
closure, sealed native/zstd images and fixed compression profile. Each frame
binds its index, offset, decoded/encoded sizes, prediction origin and payload;
a separate canonical digest verifies both inverse implementations. A complete
footer, external physical and canonical sizes/hashes and EOF are mandatory.
Readers yield provisional bytes until exhausted. Primary metadata preserves
run identity and phase; partial failed evidence uses an explicit opaque byte
fallback without inventing complete rows or scientific validity.

A joined recipe retains both source references, exact reconstruction profile,
expected original joined size/hash and named prior validation binding. Rebuild
by accepted ordinal, preserving FULL in the primary evidence. The codec does
not replace independent run validation, schedules, node order, control evidence,
scientific gates or the original validation graph. Dependencies remain pinned;
there is no deletion, garbage collection, release or production adoption API.

Publication uses an exclusive pinned lock, no-follow directory descriptors,
private same-device roots, bounded census, conservative object/metadata quota
reservation and current free-space/inode checks. Both native and independent
Python inverses must exhaust the staged archive and match full hashes before
publication. Recipes similarly reconstruct twice before publication. Fsync
staging, publish without replacement, fsync directory entries, verify the
published physical object, then publish hash-bound receipt and commit.
Interrupted intents/staging remain retained and poison the owner; reopening
rejects incomplete transactions, missing dependencies, aliases and unowned
entries. No automatic recovery, retry or cleanup repairs an interrupted store.
This addresses accidental mutation/crash boundaries, not malicious-root or
hardware-firmware integrity and not an independent raw backup.

Acceptance requires focused real-filesystem positive/negative tests and a
bounded actual-stand qualification using separate derivative copies of one
already retained capture. Reopen the store and reconstruct both original
joined hashes with both backends. Preserve the historical data. Local test
results are software evidence only. Record the actual proof and remaining
admission/budget limits in the [evidence report](../evidence/stage18/STORAGE-D392-20261129-01/REPORT.md).

Actual acceptance:22 filesystem/codec cases, six registered Stage18 suites and
protocol/schema/canonical/format checks passed. The bounded actual-stand check
completed in493.788s, publishing four primary containers and two recipes. Both
original joined hashes matched both backends before publication and after a
fresh owner replay. New primary containers occupy126,654,248 bytes versus
287,546,631 original bytes for this capture. No source/working copy was released.
The historical services remain inactive/successful with zero restarts. This is
one-capture software qualification; full campaign budget, scientific access,
production admission and execution authority remain unresolved.
