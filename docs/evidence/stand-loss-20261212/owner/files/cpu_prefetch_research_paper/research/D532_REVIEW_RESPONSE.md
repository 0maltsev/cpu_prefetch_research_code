# Response to the 6 December 2026 review of the D532 dissertation

The reviewed manuscript was the 28-page dissertation with SHA-256 `b560ffd91aa0801c1d8917ecef098597fcbe7979404c18782a56d52cfe76a229`. The revision addresses the report’s two critical findings and its forty noncritical items. This is the authors’ revision record. Prospective methods that still require approval or implementation are identified below.

### Where removal and capacity release differ (ISSUE-0001)

In both queues the consumer can observe the head, pause, and allow the producer to return FULL while the slot or recycler capacity is still unavailable. Sections 4.2, 5 and 6 now distinguish abstract capacity, the observed handoff interval and the recorded event backlog. The diagram identifies the producer timestamp immediately before release publication and the consumer timestamp immediately after successful acquire observation. Neither clock read records the instant the slot or recycler becomes reusable. The pre-existing ring and linked suspension tests reproduce exactly this interleaving. The 18 queue-model tests passed in a fresh local build. A general language-level refinement proof for a future strict FIFO claim is an explicit prerequisite. The observed loss count and accepted-event arrival-to-action time can be interpreted without that proof.

### Which tail defines the one-sided upper bound (ISSUE-0002)

Section 6.8 now derives the simultaneous upper endpoint from the upper quantile of the maximum of the original estimate minus its bootstrap estimate, divided by a fixed positive standard error. The supplement uses eight blocks with one difference −1 and seven zero differences. Under exact resampling, the historical and corrected critical increments are 1/8 and 1/4. The resulting endpoints are 0 and 1/8 across the 54 identical selected-family contrasts. Only the first passes the strict research margin ln(1.05). The example checks the orientation and the direction of the decision. It supplies no finite-sample coverage guarantee. The historical implementation at the pinned revision uses the forward root. A new approved implementation, coverage checks and sealing tests are prerequisites to future confirmation. D532 issued no H3 result. [Versioned proposal](../handoff/PROPOSED-PROSPECTIVE-METHODS-v1.md)

### Changes to the exploratory evidence

The executed-methods section supplies the descriptive rate denominator and three offered rates, the hardware register change and checks, the software hint instruction and its distance on this processor, the run budget and release provenance. The supplement reproduces 381 defined within-block pairs and verifies the 15 missing pairs across the three reported percentiles. Of 183 comparisons with both blocks available, 78 reverse direction. Using unrounded point estimates, 40 move across both reciprocal factor-1.05 boundaries, ten remain inside on both sides and 28 cross only one boundary. The release retains all 354 captures, including the loss-triggering capture and the independent zero-loss latency excursion. All 354 effective counts are below the primary threshold. [Evidence, release identities and offline reproduction](D532_DISSERTATION_EVIDENCE.md)

### Verification boundary

The research setting is one machine with two exploratory temporal blocks and a loss stop. Confirmatory family coverage, a deployment decision and the mechanism of the largest tail excursion remain open. Verifying raw-event ranks and readback histories from first principles would require the original archives. The offline checks operate on the released per-capture fields and records.

## Finding-by-finding changes

The issue identifiers refer to the original review. Section numbers and table labels below refer to the dissertation edition.

| Issue | Revised passage and check |
|---|---|
| 0001 | §§4.1–4.2, 6.2 and 6.9 give the full-queue pause interleaving, both release operations and the interpretation of the timestamps. General refinement is a future gate. |
| 0002 | §6.8 and the methods proposal invert the upper coverage event. The supplement checks the selected-family example and strict margin decision. Production qualification remains pending. |
| 0003 | §§5.3 and 6.7 identify runs as response units and complete temporal blocks as resampling units. Runs within a hardware whole plot share random effects. |
| 0004 | §4.2 permits dequeue invocation before publication and identifies the service intervals that overlap the three recorded elapsed times. |
| 0005 | §5.2 separates the exact timing identity from hypotheses about which hardware mechanisms influence its components. |
| 0006 | §§5.2 and 6.4 require the quarter-cap multiplier to reach two lines and cover both infeasible integer cases. |
| 0007 | §§6.4 and 7.1 give the observed calibration minimum, the three exact nominal rates and the distinct D532 loss-stop rule. |
| 0008 | §§6.7–6.9 and the proposal withhold the affected simultaneous family on an invalid required input or unusable scale; zero-variance and low-load supplemental examples identify the scope. |
| 0009 | §6.7 defines the indicator, covariance denominator, positive-pair stopping rule, undefined cases and separate ten-lag horizon. |
| 0010 | §7.1 reports one and two cache lines in R1 and R2, respectively, and the binding floor in all six placement/residency contexts. |
| 0011 | §§4.2 and 6.6 and Fig. 1 locate each clock read on the correct side of its queue operation. |
| 0012 | §§6.4 and 6.8 and the proposal trace failed training to a sealed terminal disposition and withheld H1/H2 access. |
| 0013 | §6.4 sums frozen offer exposures across blocks for each complete cell. The proposal gives unequal-count and conservative-ceiling examples. |
| 0014 | §7 marks the direction of the latency and ratio measures locally in the two results tables. |
| 0015 | §7.3 gives the 40/10/28 magnitude breakdown and the matched-coverage placement sensitivity. |
| 0016 | §7.1 distinguishes the saved mask, requested hardware change and readback checks, and gives the actual processor-specific ring hint. |
| 0017 | §7.1 distinguishes the planned elapsed-time budget, included activities and working/storage scope from observed measurements. |
| 0018 | §§7–8 and the offline supplement provide the exact figure and paper sources, released tables, SHA-256 identities, source revisions and a runnable verifier. |
| 0019 | §3 and Table 1 identify the BatchQueue and LCRQ topology comparisons and distinguish operation latency from arrival-to-action latency. |
| 0020 | Table 1 identifies Michael–Scott node reuse and specifies the comparison absent from that study. |
| 0021 | §3 and Table 1 compare the Maffione et al. SPSC cache and round-trip study with the open-loop endpoint. |
| 0022 | The rebuilt bibliography identifies B-Queue as volume 41, issue 1. |
| 0023 | The printed title and PDF metadata identify a protocol and exploratory measurements on one Xeon. |
| 0024 | The abstract explicitly includes the stopping capture within the 354 retained captures. |
| 0025 | The abstract specifies the accepted-event timing interval. |
| 0026 | The abstract explains how dependence limits the information available about the tail and why policy selection remains unresolved. |
| 0027 | §§1, 4 and 6 distinguish the historical open margin from the registered factor-1.05 research comparison. |
| 0028 | The introduction places section and results-table references alongside the two contribution statements. |
| 0029 | The six sections with subsections preview their topics in reading order. |
| 0030 | Fig. 1 separates FULL from the accepted path and shows the endpoints and elapsed-time identity. |
| 0031 | §§4–6 distinguish the 18 contexts from the 180 complete treatment cells in the exposure sum. |
| 0032 | §§4–5 distinguish the set of packages from the realized package in a run. |
| 0033 | Table 3 and §5.3 key both whole plots by platform, block and categorical state; the numeric contrast code is separate. |
| 0034 | §§4.1 and 6.6 identify the kth accepted producer row within the run. A rejected offer has no consumer row. |
| 0035 | Eq. 11 uses a common 1 ps reference duration before taking the natural logarithm. |
| 0036 | Captions and headers identify the authors’ treatments, protocol and measured results and distinguish cited queue algorithms. |
| 0037 | Table 3 opens with its caption, column heads and first row on the same page. |
| 0038 | Tables 3–6 have numbered references explaining their respective roles. |
| 0039 | Fig. 2 draws the complete marker for ordinal 353 over the hatched missing suffix. |
| 0040 | Prose paragraphs and captions were reflowed and checked in the rendered dissertation. See the final typesetting check below. |
| 0041 | §6.7 defines the sensitivity lengths as half and twice the reference event-block length. |
| 0042 | The bibliography preserves the capitalization in “Intel Nehalem.” |

## Final typesetting and replication check

The rebuilt dissertation has 31 pages, 13 tables, two figures and 27 bibliography entries. pdfLaTeX, BibTeX and two further pdfLaTeX passes completed with no overfull boxes, undefined citations or unresolved cross-references. The layout check measured 155 prose endpoints in the separately instrumented copy; all met the requested half-line threshold. The extracted text and pagination of the final production PDF matched the visually reviewed copy. The figure highlights the loss at ordinal 353 and hatches the six subsequent missing rows.

Independent checks of the review response identified further corrections to the linked-node initialization memory order, the distinction between the fixed-rate and stop decisions, the scope of family failure, and the sealing order. Those corrections are incorporated in the dissertation and proposed amendment. A clean extraction of the supplement permits an offline check of the D532 aggregates and the proposed signed-root example. The historical protocol rebuild matched its baseline page text and all 27 rendered pages.

Using the recorded TeX Live 2026 toolchain and fixed build date, a clean rebuild from the extracted supplement reproduced the published PDF byte for byte. Its SHA-256 is `0b7007e847169f767081a1b80c769348e69cbdd25bad0bbdd79309df2ffb774c`.
