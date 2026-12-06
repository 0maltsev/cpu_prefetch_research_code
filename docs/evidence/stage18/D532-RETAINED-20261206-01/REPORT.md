# Stage 18 exploratory demo — retained D532 observations

The stand acknowledged 354 of 360 scheduled captures before the registered measurement-loss stop on 6 December 2026. All 180 settings have at least one observation. The [checkpoint inventory](coverage.csv) includes six explicit uncollected rows with empty counts. Only D532 contributes to these totals.

| Temporal block | Scheduled | Retained | Zero-loss captures | Captures with FULL | Uncollected |
|---|---:|---:|---:|---:|---:|
| 1 | 180 | 180 | 180 | 0 | 0 |
| 2 | 180 | 174 | 173 | 1 | 6 |
| Total | 360 | 354 | 353 | 1 | 6 |

Across the one-second measurement windows the checkpoints recorded **295,299,109 offers**, **295,298,347 acceptances** and **762 FULL returns**. Each acknowledged capture matches the frozen run ID, ordinal and declaration digest and reconciles individually. Ordinal 353 accounts for all FULL returns, with 762 of 835,799 offers (0.0912%). The underlying cause of the queue filling remains undetermined. Warmup traffic is excluded.

At 10:45 Moscow 150 of 354 capture-level final archive reports were present. The family custody and operational exit receipts were still pending. This is a timestamped [checkpoint summary](checkpoint-summary.json). The collection status remains STOPPED_MEASUREMENT_FULL.

## Reading the article tables after custody verification

The report exporter checks the original declaration, stopped family terminal and matching external exit receipt before releasing labelled tables. When those checks pass, the local article directory contains the following files.

- `observations.csv` contains one row per planned capture, with measured p50, p99 and p99.9 latency in picoseconds from scheduled arrival to consumer action completion for accepted events. The loss-bearing row retains both its measured latencies and its FULL count. Effective counts are exact fractions where defined. The recorded estimability and effective-count gates accompany each observation.
- `within-block-ratios.csv` uses the observation and baseline ordinal to join both sides to their settings, gates and loss counts. Ratios compare H1/H0 for the same package and R1/R0, R2/R0 or L1/L0 for the same hardware state within a block and context. Each ratio is an exact fraction of the two per-run quantiles. Missing observations or an undefined denominator leave the corresponding ratio blank. Both capture statuses remain visible for every contrast.
- `receipt.json` records the stand observer's final custody and operational exit verification for the retained prefix.

These observations support exploratory descriptions for the first article. The second block ended on observed loss, so its six missing settings must stay visible and its partial coverage limits comparisons between blocks. No observations from an earlier run have been substituted. [Exploratory design](../../../protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-EXPLORATORY-DEMO-v1.md) and [loss-bearing capture](../D532-FULL-20261206-01/REPORT.md).
