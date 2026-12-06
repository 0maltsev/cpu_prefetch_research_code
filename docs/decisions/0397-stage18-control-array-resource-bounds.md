# D397: control-array and packed-reader planning bounds

Status: ACCEPTED ENGINEERING WORK under the owner's Stage18 continuation.
No numerical horizon, scientific tolerance/count, new observation method,
reader-limit increase, production admission or experiment is authorized.

D396 showed control-growth uncertainty can exceed the storage allowance. The
current native representation retains54 residency snapshots: nine regions,
two phases, BEFORE/DURING/AFTER. BEFORE/AFTER each retain every page; DURING
retains the explicitly declared subset. JSON contains both address and node
status arrays. The reader separately caps canonical control extent and packed
page-array allocation at256MiB each. Its packed arrays use8192-item blocks,
8 bytes per item, including final-block slack.

Implement a planning-only calculator. It computes exact JSON lengths for
uniform signed statuses and uint64 arithmetic address sequences without
allocating represented arrays. For explicit nine-region layouts and DURING
counts, bound array JSON using1..20 decimal bytes per integer and compute the
legacy packed-reader allocation exactly, including every block's slack.
These are page-array bounds, not a whole-control or capture-memory bound.
Inputs are caller-declared facts; the tool observes no hardware or memory map.

A second bound uses only the two phases' producer/consumer raw capacities and
wire row widths. Those four disjoint arrays coexist in two owner mappings.
Four complete owner-mapping snapshots are required (BEFORE/AFTER ×two phases).
Ignoring layout objects/alignment/other regions/DURING/brackets, at least
`16*ceil(raw_bytes/page_bytes)` JSON bytes and
`64*ceil(raw_bytes/page_bytes)` packed heap bytes are required. Summing the
separate owner-page ceilings strengthens this lower bound. Exceeding a legacy
limit proves that representation cannot pass it; a smaller lower bound does
not prove that the complete control or parser fits. Nothing clips counts.
The bound applies to the complete successful old representation; interrupted
or failed evidence remains retained without being forced into that shape.

Verify formulas against independent ordinary JSON serialization and explicit
snapshot/block construction. Then inspect one existing authenticated control
per context on the stand with finite CPU/wall/address-space bounds. Verify full
physical/canonical archive hashes, parse/check retained page arrays, and compare
exact array byte accounting and packed allocation against their old layouts.
Return counts/sizes only; no control arrays or raw observations move to the PC.

Any conditional long-window scenario remains a diagnostic. Applying D326's
existing twice-expected engineering ceiling to D388/D394 projections does not
select horizons, pilot counts or a new sample cap. Actual source generation,
layout/OS verification, large-control writer/reader budgets, final numerical
methods and execution require their separate qualified scope. Do not relax
Stage17's fixed-duration validator or change historical data.

Result: all18 retained controls/972 snapshots pass full-source verification
in38.070s. Conditional old-profile lower bounds reject seven contexts at the
packed limit and five at the control extent. All seven development-mode cases
and seven registered Stage18 suites pass. No whole-control/capture upper
budget or production resource profile is established.

[Actual study and source-bound results](../evidence/stage18/CONTROL-D397-20261130-01/REPORT.md).
