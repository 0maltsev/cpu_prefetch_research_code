# D421 — Native phase-publication evidence

The separate Stage18 adapter now derives both raw-phase inputs and checksum
records from the same native publication snapshots, reconciles original bytes
through D420 and checks final native observations against original rows.
**All14 focused cases pass normally and under Python debug allocation; all five
registered regression suites pass.** This establishes recorded publication consistency;
original native custody, publisher qualification and full capture validity remain
separate. No stand command, operational window or research measurement started.

## Implemented boundary

The [before record](before.json) and [expected failing import](before-tests.log)
identify the missing entry at `9ee9856`.
[D421](../../../decisions/0421-stage18-native-phase-publication-evidence.md) records
the engineering contract. The [adapter](../../../../tools/stage18_pilot_publication_v1.py)
requires full D411 replay and the same live original source pair as the D416
population. It snapshots exactly two native phase-publication records, explicit
prospective capacities and D415 capacity policy. It derives D420 observations from
those records and the native lifecycle instead of accepting unrelated caller
observations or detached success reports.

The unchanged generic formal-service binding/current helpers check owner
availability, stopped flags, exact layouts/run IDs, sealed/nonoverflowed snapshots,
row counts, bytes, capacity and append status. The prospective Stage18 artifact
role is distinct; accepting these fields does not implement or qualify a Stage18
native publisher. Native request/retained/accepted/FULL/consumed counts, poll/EMPTY
counts and checksums must match lifecycle and internally checked original bytes.
Q16b's `completion_interval` is rejected even when null; the scheduled-arrival
cohort and accepted normal-drain completions remain intact.

The final producer observation must equal its last original row. A final FULL has
null accepted ordinal/linearization in metadata while binary accepted-only fields
are zero. Accepted ordinal0 remains a real ordinal. A legal zero-attempt warmup
has null current/append and exact zero rows; native empty measurement remains
incompatible. The consumer's terminal EMPTY current has no item observation and
null last append, regardless of earlier accepted rows.

TIGHT_EXACT_COUNTS_V1 derives both raw capacities and producer bound from
max(1, actual original source count). PRESERVE_REQUESTED_BOUNDS keeps the explicit
caller capacities and checks that they cover the producer bound. This receipt
binds those declarations; it does not authenticate their selection or native
layout/resource admission. Requested and verified state remain distinct.

All four primary descriptors and directory identity guards remain live through
last-row reads and final receipt/schema work; both joined candidates are rehashed
and epoch-checked before return. The small
[D420 extension](../../../../tools/stage18_pilot_lifecycle_v1.py) accepts an optional
verified owned primary-root FD, anchoring inner reads to the outer retained root.
Its default behavior and schema, D419 source, S180 and native source bytes remain
unchanged. Failure preserves primaries and partial unpublished candidates. No
publication, deletion, retry, advancement or experiment can be dispatched here.

## Fresh software evidence

- [Expanded suite](expanded-tests.log): **13/13**,110.224s before the additional review regression; includes the200-second
  window, both FULL phases, final FULL, actual empty-warmup/single-accepted sources,
  ordinal0, both capacity policies, wrong root FDs, exact layouts/snapshots/roles,
  missing/incomplete metadata, count/checksum/current corruption, aliases and
  mutation through outer schema validation. [Tests](../../../../tests/test_stage18_pilot_publication_v1.py).
- [Registered normal checks](normal-final.log) and
  [Python debug-allocation checks](python-debug-final.log): exact final results
  and commands are in [verification metadata](verification.json). Normal execution
  passes5/5 in209.81s, including D420/D421, existing formal-service capture,
  S180 controls and S180 complete-capture validation. The14-case debug suite passes
  in145.4s. Debug allocation
  and development mode exercise the Python change; no C++ source or instrumented
  native boundary changed, and no new ASan result is claimed.
- [Repository checks](repository-checks.log) pass formatting, protocol integrity,
  schema/canonical fixtures,54 protocol artifacts,12 authoritative hashes and
  **474 implementation schemas**. The
  [strict output schema](../../../../config/schemas/stage18-pilot-publication-v1.schema.json)
  distinguishes success/failure and embeds prior phase/lifecycle contracts.
  [Schema checks](schema-check.json) validate three successful reports and one
  failure audit and reject all73 authority/phase-order mutants.
- [Independent read-only review](review.json) found one P2 write-safety interaction: an
  empty original consumer from an all-FULL measurement could be overwritten as
  warmup output after inner directory replacement. The [pre-fix case](review-before.log)
  reproduces actual fixture corruption; the [repair case](review-after.log) preserves
  the empty original. Outer preflight now reserves all pinned originals and source
  identities before any inner write. Final review reports no remaining material
  findings. The final14-case suite also retains all-FULL data with proper outputs.
  The initial [nine-case suite](initial-tests.log) passes before expansion; final
  verification does not rely on that smaller baseline.

[Reproduction](reproduce_publication.py) emits three [software reports](publication-proof.json)
using unchanged accepted generation with an explicitly substituted6events/s
SOFTWARE expectation and constructed native observations. The sparse test uses
an explicit0.01events/s SOFTWARE expectation. These are neither approved-rate
research sources nor physical performance measurements. FULL and low/undefined
counts retain their separate FAIL/UNRESOLVED gates; no observations are imputed,
repeated or promoted into qualification. Temporary fixture raw/source/joined bytes
are cleaned; only code, logs and reports persist on this PC.

[76 unique preserved bindings](source-bindings.json) cover accepted science,
Stage17, native publisher/session semantics, original generator, earlier Stage18
analysis, D419, and D420's tests/schema. The deliberate D420 FD extension is
separately identified. [Scoped links](document-scope.json) distinguish new links
from the [global check's](document-check.log)17 pre-existing missing links in eight
unchanged historical files. The [manifest](evidence-manifest.json) binds the packet.
Run `python3 -B docs/evidence/stage18/PUBLICATION-D421-20261130-01/verify_packet.py`
to verify it offline without data generation or stand access.

## Remaining work

Integrate native shared arena/node reconstruction, all54 residency observations,
hardware, private/shared cleanup and recovery/restoration. Original native artifact
custody, full native controls and a Stage18-qualified publisher remain unqualified.
Then complete bounded controller/custody, process memory/storage/analysis/runtime,
restricted access, independent scientific review and release/readiness before
separate execution authority. Stage17 remains complete and is not rerun. The fixed
window/recovery floor remains26h41m20s, not a total ETA; the prospective seven-day
operational cap has not started.
