# D426 — Native cold Stage18 capture publication

Date: 2026-11-30. Engineering implementation under accepted D402/D406.
No scientific amendment or research execution authority.

Add a separate native publication library accepting a live D415 bound capture,
the caller-authenticated full D411 prospective row/declaration digest, quiescent
typed observations, an artifact sink and explicit finite quotas/deadline. Keep
publication outside the measurement loop. Validate block/context/run/package,
requested hardware, load, original source coordinates, native layout and shared
object identity before writing. Compare any prepared schedule against its owned
original values, retaining duplicate deadlines. Bound dynamic metadata work and
text before copying the prospective binding; own that copy before sink callbacks.

Emit six originals: four independent raw streams, node order and a distinct
Stage18 control document. Reuse the existing scalar/raw/control encoders through
an internal helper; leave the S180 publication function unchanged. Omit S180's
two redundant little-endian schedule copies. This neither deletes nor releases
the externally retained original source bank, whose authentication and custody
remain caller responsibilities. Preserve empty/partial phase evidence and unknown
observations. Derived requested geometry never becomes verified geometry or
hardware state. All execution/inference authorities remain false.

Reserve all retained raw/node bytes and the requested control allowance against
the total output quota before any writes. Check actual sink bindings against
role/schema/media/name/size/hash. Bound input items/text, metadata nesting and
deadline checks; reject expired, zero or more-than-seven-day prospective deadlines.
The deadline is a CLOCK_MONOTONIC publication limit, distinct from measurement
MONOTONIC_RAW observations; it starts no operational window. Check encoded control
size after serialization. A late failure can leave five or fewer published
originals, which are retained without retry, truncation or cleanup by this API.
These bounds are not a whole-process RSS guarantee, an interruptible sink syscall
or a total runtime qualification. Sinks must supply their own durable custody.

Verification uses test-linked software observations and sealed tiny original
sources, never approved-rate research source generation. R0 software runtime
observations exercise both raw phases; other package bindings preserve absent
observations. Native capture dispatch, MSRs and physical NUMA/lock qualification
are not exercised. Eight native cases include all ten paired settings, an actual
200-second prospective window, eighth-block ordinal1349, input/output limits,
binding mutation, failed evidence and false/failed sink receipts. Seventeen
affected native tests pass normally and under ASan/UBSan; a separate Python
checker decodes emitted originals, compares accepted deterministic arena/node
replay, checks raw/checksums and reconstructs both joins in both builds.

Next implement/qualify the bounded native family controller, restoration/recovery
and original-frame/archive custody. Native publisher/layout binding through the
full control validator, physical observations, whole memory/storage/time budgets,
restricted analysis access, review and exact-release/readiness admission remain
required. Stage17, protocol versions and the approved scientific design stay
unchanged. No experiment is launched by this decision.

[Evidence and exact limitations](../evidence/stage18/PUBLISHER-D426-20261130-01/REPORT.md).
