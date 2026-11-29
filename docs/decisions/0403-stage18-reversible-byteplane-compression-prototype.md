# D403: reversible cold byte-plane compression prototype

Status: ACCEPTED ENGINEERING WORK under the owner's archive-optimization,
existing-storage and Stage18 continuation instructions. No scientific design,
active codec, historical archive or qualified measurement executable changes.
D402 remains proposed; no research measurement or source-generation authority
is inferred from this work.

## Mechanism and invariants

D401's complete context comparison still leaves a conditional1.45TB campaign
storage deficit. Raising zstd7 to9 saves only2.55% with35% more call time.
Test a separate byte permutation after the existing reversible clock predictor
and column/moddelta transform. Within each column of `n` little-endian uint64
words, map byte `(row,lane)` from `row*8+lane` to `lane*n+row`. Repeat separately
for each column. Row width, block decoded length and column order stay unchanged;
the final partial block determines its own `n`. The operation preserves every
bit, including sentinels, arbitrary padding and invalid values. It infers no
observations from sources and has no dependency on a permutation/schedule.

The candidate may compress repeated high-order bytes more effectively. No size
or time gain is assumed before a complete byte/hash proof. This is an isolated
prototype, not a durable container/profile implementation or admission.

## Implementation and verification contract

An independent Python slice-based forward/inverse and a bounded native loop
must agree on exact byte goldens, arbitrary bytes, partial/maximum geometry,
empty input and both directions. The native ABI accepts at most4MiB/8192rows,
requires whole uint64 columns and rejects invalid directions, null/wrapping/
overlapping nonempty buffers before access. Empty valid geometry is a no-op.
The caller owns accessible, live disjoint buffers. The implementation has no
allocation, I/O or shared mutable state. Python owns allocation and validates
exact types/deadlines before/after calls with no fallback.

Use a separate explicitly hash-bound sealed image containing this ABI and the
unchanged old inverse needed by its loader. Keep the old predictor image/source
and default codecs unchanged. The new library is never linked into the measured
worker. Require targeted native normal/ASan/UBSan tests, Python/reference/native
parity, affected regression checks, formatting and static analysis. No new
concurrency is introduced; TSan/measurement code-generation reruns are unrelated.

After local correctness, the finite stand study reads the same72 original
primary archives across18 predeclared D397/D399 contexts as D401. Compare
candidate zstd3/7 against the hash-bound historical D401 baseline7/9. Baseline
and candidate call times are from separate invocations; do not infer a controlled
performance speedup. Every source physical/canonical hash, frame, footer, EOF,
original identity and inode/mode/ownership epoch must match. Every new frame
must reconstruct exactly using both native and independent Python byte-plane
inverses, then the unchanged column/clock inverse. Compare full canonical hashes.

Predeclared software-study estimate10–15minutes, wall cap1200s, CPU1050/1100s,
address space512MiB, process-only requested/verified CPU2 affinity. Research
services must be inactive. Write no raw data/container file, alter no hardware,
consume no namespace and preserve every original. Return only code/reports/
manifests to the PC. Failure or cap leaves the proof incomplete, with no claims
from a selected passing prefix.

Component-accounted sizes must include explicit new profile/image/implementation
metadata and existing frame/footer overhead. They do not prove durable custody,
full operational throughput, all180 treatments or future longer-window entropy.
A future production codec requires its own explicit versioned envelope, reader,
durable publication/corruption/restart/dependency qualification and admission.
No working-copy release or archive-policy relaxation is authorized here.

## Evidence

The [evidence packet](../evidence/stage18/BYTEPLANES-D403-20261130-01/REPORT.md)
records fresh outcomes and resource implications. The immutable protocol,
[D402 proposal](0402-stage18-eight-block-pilot-design-proposal.md), complete
scientific matrix, strict measurement gates and final sizing requirements stay
unchanged. Failure to fit resources leaves launch blocked; codec savings cannot
establish pilot adequacy or replace a measured all-in campaign budget.
