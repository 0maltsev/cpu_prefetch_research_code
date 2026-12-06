# D414 — Live Stage18 source pairs and owned native vectors

Date: 2026-11-30. Status: engineering implementation under accepted D402/D406.
No scientific design, experimental window or execution authority changes.

D413 provides point-in-time original-source provenance. Before a native consumer
can rely on those bytes, the parent needs a live owner and immutable descriptors.
Do not import S180's fixed 36-source/one-day ownership contract into Stage18.
Keep its implementation unchanged and reuse its narrow stamping, sealing and
identity-checked release primitives.

The Stage18 factory snapshots detached controls and all 864 original file stamps
before actual complete D413 verification, then requires unchanged stamps afterward.
Serialized reports cannot construct an owner. Each owner is bound to its creator
process/thread, observed boot ID and explicit finite deadline. Its lifetime fits
the prospective seven-day ceiling, without starting an experimental window.
Every use checks the complete original graph again.

Retain only one warmup/measurement source pair at a time. Reserve the active slot
before I/O or pinning, reject nested pairs, and select an even source ordinal plus
its immediate successor under the verified D411 mapping. A capture-ordinal helper
uses that same mapping. All source payloads remain accepted-generator original
big-endian bytes; no source is regenerated or automatically deduplicated.

Require caller-supplied whole-bank binary/metadata limits, sealed-pair payload
bytes, vector bytes, pair-loading duration, owner deadline and FD reserve. Admit
all 144 pairs against their exact declared counts before generation verification.
For counts `Nw,Nm`, sealed payload is `8*(Nw+Nm)` and sequential native-vector peak
is `max(16*Nw,8*Nw+16*Nm)`. Fixed scratch, allocator/kernel state, executable images,
pipes and other process memory are separate; neither number is an RSS budget.
Query the real FD soft limit before pinning/native inspection, allowing four
transient pin descriptors or twelve control descriptors plus the caller's reserve.
These are conservative component allowances, not full resource admission.

Pinning checks exact bytes/hash and publishes two read-only, fully sealed memfds.
An unpublished descriptor is closed if identity capture/registration fails.
Registered resources use recorded physical identities on cleanup; an unrelated
replacement FD is never closed. Cleanup runs even after expiry, changed originals
or caller exceptions. It also scans for surviving parent-process aliases and
poisons an owner after ambiguous/incomplete release. Known child inspection always
terminates/reaps before pair release. Arbitrary caller-created descendant processes
are outside this component; whole-process supervision remains a separate gate.

Add a separate cold native pair loader. Validate both descriptors, exact extents,
read-only seals, distinct physical identities, reserved aliases and aggregate
vector bounds before allocating vectors. Retain all 18 approved horizons and all
eight blocks. Load through the unchanged generic original-source reader; accept
valid empty sources without claiming capture/statistical acceptance.

Return `Result<shared_ptr<const LoadedPilotSourcePair>>`. The existing `Result`
copies its value, so returning vector containers directly would add another full
pair copy and break the stated peak. Sharing the owned result avoids that copy;
decoded values outlive both borrowed descriptors and copied result handles.

The dedicated CLI takes bounded metadata and inherited source FDs, protects the
recursive parser with a depth guard and reserves its metadata, executable and
standard-stream identities. It emits only request/provenance bindings, counts,
hashes and endpoints. It does not replay the generator: the live parent supplies
D413 provenance. The parent pins the executable/input, bounds both pipes, checks
one absolute deadline, validates strict output and preserves borrowed offsets.
Vectors created by this CLI disappear on child exit; the C++ API is the reusable
owned-vector seam, not a prepared capture plan.

Software verification uses tiny disjoint SOFTWARE expectations with the real
accepted generator, sealing and native loader. It does not generate or verify
approved-rate research sources. Exact-count native layouts/capture integration,
full memory/time budgets, clean release, review/access and readiness remain pending.

[Evidence and limits](../evidence/stage18/OWNED-SOURCES-D414-20261130-01/REPORT.md).
