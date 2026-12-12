# Dissertation review · summary and critical findings

**Partial audit · 6 December 2026.** The 28-page dissertation provides credible descriptive evidence that loss and accepted-event tail latency can occur in different captures. Tables 11 and 12 reproduce from the released observations. All 354 retained captures miss the primary effective-count threshold. All 762 FULL returns occurred in the stopping capture. The six remaining scheduled rows are marked as uncollected. The immediate revisions concern what the queue timestamps mean, the future selection procedure, and which hardware and load settings actually produced the numbers.

The eight reviews cover the submitted PDF (SHA-256 begins `b560ffd91aa0`), its TeX sources, the public literature and available implementation records. Stand-only event streams were outside the review: the audit reproduced summaries from released per-run measurements. Detailed source verification was also limited for two citation occurrences about Augur’s complete evaluation. No venue or anonymized submission package was designated. [Review method](https://github.com/iamalexkorotin/ToughAIPaperReviewer/tree/04adaedb1e4279763af529e9054e1eceb86c35c0).

**Revision order.** First reconcile the FIFO specification with the two code paths and correct the prospective H3 bound. Then add one executed-methods table giving the reference load (1,670,571 events/s), the hardware register settings, the software hint and distances, the effective-count estimator, and the release identifiers. Those revisions can use the existing records. Treat the 78 direction reversals among 183 comparisons as descriptive evidence of variation across the two observed blocks.


| Domain | Open or unverified | New in revision | Closed | Verified fixes |
|---|---:|---:|---:|---:|
| Theory | 6 | — | 0 | 0 |
| Algorithms | 5 | — | 0 | 0 |
| Practice | 2 | — | 0 | 0 |
| Reproducibility | 5 | — | 0 | 0 |
| Literature | 4 | — | 0 | 0 |
| Narrative | 8 | — | 0 | 0 |
| Notation | 6 | — | 0 | 0 |
| Editorial | 6 | — | 0 | 0 |
| **Total** | 42 | — | 0 | 0 |

Initial audit. Revision and verified-fix counts have no historical baseline. The first column includes 0 unverified questions.

## Tough Reviewer

1. **What instant frees capacity?** A consumer can observe the head and pause while the producer still receives FULL. The manuscript calls the observation a removal from a strict bounded FIFO. The phase tests allow the interval that contradicts that interpretation (ISSUE-0001).
2. **Would H3 certify the right policy?** The prospective upper confidence limit adds a quantile from the opposite bootstrap tail. An asymmetric eight-block example changes the upper increment from 1/8 to 1/4. The distinction matters for a future noninferiority decision. None of the D532 descriptive numbers used this interval (ISSUE-0002).
3. **Which experiment produced the tables?** A reader following the historical calibration would use a confidence bound in place of the observed minimum used to set D532 loads. The paper also leaves the actual hardware change and ring hint mapping to the companion repository. A single executed-methods table can resolve these ambiguities.
4. **How much evidence is there for a treatment effect?** The two-block comparison is informative about observed variability. The opposite directions in 78 of 183 matched comparisons include both small and large changes. Share the magnitude distribution and effective-count estimator before proposing a mechanism or a deployment choice.


**Critical findings:** ISSUE-0001, ISSUE-0002. Details for each card are in the named domain appendix of 03_Full_Report.md.

### ISSUE-0001 · Critical · A successful acquire cannot always linearize removal under the stated FULL semantics

**Theory** · pp. 8, 13–14, 22, Bounded FIFO removal and FULL refinement (§§4.2, 6.2, 6.9) / lines 22–40

The stated removal point and strict bounded-FIFO FULL semantics cannot both hold in every allowed interleaving. **Evidence.** Fill C slots, let the consumer observe the head and pause before capacity release, then invoke a producer. Its FULL occurs entirely after the claimed removal. Abstract occupancy would then be C−1. The source tests explicitly expect FULL in this interval for both packages.

The central queue correctness contract and interpretation of the removal timestamp need a consistent refinement. The count of observed FULL returns and the total f−a duration still have operational meanings.

**Revision.** Name d the successful observation boundary. Give a capacity-consistent dequeue linearization proof (e.g. analyze clearing/return publication) or explicitly define a different abstract try-FIFO with temporary reservations and its FULL rule.

**Closure.** The same revised sequential specification validates the full-queue pause interleaving for both packages and explains what residence and occupancy measure.

Details in 03_Full_Report.md, Theory appendix, TH-F-0001.

### ISSUE-0002 · Critical · The H3 upper-limit root uses the opposite bootstrap tail

**Theory** · pp. 22, H3 one-sided upper limits (§6.8) / lines 258

The centered one-sided statistic in §6.8 does not invert the event for a simultaneous upper confidence bound unless an additional distributional argument is supplied. **Evidence.** D≤Dhat+c s requires max(D−Dhat)/s≤c; the printed root uses max(D*−Dhat)/s. With eight validation blocks and paired log differences (−1,0,…,0), exact empirical resampling gives unscaled 95% critical increments 1/8 versus 1/4. Replicating the contrast across the selected family preserves the discrepancy.

The signed choice changes an upper endpoint used for prospective noninferiority. A symmetric large-sample limit can justify first-order agreement but supplies no finite-sample sign identity. D532 issued no H3 recommendation.

**Revision.** Calibrate max(Dhat−D*)/s for centered-error upper-limit inversion, or specify and justify the intended simultaneous percentile construction and regime. Update the versioned analysis before validation.

**Closure.** A skewed-block regression distinguishes the orientations, coverage assumptions are stated, and the published formula, code and gate agree for the selected 54.

Details in 03_Full_Report.md, Theory appendix, TH-F-0002.

