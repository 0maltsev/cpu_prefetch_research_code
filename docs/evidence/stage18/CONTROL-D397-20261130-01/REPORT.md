# D397 retained-control and parser-resource bounds

**PASSED in 38.070 seconds on the stand.** Eighteen retained controls, one
largest canonical control per matched context, reconstruct all original
physical/canonical hashes with unchanged source epochs. The study checks972
residency snapshots and1,033,943,072 canonical bytes. No new measurement,
qualification, source modification or raw-payload transfer occurs.

The [full study](stand-study.json), [summary](summary.json),
[selection](source-selection.json), [source bindings](source-bindings.json),
[bounded body](probe-body.py), [hash-bound launcher](probe-launcher.py) and
[progress](stand-progress.log) retain the evidence. Selection is deterministic
by largest canonical size, breaking ties by archive name; it is a control-size
engineering sample, not scientific outcome selection. Every source is bound to
D386's family/plan/publication/validation graph and D394's archive census.
The [local reproducer](verify_study.py) checks those bindings, repeats the
selection and exact arithmetic, and verifies the final idle stand snapshot.

## Actual retained layout

The nine-region, two-phase control representation contains BEFORE/DURING/AFTER
address and node-status arrays. All BEFORE/AFTER pages and both phases'
declared DURING subsets match their old region addresses/nodes; every address
is checked. Historical requested page size4096 agrees with each retained native
page-size observation. The current OS independently reports4096. These old
addresses/NUMA statuses are historical observations, not live mapping checks.

Page-array JSON accounts for973,316,952 bytes, **94.14%** of the selected
controls;60,626,120 bytes remain outside those arrays. Individual controls
range from29,900,651 to85,886,343 bytes. The calculator's exact arithmetic
address/uniform-status lengths also match ordinary JSON serialization of the
largest array pair in every control. It calculates30,146,560–79,429,632 bytes
of packed-array backing storage per control, including each8192-item block's
slack. This is exact backing-buffer accounting under the existing parser,
not measured whole-parser RSS. The study itself uses ordinary JSON parsing
one control at a time and observes452,501,504 bytes peak RSS.

The calculator provides conservative lower/upper JSON-array bounds and exact
packed backing-buffer allocation for a supplied layout. Nonarray residuals
are observed old sizes, **not future bounds**. No whole-control or whole-capture
memory upper bound is established. The control source's native JSON value tree,
serialization copies, monitor buffers, source generation, archive workspace
and other native mappings still need their own large-layout budgets.

## Conditional compatibility failures

The unchanged legacy reader separately limits canonical control extent and
packed page-array storage to256MiB. Stronger archive compression cannot
change either limit. For the earlier **unselected** D388/D394 duration
projections, applying D326's existing twice-expected raw-capacity rule gives
these lower bounds. All180 settings remain in scope; no durations/counts or
new capacities are selected by this diagnostic.

| Context | Conditional seconds | Raw-only JSON-array floor (MiB) | Raw-only packed floor (MiB) |
| --- | --- | --- | --- |
| FAR BEYOND_LLC L050 |199.623 |376.9 |1507.8 |
| FAR BEYOND_LLC L075 |82.823 |242.7 |970.7 |
| FAR L2 L050 |170.425 |323.2 |1292.6 |
| FAR L2 L075 |32.412 |103.4 |413.5 |
| FAR LLC L075 |132.923 |381.1 |1524.4 |
| NEAR L2 L050 |199.726 |377.1 |1508.5 |
| NEAR LLC L075 |199.760 |565.8 |2263.2 |

Seven contexts provably exceed the packed limit, five also the canonical JSON
limit, before other regions, DURING snapshots and metadata. The maximum
conditional raw buffers alone total151,877,716,920 bytes; this also exceeds
the old S18064GiB native resource cap. These are incompatibilities with the
old profile, not evidence that every alternative Stage18 design is infeasible.
A smaller lower bound in the remaining contexts does not prove they fit.

The proof counts four complete snapshots of each owner mapping (BEFORE/AFTER
in each phase). The two phases' producer and consumer raw arrays coexist
in their respective owner mappings. Their byte extents and actual run-ID wire
widths exactly reproduce the old observed twice-expected capacities. Omitting
all other allocation gives at least16 JSON bytes and64 packed bytes per
raw-mapping page. Exceeding the old limits therefore requires no estimate of
future control compression or allocator overhead. Failed/interrupted evidence
remains retained; this bound describes the complete successful old shape.

## Verification and next work

All seven [Python development-mode cases](python-development-checks.log) and
all seven [registered Stage18 suites](ctest.log) pass. Cases independently
serialize decimal-boundary/random address sequences and signed statuses,
construct snapshot/block allocations and reject invalid/incomplete/overflowing
inputs. [Format/protocol/schema/canonical checks](repository-checks.log) pass.
Only a Python planning calculator and its registration/tests are added; native
images, timed workers, historical validators and scientific profiles are
unchanged. No new native sanitizer claim is made; existing D391/D393 evidence
keeps its original scope. The [engineering decision](../../../decisions/0397-stage18-control-array-resource-bounds.md)
records the bounds and interpretation limits.

The [post-study snapshot](post-study-stand-state.json) shows original operator
and exit services inactive/successful, zero restarts,5,968,930,766,848 bytes
free and260,988,313,600 bytes available memory. The study requested/verified
only its own CPU2 affinity, with180s wall,150/160 CPU seconds and2GiB address
space caps. It wrote no stand data file. Only code and metadata reports are
on this PC; all original and failed data stays on the stand.

Next, qualify a Stage18 control writer/reader/resource profile that preserves
all residency observations and fits the actual prospective layouts. Do not
silently raise Stage17 limits or relax its fixed5s/1s scientific checks. Then
complete the finite horizon/stability/repeated-block covariance design and
measured whole-pilot budget. Stage17 remains complete; Stage18 scientific
collection remains unstarted, with durations, counts, numerical conventions,
empirical/access admission and execution authority still pending.
[Current Stage18 plan](../../../STAGE18_PREPARATION_PLAN.md).

Changed/new document links pass. The [global log](document-check.log) and
[baseline comparison](document-baseline-check.log) retain17 pre-existing link
errors in eight unchanged historical files. [Evidence hashes](evidence-manifest.json)
cover this packet and the new calculator/tests/decision.
