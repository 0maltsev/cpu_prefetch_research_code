# CPU prefetch study data after deletion of the stand

On 12 December 2026 the owner reported that the bare-metal stand had been deleted. This snapshot preserves research records available locally. Historical custody receipts describe what existed when each run closed. The SHA-256 inventory below covers bytes available for this preservation, including earlier partial captures, the stopped D532 run’s released summaries, and its offline replication package.

## D532 results that can still be checked

- [Per-capture observations](../stage18/D532-RETAINED-20261206-01/article/observations.csv) retain offer, acceptance and FULL counts, the p50, p99 and p99.9 values, the effective-count fraction and the gate outcomes. Of the 360 scheduled capture ordinals, 354 were observed. Ordinal 353 accounts for all 762 FULL returns. Ordinals 354–359 were never collected.
- [Within-block ratios](../stage18/D532-RETAINED-20261206-01/article/within-block-ratios.csv) identify each numerator and baseline by ordinal. Both sides are available for 381 of 396 scheduled pairs. The [published analysis and figure](../stage18/D532-RETAINED-20261206-01/article/RESULTS.md), [clock record](../stage18/D532-RETAINED-20261206-01/article/clock-qualification.json) and [exit receipt](../stage18/D532-RETAINED-20261206-01/article/receipt.json) are preserved.
- The [replication supplement](../../../Audit%20Results/20261206-dissertation-revision/D532-review-supplement.zip) includes the four released data/receipt files, the revised dissertation PDF and sources, plotting and verification programs, the methods proposal and the response to review. After extraction, run `python3 -I verify.py`. The [fresh offline output](d532-offline-verification.txt) reproduces the block medians, 78 reversals among 183 repeat comparisons, and the 40/10/28 magnitude breakdown. The [complete earlier dissertation review](../../../Audit%20Results/20261206-210813/03_Full_Report.md) is available separately.
- The stand reported 354 final archive records before deletion. The Stage 18 policy kept the authoritative raw copy on the stand. No independent D532 producer/consumer event archive was located in the examined local material. Re-estimating per-capture latency percentiles or dependence from individual events therefore requires recovery of another copy. [Custody policy](../../decisions/0441-stage18-d440-custody-acceptance.md) · [Retained-capture report](../stage18/D532-RETAINED-20261206-01/REPORT.md).

## Additional records recovered from this PC

| Source | Preserved material |
|---|---|
| [Stage 17 owner archives](owner/README.md) | Preflight outputs, historical hardware/clock qualifications, release and custody records, and exact source locations. The owner inventory includes 315 distinct files verified against 394 source locations. |
| [Stage 17 build caches](stage17-build/README.md) | Locally cached stand observations, analysis records, failures and progress snapshots. The manifest identifies original paths and archive members. |
| [Stage 18 build caches](stage18-build/README.md) | Stand observations, engineering timings and failure evidence. The inventory distinguishes measured stand evidence from software diagnostics. |
| [Companion research repositories](companion/README.md) | The exact reviewed dissertation, earlier research records and their Git revisions. The revised dissertation is also present in the replication supplement. |

Local access did not extend to 113 root-owned paths in the owner evidence directory. These were 81 directories and 32 manifest files. Their names and the procedure for checking them locally are in the [owner recovery guide](owner/README.md#restricted-evidence-and-owner-recovery). The complete raw archives might be recoverable from a separate disk or provider backup; neither was available for this search.

## Scope and integrity

The starting code revision was `cef33870a711debc9fa5ed465a3d31d21eb18835`. Its four evidence directories contained 8,348 tracked files, including 4,899 in Stage 17 and 3,406 in Stage 18. Those prior evidence paths are included directly in the checksum inventory. See the [stage-by-stage availability guide](COVERAGE.md) for the distinction between original data, summaries, validation records, and historical custody claims.

From the repository root, run `sha256sum --quiet -c docs/evidence/stand-loss-20261212/SHA256SUMS`. The manifest covers prior stage evidence, newly recovered artifacts, both audit directories and this report. Exit status zero means the listed local bytes match. It does not authenticate missing stand bytes. The local search and verifier did not contact the former stand or repeat a measurement.
