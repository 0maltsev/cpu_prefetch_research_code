# D408: bounded native joined reconstruction with explicit profile binding

Status: ACCEPTED ENGINEERING WORK under CPU-research continuation/archive
optimization authority. D402 remains approved for implementation only. Change
no scientific setting, gate, cohort, count/window or measurement executable.
D407 attributes about50% of its core software proof to joined processing outside
decoder calls. Replace that per-row Python work only in an explicit new profile.

## Preserved reconstruction and finite memory

The standalone native batch validates exact run prefixes/padding, producer
logical sequence, accepted flags15/FULL1, accepted ordinal and repeating record
index agreement. FULL consumes only producer input and requires accepted-only
fields zero. Repeating indices remain validation fields, never global IDs.
Every original24-word joined field and nine nonnegative uint64 differences
must match the unchanged Python definition; negative differences fail, without
clipping/repair. All raw producer/consumer evidence stays retained separately.

The batch consumes bounded partial producer/consumer blocks, reports exact
progress and stops for consumer/output backpressure without skipping events.
Each input is at most4MiB/8192rows; output at most4MiB/4096rows. Geometry/range,
alias and ordinal-overflow errors touch no buffers or result fields. Record
errors may leave provisional output, which the adapter must never return as a
successful block. Caller-owned accessible/live buffers remain required.

The Python streaming adapter retains source blocks without per-row slicing,
accumulates bounded output and forces both generators to complete EOF/hash
verification. It validates progress/deadlines before trusting native counts.
An explicit sealed SHA-bound image and all sizeof/field offsets are checked
against ctypes; no platform layout is invented, image searched or fallback
attempted. Long UTF8 prefixes may reduce output rows below4096 to preserve the
4MiB bound; only chunking changes, never concatenated canonical bytes. The old
Python implementation and its chunk behavior remain unchanged as the oracle.

## Explicit software integration

Profile4 adds the joined image/source/profile bindings over the unchanged v3
primary wire envelope. It deliberately keeps v3 magic/schema because primary
serialization/decoding is unchanged; full profile equality rejects substituting
v3/v4 or another join implementation. No historical codec/default is changed.

Only the explicitly selected v4 Codec dispatches native/reference recipe reads
to the new joiner. Primary decodes remain D407's two distinct native inverses.
`python-reference` uses the original complete Python decode and join path for
qualification, with no fallback. Old-profile recipes keep their old Python
joiner and reconstruction-profile identity. All scope, ownership, dependency,
quota, fsync, double precommit reconstruction, complete hash, failed-intent and
no-release/no-execution requirements remain. The two native paths share the new
joiner, as earlier paths shared the Python joiner; qualify it against the full
independent Python output and original hashes, without claiming independent
join algorithms or reassessing scientific validity.

## Verification and stand timing plan

Require native normal/ASan/UBSan goldens,8192-row backpressure/FULL cases,
maximal prefixes, geometry/alias/overflow rejection and guard preservation.
Python tests reuse the original rejection/golden cases and compare mixed FULL,
repeating indices, arbitrary chunk boundaries, long UTF8 prefixes, EOF completion,
progress tampering and sealed-image failures. Reuse custody/fault cases and add
all-three-backend joined readbacks, bound profile refusal and joiner/oracle
failure propagation. Run all Stage18 suites, static/format/protocol checks
before freezing the exact stand source/images. No new concurrency/worker code
requires TSan or measured-loop code-generation reruns.

Use the same complete retained capture0 as D407 in a new private software store:
four original primary archives and two original joined identities. Verify every
source byte/hash/epoch, publish four v4-profile archives after both primary
inverses, publish two joined recipes after both native reconstructions, perform
one additional complete original-Python decode/join check of each joined stream,
close/reopen and check both joined identities with both native backends.
Retain all artifacts and failed evidence on the stand; return only code/reports/
manifests. No new measurements, source generation, namespace, hardware change,
historical migration, deletion, release or joined-payload file.

Predeclared estimate3–6minutes including full Python-oracle qualification;
720s wall cap,600/660 CPU seconds,1GiB and process-only requested/verified CPU2.
Quota4GiB, free reserve16GiB, object limit2GiB,256 entries on the existing
filesystem. Research services must be inactive. Failure/cap stops incomplete
without retry. Time stages/active generator reads as D407, separating extra
Python qualification and nested work; comparisons are separate invocations,
not controlled performance claims, production ETAs or future upper bounds.

After success, a fresh process may replay all six references and reconstruct
the smallest complete joined recipe with all three backends, verifying scope/
charge/original bytes. Estimate30–90s;180s cap,150/160 CPU seconds,1GiB, ownCPU2;
no data writes. This is one fresh complete recipe, not a power-loss/full-matrix
or whole-family admission test.

[Evidence and remaining gates](../evidence/stage18/JOIN-D408-20261130-01/REPORT.md).
Prospective native/source/memory/global limits, controls/dependence analysis,
access/trust, custody, complete budget/readiness and separate execution authority
remain required; a faster retained-data proof activates no research run.
