# D461 — Prospective Stage18 operational cap choice (unaccepted proposal)

**PROPOSED. No source, measurement, window or execution authority.**

The fixed16-core source probe and previously retained cold-processing timings
expose a planning gap. Expected source arrivals are9,331,809,606 and expected
capture offered events93,318,096,060. Fixed warmup/measurement/recovery alone
is26.689hours. Linear extrapolations of the already timed
source generation/replay, native raw checks, archive publication/two sweeps and
fixed windows total17.306days, before the explicitly omitted
costs in [the machine worksheet](../evidence/stage18/BUDGET-GAP-D461-20261201-01/planning-point.json).
This is a planning point, not a lower bound, a full campaign ETA or a guarantee.
Actual D402 source counts are not yet generated. The current evidence cannot
admit a complete seven-day campaign.

Choice A proposes one **30-day ceiling**, accepted before any operational window
starts, conditional on a complete measured total estimate and exact resource,
clock, control, custody and restricted-access admission. Retain the same8 blocks,
all180 settings per block,1440 captures, fixed rates, five-second warmup,
prospective measurement horizons, recovery A and all numerical/scientific rules.
Keep the5TB archive quota and all existing workspace/scratch/reserve limits.
Stop on the first failure; never reset/extend an already started window, retry,
redraw, top up, reduce the matrix or reinterpret failed/low-count data.

Choice B keeps the approved seven-day ceiling and requires further processing
optimization before readiness. No cap changes unless the owner explicitly
selects Choice A. Even accepting A selects only an operational ceiling for
implementation/qualification; it does not qualify a30-day estimate or authorize
source generation, empirical qualification, measurement or a window start.
If the later complete programme cannot fit30days, it remains BLOCKED.

Exact [machine proposal](../../config/stage18/proposals/d461-operational-cap-30d-v1.json)
SHA256: `fb2a3ce4d596ecca115c2dbab0fded73ddb6b83bb929917db2aa6205d3e7fa3f`. Existing immutable protocol and acceptedD402/D406/D435/D441/D442
bytes and selectors stay unchanged. Acceptance must be recorded in a versioned
amendment/selector before any affected implementation changes. AGENTS.md says:
“A contradiction or missing scientific decision blocks the affected implementation
and requires a versioned protocol amendment.” This specific cap decision is
requested because changingD402's fixed limit needs that amendment; SSH, coding
and local-commit permissions are already granted.
