# Stage18 eight-block qualification-pilot method acceptance v1

Amendment ID: `AMEND-2.0.0-pre.3-STAGE18-QHCB8-IMPLEMENTATION-v1`.
Base: immutable `protocol/2.0.0-pre.3/` with accepted D388/D389/D394 amendments.
Status: **OWNER-APPROVED FOR IMPLEMENTATION AND SOFTWARE QUALIFICATION ONLY**.

The owner answered **“approve”** after D402 was explicitly identified as the
pending scientific decision. The [owner acceptance record](../evidence/stage18/ENTRY-D406-20261130-01/owner-acceptance.json)
binds that answer to the exact [D402 method](../decisions/0402-stage18-eight-block-pilot-design-proposal.md),
SHA256 `88e151b6069ed509f2daf5338784550497ab68ff3f1948b132f0c09bfa411d59`,
and [numerical contract](../../config/stage18/proposals/d402-qhcb8-v1.json),
SHA256 `bec6abcfe6316aad27297b7c64f669cd79f9d881b03eb87b076e9249333349a6`.
This is a conversation approval, not a signature or independent review.

## Accepted prospective method

Accept the complete bound D402 scientific contract without modifying any
number, diagnostic, family, key, stop rule or interpretation. It specifies:

- Eight complete independent non-confirmatory pilot blocks, all 180 settings
  in each block, at most 1,440 captures; disjoint roles/seeds from confirmation.
- The 18 fixed 5–200 second candidate context windows, balanced whole-plot
  order, 5-second bootstrap warmup and 60-second whole-plot recovery.
- D346 numerical conventions, original primary/secondary effective-count
  gates, declared event-block, split-quantile and order diagnostics, full/LOO
  covariance sensitivity and the 36 fixed pilot-sizing bootstrap keys.
- Separate 7/20/270/540 families, 20,000 bootstrap replicates, original final
  count floors/go-no-go rules and conservative maximum sizing across subsets.
- Strict zero loss for the measurement cohort. Warmup FULL observations remain
  retained and separately reported; they alone do not invalidate post-reset
  measurement. Any warmup correctness, drain, reset or integrity failure stops
  the family. Measurement losses remain failures of the zero-loss gate.
- The original fixed scheduled-arrival latency cohort, including normal drain
  completions; no Q16b completion-window filter is applied to latency data.
- One prospective seven-day pilot operational cap, stop-on-failure rules and
  no automatic retry, extension, top-up, source redraw or matrix reduction.

The full linked method and exact machine contract control all details; this
list is not a substitute contract. The additional practical diagnostics are
not confidence, stationarity, carryover-absence or covariance-accuracy proofs.
Eight blocks are not an adequacy guarantee. Original research margin, fixed
descriptive loads and D394 finite-window interpretation remain unchanged.

## Scope and required later decisions

This amendment permits implementing and software-qualifying the accepted
method. It does **not** authorize empirical/clock/Q15 qualification, scientific
source generation, measurement, an operational-window start/reset, custody
exceptions, working-copy release, deletion or confirmation. It selects no final
qualified horizon, event-block length or confirmatory repetition count.

The [approved method selector](../../config/stage18/approved-method-d402-v1.json)
binds this acceptance to the original contract for implementation. The original
proposal JSON/Markdown and draft amendment remain unchanged, including their
historical proposed-state fields. They grant no authority on their own.
The existing selected-science profile remains byte-for-byte unchanged and is
not activated by this amendment, as required by the reviewed D402 boundary.
Future implementation must use the explicit acceptance/selector bindings rather
than silently treating a historical proposal as a runnable plan.

Independent treatment-blind review/access, empirical/native/source/memory
qualification, new-stage custody and whole-family resource limits, a measured
all-in budget, exact release/readiness admission and separate execution
authority remain mandatory before any launch. D405's measured serial decode/
joined costs are unresolved operational work; a storage analogy is not a time
budget. The seven-day cap is a ceiling, not an ETA or permission to start.

Imported protocol snapshots, Stage17 results and original/failed evidence remain
unchanged. This approval reruns no completed study and consumes no namespace.
