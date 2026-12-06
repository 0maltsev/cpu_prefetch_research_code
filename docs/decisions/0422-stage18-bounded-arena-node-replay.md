# D422 — Bounded shared-context arena and original node replay

Date: 2026-11-30. Engineering implementation under accepted D402/D406.
No scientific seed selection, geometry observation, experiment or readiness grant.

Add a Stage18-owned deterministic replay object bound to the complete D411
candidate declaration, one of48 shared contexts, that context's block seed and
exact arena/node namespaces. It is shared across the30 package/state/load cells
of that block/placement/working-set context. Load, package and hardware state do
not enter its derivation. Geometry remains explicitly declared and unobserved;
its prospective selection/layout admission stays the caller's responsibility.

Preserve the accepted key domain, Philox/rejection stream, Fisher-Yates algorithm
and purposes `event-order`, `event-payload` and `node-order`. Payload draw ordinal
is physical record index. Reproduce canonical length-prefixed BE64 content, order
and signed cyclic-delta hashes, including zero padding and wraparound. Hash padding
in bounded chunks; do not allocate a full native arena or change the frozen domain
literal to match a newer protocol label. The original node publication has C+1
LE64 words for every package and a different raw-file hash domain.

Keep the S180 wrappers, record-count cap and six-context cache unchanged. The new
object owns three packed Q arrays for event order/payload and C+1 node permutation.
The peak logical packed payload, including a uint32 (2(C+1)-1) delta histogram, is
32C+12 bytes. Require explicit record-count, packed-payload, logical record-byte
work and absolute deadline bounds before allocation; require power-of-two native
capacity, line/page geometry and an overflow-safe uint32 histogram domain. This is
not whole-process RSS or sort/archive/runtime admission. Fixed-state arrays,
64KiB-or-smaller padding/I/O buffers, allocator state and interpreter overhead are
separate. No automatic all48-context cache is introduced.

Deadline checks interrupt indexed shuffle/rejection, padding/hash and histogram
work. A reusable owned object binds creator PID/thread and a finite lifetime within
the existing prospective cap; it does not start that operational window. Its seal
covers exact scalar types, metadata, lifetime/creator values and packed bytes.
Any failed integrity/lifetime check latches failure; restoring edited values cannot
make the object usable again. A caller cannot supply independent record/payload
arrays to the capture adapter.

Recompute cyclic node-pattern counts, logical pages, shortest period (from the
complete permutation), signed modal ties and inclusive one-percent thresholds.
Retain failed patterns; never reseed. A failed native preparation pattern blocks a
success receipt before writes. This does not replace low-effective-count handling
or a zero-loss gate with a retry. Genuine FULL/low/undefined results remain retained.

Bind native arena publication hashes/layout to deterministic replay. Check only
recorded shared identity/lifetime/context flags and declared shared-address bounds,
not physical mapping identity. `node_bytes` is an address; require its page alignment
and C+1 line-stride extent inside the declared queues region. Keep observed geometry,
residency, hardware, physical arena immutability and family lifetime unqualified.

Read every original node word through a retained descriptor and compare with the
replayed permutation. Check exact size, SHA, EOF, role and stable identity, including
all four raw primaries and both output aliases before invoking D421. Hold the five
originals and directory guards through final receipt validation. Recheck replay
integrity before final file hash/epoch/namespace checks so integrity work cannot
hide an input/output mutation. Preserve originals/partial candidates on failure.
D421 gains an optional verified owned root FD to anchor nested reconciliation;
its default behavior and all S180/native source bytes stay unchanged.

This establishes deterministic replay/publication consistency and original node
bytes, not original native control custody, qualified publisher, actual readonly
mappings, full native controls, empirical validity or execution. Residency, hardware,
private/shared cleanup and recovery/restoration, bounded controller/custody,
complete memory/storage/analysis/runtime, access/review and readiness remain separate.
Software fixtures are explicitly tiny-rate/construction-only and grant no research
performance or approved-rate source-generation claim.

[Evidence and remaining work](../evidence/stage18/ARENA-D422-20261130-01/REPORT.md).
