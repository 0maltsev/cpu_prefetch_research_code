# D419 — Original-source-bound complete raw-phase analysis

Date: 2026-11-30. Status: engineering implementation under accepted D402/D406.
No experiment, source generation, capture admission or full-run validity decision.

Add a separate complete-phase validator joining D411 declarations, the live
D413/D414 original-source owner and D416 numerical analysis. Do not widen the
public S180 parser's fixed5s/1s durations, source-count caps, record-count cap or
six-context cache. Reuse only its generic private reconciliation implementation,
whose checked wire/ordinal/clock/checksum behavior does not depend on those caps.
Issue a distinct Stage18 reconciliation version so a long-window receipt cannot
be mistaken for a qualified S180 result. Preserve the old source bytes unchanged.

Full D411 replay selects the exact capture, phase/run identity, source ordinal,
origin, horizon, duration and prospective count ceiling. Require the actual live
D414 owner/pair with that complete declaration. Read the original sealed BE source
using bounded pread, verify its whole extent/hash, preserve borrowed offsets and
check the pair before and after analysis. No detached provenance report, source
prefix, redraw or canonical publication surrogate replaces the original body.

Actual clock-origin, phase-origin, drain-deadline and checksum values remain
caller-supplied observation metadata. Check their exact integer units, range,
conversion and ordering; do not invent a physical clock value or claim actual
window release from internal consistency alone. Likewise snapshot/hash explicitly
declared packed arena order/payload inputs and check their permutation/extents,
without claiming native arena reconstruction or hardware state verification.

The two independently observed primary files must each pass their exact original
size/hash/EOF and stable-read checks, row identity/padding and physical alias checks.
Require every original source arrival to have one producer row; distinguish FULL
from accepted rows and reconcile accepted ordinals with independent consumer rows.
The repeating record index remains only a validation field. Check publication and
timestamp brackets, source arrival translation, FIFO/order, exclusive drain limit,
payload checksum, canonical joined rows and additive latency partitions.

Use the original scheduled-arrival cohort, including normally drained completions.
Do not call the decoder-v2 Q16b completion-inside-window counting entry. Correctly
reconciled FULL data remains retained and fails phase zero loss separately. Warmup
FULL is reported without supplying measurement latencies or assigning measurement
estimability; this alone makes no claim about the later reset/lifecycle validity.

Only measurement's complete checked chronological latency array enters unchanged
D416 analyze_run. Preserve its method, count/digest, undefined outcomes and exact
primary effective-count gate. The explicit positive numerical sample ceiling is
the D411 prospective ceiling, never an invented actual count for an empty source.
Actual schedule/producer/accepted counts remain independently exact, including zero.
The returned numerical report retains its original false raw-validation fields;
the separate outer receipt establishes the specific checked-byte data flow.

Candidates are fresh private caller-owned files and remain unpublished. Reject
physical aliases of any original bank artifact or sealed source before writing.
Independently recheck the joined extent/hash under stable before/after epochs at
the generic-kernel handoff; then bind that epoch through numerical work. Recheck
candidate epoch, live sources, descriptor offsets and the original deadline after
numerical/schema work. Failure issues no success receipt; callers must preserve
original primaries, partial candidates and the bounded failure audit. This primitive
does not collect, retry, delete, release, advance the family or authorize a capture.

Explicit schedule-payload and record-count bounds limit packed inputs, but do not
admit whole-process RSS, sort memory, scratch, archive custody or operational time.
The full native-control/window/arena/lifetime/restore checks and source publication
binding remain separate integration work. A successful raw receipt is not an
empirically valid capture, full family, approved resource budget or readiness record.

Software fixtures use the unchanged accepted generator at explicitly substituted
tiny SOFTWARE rates and constructed primary observations. They establish software
correctness only, not approved-rate research sources or physical performance.
Stage17 and all earlier scientific/implementation bytes remain unchanged.

[Evidence and remaining work](../evidence/stage18/RAW-PHASE-D419-20261130-01/REPORT.md).
