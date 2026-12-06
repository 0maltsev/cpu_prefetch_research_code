# D411: complete prospective source/native declaration

The distinct D402 declaration compiler now represents all **eight blocks and
1440 capture slots**, with explicit candidate seeds/orders and source limits.
**18 targeted tests,25 Stage18 suites, the legacy native-plan preparation test
and eight legacy blueprint tests pass.** A compact synthetic proof reproduces
the complete declaration hash without storing a bulky candidate plan here.
No source bytes, research observations, native session or stand command occur.

## Implemented declaration

The [compiler/verifier](../../../../tools/stage18_pilot_input_v1.py) binds the
accepted D402 selector, method and D389 descriptive rates through the unchanged
D410 approval checker. Caller inputs must explicitly supply eight distinct
candidate block seeds, both90-cell whole-plot orders in every block, and all288
per-block/context/phase origin/count-ceiling records. No seed/order/origin/limit
is silently chosen or broadcast. Candidate permutations are not verified random
draws; seed freshness, role disjointness and campaign selection remain pending.

The compiled declaration preserves the complete factorial matrix and approved
first-state order `H0,H1,H1,H0,H1,H0,H0,H1`. It declares16 whole plots, with60s
recovery before every plot including the first, and2880 distinct warmup/
measurement run IDs with explicit structured identities. Requested hardware
state is separate from null verified state; geometry/layout remain unknown.

It declares48 arenas and48 node-order namespaces, shared across each block's
30 package/hardware/load cases in one placement/working-set context. The288
schedule namespaces each serve exactly ten matched package/hardware cases.
Blocks, purposes and phases have separate candidate domains. The compiler
creates strings and references only: no namespace is reserved or consumed.

Measurement windows come from all18 accepted D402 contexts, common across
matched package/state cases and all eight blocks. Warmup stays5s. Native phase
window declarations retain origin, duration, half-open endpoint and shared
source index. The accepted input artifact is `SCHEDULE-ABS-U64BE-v1`; it must
not be confused with little-endian canonical publication bytes. The fixed
logical picosecond source coordinate maps1ns to1000 source ticks. It establishes
no measured hardware TSC frequency; verified TSC remains null.

Actual source counts/hashes/bindings, producer attempt limits and realized raw
capacities remain null. Finite caller ceilings are engineering bounds, not
Poisson coverage claims or actual counts. No ceiling is sent to the exact-count
allocation helper or relabelled as a collected source. The source-vector
arithmetic explicitly models retained vectors/transient loading and excludes
other mappings, fixed loader state, sealed copies and process overhead. It
qualifies no RSS, whole-memory, storage or operational budget.

The complete fixed warmup/measurement windows and16 recovery periods sum to
**96080 seconds /26h41m20s**, exactly matching the prior D402 worksheet. This is
a lower bound, excluding preparation, drains, transitions, archival, analysis,
restoration and exit. The seven-day cap remains unqualified as an all-in budget.
[Decision and boundaries](../../../decisions/0411-stage18-prospective-source-native-declaration.md).

## Validation and numerical-type repair

The [tests](../../../../tests/test_stage18_pilot_input_v1.py) verify:

- All1440 cells against an independent Cartesian product and canonical ordinal
  formula, all16 plots and fixed recovery/order, all18 windows and exact rates.
- Correct48/48/288 shared identity scopes, ten consumers per schedule and30 per
  shared arena/node context; distinct block seeds and2880 run IDs.
- Explicit per-block limits, normalized source-list order, deterministic output,
  input snapshots and complete canonical replay. Replay proves derived
  consistency, not authenticity or selection of candidate inputs.
- Exact endpoint/overflow handling, native256-byte identity limits, all required
  source coordinates, wrong-state/missing/duplicate cells and seed rejection,
  deadline/approval failure, and retention of all unknown/no-authority fields.
- A generator-failure sentinel proves the compiler never calls physical source
  generation. The existing S180 planner rejects the new declaration as a
  different schema; the completed Stage17 inputs/guards are not relabelled.
- The [strict schema](../../../../config/schemas/stage18-pilot-input-declaration-v1.schema.json)
  validates the complete output and rejects promoted counts, verified hardware/
  layouts, changed windows/recovery, incomplete arrays and authority elevation.
  Factorial completeness still requires semantic replay, not `uniqueItems`.

Read-only review found a boundary bug in the initial implementation: JCS can
render `0.0` as `0`, so validating numeric types only after canonicalization
could accept integral floats. A bounded exact-type prewalk now runs before
both input snapshotting and output verification. It also bounds malformed/
cyclic structures. Regression rejects origin0.0, count ceiling1e16, cell0.0 and
derived execution ordinal0.0. A retained mutation test removes only this guard
and reproduces all the former acceptances, proving the rejection tests exercise
the responsible mechanism. [Independent review](review.log).

[Initial13 cases](python-input.log), [schema-stage16 cases](python-input-schema.log),
[reviewed17 cases](python-input-reviewed.log), [final18 cases](python-input-accepted.log),
[missing-feature proof](missing-feature.log),
[25 Stage18 suites plus legacy native-plan preparation](stage18-and-legacy-regression.log),
[eight legacy blueprint cases](legacy-blueprint.log), and
[format/protocol/schema-fixture/canonical checks](repository-checks.log).
Native code is unchanged; no new sanitizer or codegen result is claimed.

## Reproducibility and next boundary

[Compact proof](declaration-proof.json) and [reproducer](reproduce_declaration.py)
rebuild and semantically/schema-validate the synthetic3,251,592-byte declaration,
including full matrix/pairing and the approved time floor. Only its hash,
cardinalities, sample identities and explicitly synthetic resource model are
stored. Dummy seeds, permutations and tiny ceilings are software fixtures,
not a chosen research campaign or proposed production resource budget.

Stage17's parser still requires its exact old blueprint/180-capture shape and
its source loader still requires5s/1s. D411 is not an executable native input.
The next implementation is a separate Stage18 metadata-to-native layout adapter,
using explicit requested geometry/control/resource declarations and preserving
ceilings-only mode. Actual original source provenance/counts and later readiness
remain separate. Generic `prospective_native_pilot_layout()` is the early cold
layout seam; original sealed-source verification can later use the generic
loader. No source/measurement authority follows from either software seam.

Long-window/global-horizon analysis, covariance/LOO sizing, native writer/control
resources, independent trust/access, global custody, complete budgets and exact
release/readiness/execution authority still need qualification. D402 is already
approved for implementation. Stage17 remains complete and its results stay fixed.

[Source/approval bindings](source-bindings.json), [verification](verification.log),
[evidence hashes](evidence-manifest.json), [global documentation output](document-check.log)
and [unchanged historical-link comparison](document-baseline-check.log).
