# Prefetching and inter-core queue latency on CPU-PREFETCH-V5

## Exploratory results for the first article

Across the tested settings, the median run-level p99.9 latency was **10.02 µs in the first block and 9.86 µs in the observed part of the second**. Individual runs varied substantially. At the same far-placement, LLC-resident ring setting (R1, H1, load 0.50), p99.9 was **12.14 µs** in block 1 and **2,746.26 µs** in block 2. Both runs accepted every offer. The experiment therefore observed a large tail excursion even in the absence of queue-full returns. Its cause is unresolved. [Run-level observations, ordinals 11 and 314](observations.csv)

The demo crossed five queue/software packages with two hardware-prefetch states, two placements, three working-set classes and three offered-load levels. Each scheduled capture had a five-second warmup and a one-second measurement. Latency runs from the scheduled arrival to the consumer's completed action for accepted events, including actions completed during normal drain. Each percentile is an inverse empirical-CDF order statistic for one capture. All 180 settings appear in the first temporal block. The second stopped at its 174th capture, leaving 174 settings observed twice and six observed once. [Exploratory design](../../../../protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-EXPLORATORY-DEMO-v1.md) · [D532 study scope](../../../../protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-EXPLORATORY-DEMO-v8-D532.md)

| Temporal block | Captures observed / planned | Median run p50 (µs) | Median run p99 (µs) | Median run p99.9 (µs) | Run p99.9 range (µs) |
|---|---:|---:|---:|---:|---:|
| 1 | 180 / 180 | 0.607 | 1.877 | 10.02 | 4.86–28.16 |
| 2 | 174 / 180 | 0.607 | 2.044 | 9.86 | 4.16–2,746.26 |

Each observed capture has equal weight in its block summary, including the loss-bearing capture. The block medians summarize different sets of settings because collection stopped early. The figure shows all individual observations in execution order and marks the uncollected suffix. [Figure 1. Latency by capture (PDF)](latency-by-capture.pdf)

### Paired prefetch comparisons

A ratio below one means the numerator had lower observed p99.9 latency. Hardware comparisons pair the changed documented hardware state (H1) with the default state (H0) for the same package. Software comparisons pair the one-line ring hint (R1), latency-matched ring hint (R2), or one-hop linked hint (L1) with hints off in the same queue family and hardware state. Every pair shares its temporal block, placement, working-set class and load. The first two numeric columns give the median of the available run-level ratios with the number of contributing pairs in parentheses. The last two columns compare directions only where both blocks contain the same comparison. [Exact ratios and source ordinals](within-block-ratios.csv)

| p99.9 comparison | Block 1 ratio (pairs) | Block 2 ratio (pairs) | Matched across blocks | Direction reversed |
|---|---:|---:|---:|---:|
| Hardware H1 / H0 | 0.988 (90) | 0.976 (84) | 84 | 31 |
| Ring R1 / R0 | 0.978 (36) | 0.995 (32) | 32 | 18 |
| Ring R2 / R0 | 1.005 (36) | 1.014 (33) | 33 | 13 |
| Linked L1 / L0 | 1.019 (36) | 1.017 (34) | 34 | 16 |

All eight block medians lie between 0.976 and 1.019 after rounding. At individual settings the direction reversed in **78 of 183** comparisons available in both blocks. Several comparisons share a baseline or treatment capture, so this count describes the table and carries no independent-trial interpretation. The six uncollected captures leave 15 of the 396 planned within-block ratios undefined. Comparisons involving the loss-bearing run retain its observed accepted-event percentile and its loss flag.

### Loss, tail precision and clock qualification

Of 295,299,109 offers in the measurement windows, 295,298,347 were accepted. All 762 FULL returns occurred in ordinal 353 (block 2, H1, R1, far placement, L2-resident, load 0.50), or **0.0912% of that run's 835,799 offers**. Its accepted-event p99.9 was **17.30 µs**. The first observed measurement loss triggered the registered stop. The missing six captures all belong to H1 in block 2, so the second block has asymmetric hardware coverage. [Loss and coverage](../REPORT.md) · [Final custody and exit receipt](receipt.json)

All 354 primary effective-count estimates were defined and below the 200,000 threshold. The one-second windows therefore support descriptive tail observations only. Earlier clock qualification failures informed the exploratory clock limits used in this demo. All per-core checks passed the original strict limits. The near pair passed the strict cross-core policy (observed interval widths 136–143 ns). The far pair passed the demo policy with widths of 252–380 ns, exceeding the original 200 ns ceiling. The analysis applied no clock correction, and these qualification windows provide no continuous bound on latency error. The data support neither a confirmatory treatment effect nor a prefetch-policy selection. [Recorded clock measurements and both policies](clock-qualification.json)
