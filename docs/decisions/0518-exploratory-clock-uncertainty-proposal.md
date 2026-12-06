# D518 — Proposed exploratory clock uncertainty contract

Status: PROPOSED — owner scientific decision required. No execution authority.

Runtime04 passed source replay, near-clock qualification and far per-core
checks, but its far cross-core intervals were248–347ns wide, with forward
midpoint range52ns. Existing CLOCK-QUAL-LMRV1 requires width<=200ns, interval
containment within[-100,+100]ns and midpoint range<=50ns. The helper stopped
normally and platform restoration passed. These are retained failed results.

D517's two bounded ABBA software diagnostics do not demonstrate a repair:
arrival-first timing produces144–357ns intervals versus214–398ns in its
original controls; one-cache-line slots produce241–376ns versus243–358ns in
arrival-first controls. All observations and both candidates are retained;
neither candidate is promoted to production. Short restored-state probes do
not establish that the original gate is physically impossible. They do show
that the two tested software hypotheses are insufficient grounds for another
campaign described as fixed.

## Choice proposed for the article's exploratory demo

Approve a separate `CLOCK-QUAL-LMRV2-DEMO-ONLY` policy, applied prospectively
and equally to both placements in a future admitted attempt:

| Criterion | Existing strict policy | Proposed demo policy |
| --- | ---: | ---: |
| Nonempty offset interval width, every window | <=200ns | <=500ns |
| Offset interval containment, every window | [-100,+100]ns | [-250,+250]ns |
| Range of window midpoints, every direction | <=50ns | <=100ns |

The proposed values are explicit research choices informed by failed hardware
qualification and diagnostics, not independent validation of the old design,
application latency requirements, or proved hardware bounds. They permit a
coarser time comparison in exchange for preserving the full exploratory matrix.
They are not a software bug fix. Future qualification can still fail them.

Preserve all other rules: accepted MONOTONIC_RAW reader and uncorrected times;
100000 prime reads and10000000 deltas per core; p99.9<=1us and p99.999<=10us;
three100000-exchange windows in each direction spanning at least60s; zero
causal regressions; original clock-read/affinity/integrity and cleanup gates;
near then far then Q15 and exact admission;180 settings/two blocks/360 captures;
5s warmup/1s measurement; original retained sources, seeds and offered rates;
stand-only verified lossless custody;96h cap and original article target;
first-failure stopping without automatic retry, top-up or outcome-driven repeats.

No OS tuning, alternative clock, source redraw, retrospective acceptance,
Stage17 rerun, formal D402/H1/H2/H3 validation or deployment claim is authorized.

## Required implementation and reporting before any launch

Use the separately versioned [proposal amendment](../protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-EXPLORATORY-DEMO-v6-D518-PROPOSAL.md).
Keep the existing policy as the default for every other workflow. Explicitly
bind the new policy and numeric thresholds in future helper requests, schemas,
raw qualification summaries, receipts, protected profiles and analysis metadata.
Compute and retain BOTH strict-policy and demo-policy outcomes from every new
qualification observation; never relabel an old strict FAIL as PASS.

Retain all latency observations and report the measured offset intervals,
midpoint ranges and adopted timing uncertainty alongside exploratory results.
Do not present differences comparable to that uncertainty as established
effects, or imply that passing this policy establishes250ns error throughout
unobserved time. No clock correction is introduced. Article limitations must
disclose the outcome-informed policy change and strict-policy failures.

Approval resolves only this scientific decision. Focused/regression/sanitizer
verification, clean qualified images, an exact new prospective reservation,
complete time/resource admission and a disclosed ETA still precede launch.
The40–60h pipeline planning range is unchanged, with96h the hard ceiling;
preparation time remains unmeasured and no finish time is promised.

If the owner retains the original strict policy, continue diagnosis or change
the physical platform under a separately defined plan. Do not retry unchanged
campaigns until one happens to pass. No fifth attempt has started.
