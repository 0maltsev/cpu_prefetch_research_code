# D393: Stage18 analysis reuse and resource decision

The existing Stage15 analysis core already implements the registered contrasts,
complete-block max-T and prospective count selection. Two added tests exercise
all **4,860 H1/H2 cell coefficients**, missing/duplicate-cell rejection and
permutation/common-offset invariance. No production analysis engine or empirical
claim was added. All 15 native analysis cases pass normally and under ASan/UBSan. The Stage15 artifact adapter remains synthetic-only.

The fresh [read-only stand snapshot](stand-state.json) confirms inactive,
successful historical services with zero restarts. Stage17 remains scoped
complete. No research run, requalification, source generation, raw transfer,
reanalysis of treatment effects, release or deletion occurred.

## The next scientific inputs are missing

S180 has one capture per setting. Between-temporal-block sample covariance has
zero denominator with one observation; event subdivisions, settings and phases
cannot supply independent temporal replicates. No final repetition count can
be calculated from this pilot alone. A legitimate prospective covariance pilot,
its numerical conventions and budget remain necessary. The 20-block/3,600-run
confirmatory floor is not a selected or sufficient sample size.

A stable measurement horizon, event-block sensitivity, warmup/recovery,
bootstrap configuration, empirical adapter, access/trust integration, final
counts, admitted custody policy and total measured budget remain outstanding.
No historical FULL/low-count evidence is excluded or turned into retry authority.

## Conditional resource worksheet

[Exact source-bound reproducer](verify_constraints.py) and
[machine-readable output](resource-worksheet.json) use the D387/D388 conditional
linear durations, D392's one-capture physical-container ratio, and fresh stand
capacity. All arithmetic uses exact fractions. These are diagnostics, not
selected horizons, verified forecasts or an admission budget.

Observed stand free space is about 5.969 TB. Subtracting illustrative historical
policy reserves of 512 GiB workspace, 256 GiB scratch and 16 GiB failure reserve
leaves **5.127 TB**. These reserves are examples from D233, not a newly approved
Stage18 budget. Historical data is already charged in observed free space.

| Conditional design | Extra pilot blocks, illustrative only | Archive analogy | Warmup + measurement only |
| --- | --- | --- | --- |
| Common 199.7605s measurement window | 0 | 13.286 TB | 204.760h |
| 18 matched-context windows, mean 60.5115s | 0 | 4.251 TB | 65.511h |
| Same context windows | 4 | 5.101 TB | 78.614h |
| Same context windows | 8 | 5.951 TB | 91.716h |
| Same context windows | 12 | 6.801 TB | 104.818h |

Every row includes all 180 settings and an illustrative floor of 20 confirmatory
blocks, plus the named extra pilot blocks. None selects a scientifically adequate
pilot or confirmatory count. More final blocks may be required. The context
values are existing diagnostic projections; all actual durations remain unfrozen.
Times exclude setup, source generation, qualification, drain/recovery, archiving,
validation, analysis and restoration. They are **not total run-time estimates**.

Every storage row assumes unchanged bytes per warmup/measurement second and
applies the D392 single primary-capture ratio (0.440465) to all contexts and all
artifact roles. That extrapolation has not been qualified and can be wrong.
The common-window diagnostic would need a ratio near 0.1700 merely to meet the
illustrative capacity at 20 blocks, before supplemental pilot evidence. The
four-extra-block context example leaves only about26.3GB beyond these illustrative
reserves. Eight extra blocks exceed that capacity. Disk space therefore cannot
justify choosing four pilot blocks; additional data or different compression
may still make the proposed study infeasible.

## Decision prepared without activating it

The original specification10.5 keeps a common horizon. The separate
[D394 proposal](../../../decisions/0394-stage18-context-specific-horizons-proposal.md)
would permit 18 prospectively qualified matched-context horizons while retaining
all180 settings and strict gates. It explicitly changes finite-window estimands:
H2 would compare context regimes that also differ in duration, and cannot be
claimed to isolate placement/working-set/load moderation at a common duration.
H1/H3 use matched windows within contexts. There is no unqualified stationary
population interpretation. This scientific change requires an owner decision.

D394 selects no actual horizon/count, validates no resource forecast and grants
no pilot or confirmatory execution authority. If declined, the common-window
contract stays intact. The selected D388/D389 configuration and every immutable
protocol/pilot record remain unchanged. See the
[engineering decision](../../../decisions/0393-stage18-analysis-reuse-and-resource-audit.md)
and [Stage18 plan](../../../STAGE18_PREPARATION_PLAN.md).

## Verification

- [Normal native suite](analysis-normal.log):15/15 pass,31.081s.
- [ASan/UBSan suite](analysis-asan.log):15/15 pass,264.167s; explicit fail-fast
  options and ptrace-compatible `detect_leaks=0`.
- [Static analysis](static-analysis.log):pass; remaining diagnostics are
  suppressed non-user code and two existing annotations.
- [Registered checks](registered-checks.log):format, imported protocol integrity,
  schema fixtures and canonical JSON checks pass.
- The [initial format-only diagnostics](format-initial.log) are retained;
  formatting was corrected before final build/checks. No production C++ change.
- The exact arithmetic reproducer passes Python development mode and hash-binds
  every input. Original protocol/config/source files remain unchanged.
- Global Markdown checking retains17 pre-existing link errors in eight untouched
  historical files; changed/new documents are checked separately.

No validation data exists for the proposed new campaign. No missing scientific
input was filled with a placeholder or synthetic estimate. These checks grant
no empirical adapter admission, scientific freeze or execution authority.
