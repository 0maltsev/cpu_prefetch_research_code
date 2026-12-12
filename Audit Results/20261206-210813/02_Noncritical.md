# Dissertation review · noncritical findings

**Partial audit.** 40 noncritical revision items for the D532 dissertation (6 December 2026). Each card identifies the affected passage and its proposed revision. Detailed checks and closure criteria appear in 03_Full_Report.md.

### ISSUE-0003 · Noncritical · Runs in the same whole plot are not marginally independent

**Theory** · pp. 12, 19–20, Replication and block covariance (Eq. 18; §6.7) / lines 96–104

Under Eq. 18 even with independent random effects, Var(v)+Var(g) enters the covariance between two runs in the same block and hardware plot.

**Revision.** Call the run the response unit, hardware state a whole-plot treatment, and temporal block the resampling unit; state the between-block independence or exchangeability condition.

Details and closure criterion in 03_Full_Report.md, Theory appendix, TH-F-0003.

### ISSUE-0004 · Noncritical · Dequeue service may begin before publication

**Theory** · pp. 8, Timestamp partition and overlapping diagnostics (Eqs. 4–8) / lines 24–40

Take v=2,p=3,d=4,r=5,f=6. Invocation-to-response overlaps publication. This schedule respects all causal operation boundaries.

**Revision.** State that dequeue service can overlap admission or straddle residence and delivery; only action is confined to delivery.

Details and closure criterion in 03_Full_Report.md, Theory appendix, TH-F-0004.

### ISSUE-0005 · Noncritical · The mechanism function has already been determined by the elapsed-time identity

**Theory** · pp. 11, Mechanism map (Eqs. 15–16) / lines 31–45

On feasible data Eq. 8 fixes G(x,y,z,Z;…) = x+y+z. Different counter values at fixed elapsed components cannot change that value.

**Revision.** Retain Eq. 8 and use a qualitative map from mechanism markers to the three subintervals, or write a properly conditioned component model.

Details and closure criterion in 03_Full_Report.md, Theory appendix, TH-F-0005.

### ISSUE-0006 · Noncritical · The quarter-cap rule also permits a zero R2 distance

**Theory** · pp. 11, 15, Lookahead calibration and cap (Eqs. 17, 19; Table 7) / lines 75–100

For d₁=8 and C=16 the floor multiplier is zero; d₂=0 regardless of calibration. At C=32 it is one, and C≥64 is needed to admit two lines.

**Revision.** Require floor(C/(4d₁))≥2, equivalently C≥8d₁, as a precondition for a feasible R2 cell.

Details and closure criterion in 03_Full_Report.md, Theory appendix, TH-F-0006.

### ISSUE-0007 · Noncritical · Identify the calibration that supplied the three executed loads

**Reproducibility** · pp. 16, 24, §§6.4 and 7.1 / pp. 16, 24, Service reference and nominal loads (§§6.4, 7.1)

The frozen Q16b output labels the reference DESCRIPTIVE_OBSERVED_MINIMUM, uses two one-second runs per cell, disclaims a tolerance guarantee and gives 1,670,571 events/s. All 72 declared schedule rates agree with its three base rates.

**Revision.** Name the descriptive minimum and its value in §7.1 and point to the D307 freeze.

Details and closure criterion in 03_Full_Report.md, Reproducibility appendix, REP-F-0001.

### ISSUE-0008 · Noncritical · The max-T procedure lacks a disposition for an unusable component

**Algorithms** · PDF and printed page 20 §6.7 and 23 Table 10 / lines 225–235

If a contrast is identical across resampled block vectors, its covariance diagonal is zero and step 4 divides 0 by 0. With a genuine FULL or low-count cell the paper blocks dependent contrasts, yet requires every member in steps 2 and 5. Dropping a member and recalculating the critical value changes the specified family. If using a numerical out-of-regime component only for calibration is intended, that rule is unstated.

**Revision.** Predeclare the whole-family stop or a justified simultaneous rule for unavailable/zero-scale components. Report their statuses explicitly.

Details and closure criterion in 03_Full_Report.md, Algorithms appendix, ALG-F-0006.

### ISSUE-0009 · Noncritical · Identify the executed effective-count estimator

**Reproducibility** · pp. 21, 26, §§6.7 and 8 / pp. 18, 20–21, 26, Effective tail count, ties and threshold (§§6.6–6.7, 8)

The numerical kernel uses the binary strict exceedance of the run p99.9, fixed-N lag covariances, positive adjacent pairs starting at lags 0 and 1, and an observed nonpositive pair to stop. It clips positive autocorrelation time below one to one and emits explicit undefined states.

**Revision.** Add the executed estimator ID and a precise reference for ties, lag normalization, truncation, clamping and undefined outcomes alongside the gate.

Details and closure criterion in 03_Full_Report.md, Reproducibility appendix, REP-F-0003.

### ISSUE-0010 · Noncritical · The measured R2 treatment omits the binding two-line floor

**Algorithms** · PDF and printed page 15 §6.4 and 25 Table 12 / lines 45–48

config/stage17/d310-s180-blueprint-v1.json, captures[].distance, gives raw_slots 1 or 2, raw_lines 1, d1_slots 8 and d2_cache_lines 2 for all six placement/class contexts. tools/stage18_demo_operator_v1.py:388–411 binds those distances by context; src/runner/stage18_pilot_layout.cpp:479–483 assigns R1=1 line and R2=context distance.

**Revision.** Give the realized R1/R2 distances and identify the binding floor in §7 or the table caption.

Details and closure criterion in 03_Full_Report.md, Algorithms appendix, ALG-F-0004.

### ISSUE-0011 · Noncritical · Clock hooks bracket the queue operations used to define residence

**Algorithms** · PDF and printed page 8 §4.2 and 18 §6.6 / lines 26–45

D030 lines 48–52; ring_spsc.hpp:202–207,243–256; linked_spsc.hpp:188–192,220–243; timing/capture.hpp:122,171. A worker pause after the producer clock read and before the release store increases measured residence while the item is still unpublished. The intermediate times still cancel in f−a.

**Revision.** Identify the before-release/after-acquire convention and distinguish exact identities of recorded boundaries from attribution of a subinterval to the queue.

Details and closure criterion in 03_Full_Report.md, Algorithms appendix, ALG-F-0005.

### ISSUE-0012 · Noncritical · The release sequence lacks an explicit terminal path after failed training

**Algorithms** · PDF and printed page 16 §6.4 and 21–22 §6.8 / lines 254–258

If one required medium-load training cell fails the effective-count gate, §6.8 makes H3 unresolved. No normal six-winner record exists to authorize VALIDATION_UNSEALED. H1/H2 release still requires that transition and evaluation. The pre-outcome option to narrow an infeasible H3 does not resolve an observed training failure.

**Revision.** Specify either that training failure blocks all subsequent confirmatory access or a separate, authorized H3-unresolved terminal record with explicit H1/H2 eligibility and leakage controls.

Details and closure criterion in 03_Full_Report.md, Algorithms appendix, ALG-F-0007.

### ISSUE-0013 · Noncritical · The matrix exposure product needs a per-block count convention

**Algorithms** · PDF and printed page 16 §6.4 Eq. 20 / lines 104–109

For a concrete illustration the two observed D532 captures at the ordinal-0 setting, ordinals 0 and 325, have 835380 and 834345 offers. Summing them gives 1669725; doubling the smaller gives 1668690. These illustrate schedule variability, not an application of the historical feasibility gate to D532.

**Revision.** For sealed schedules write E_c=Σ_b N_sched,b,c, or name an explicit conservative upper bound for each planned block and sum it. If integrating over random schedules, state an unconditional exposure model and its assumptions.

Details and closure criterion in 03_Full_Report.md, Algorithms appendix, ALG-F-0008.

### ISSUE-0014 · Noncritical · Add local direction markers to the two results tables

**Practice** · pp. 24–25, Tables 11–12, 07_exploratory_results.tex:19,43

Direct inspection of both rendered pages confirms missing ↓ markers. Section 7.3 explains that a ratio below one favors the numerator. The counts and reversal fractions have no intrinsic optimum.

**Revision.** Use p50 ↓, p99 ↓ and p99.9 ↓ in the median headers. Label both block columns p99.9 ratio ↓ (pairs). Leave range width, counts and reversals unranked.

Details and closure criterion in 03_Full_Report.md, Practice appendix, EXP-F-0001.

### ISSUE-0015 · Noncritical · Show the magnitude behind the direction-reversal count

**Practice** · pp. 1, 25–26, abstract, §7.3 and §8, 07_exploratory_results.tex:53

From the 78 opposite-sign pairs, 40 lie on opposite sides outside [1/1.05,1.05] in both blocks, 10 stay inside in both, and 28 have one inside. These counts use exact p99.9 ratios and the paper’s research margin only as a descriptive scale.

**Revision.** Add the three magnitude counts or an equivalent paired-ratio display near Table 12, labeled descriptive and dependent.

Details and closure criterion in 03_Full_Report.md, Practice appendix, EXP-F-0002.

### ISSUE-0016 · Noncritical · Specify the actual hardware change and ring hint on this processor

**Reproducibility** · pp. 15–16, Table 7 and §6.4; pp. 24–25, §§7.1–7.3

The model-0x3E registry and D386 request select PREFETCHT0 for every hinted role. D310 resolves d1=8 and d2=16 slots in all six contexts. ADR-0172 specifies H1 as saved state OR 0x0f at MSR 0x1A4.

**Revision.** List H0/H1 bit semantics, the T0-only fallback, the two slot distances and the per-placement worker pair in the executed-design description. Link the frozen control and verification records.

Details and closure criterion in 03_Full_Report.md, Reproducibility appendix, REP-F-0002.

### ISSUE-0017 · Noncritical · Report a scoped elapsed-time budget for repeating D532

**Reproducibility** · pp. 16–17, §6.4, Eq. 22; pp. 24–26, §§7–8

The launch estimate budgets 40–60 elapsed hours for the planned 360, covering source generation, verification, qualification, collection, archives and exit. The four-day ceiling is a limit. The 354 observed warmup and measurement pairs sum to 0.590 h.

**Revision.** Report elapsed hours on one stand, distinguish the planned full matrix from the stopped prefix, and enumerate what the estimate includes. Link the timing and storage records.

Details and closure criterion in 03_Full_Report.md, Reproducibility appendix, REP-F-0004.

### ISSUE-0018 · Noncritical · Give readers stable entry points for the paper and execution releases

**Reproducibility** · p. 26, §8, Data availability

The launch package independently identifies operator 953d6eaa, runner a466e07c, worker e203ea50 and clock 5f7b1e85. The audit code checkout is cef33870. Its presence does not identify which revisions produced the observations.

**Revision.** Link a versioned evidence index from the PDF and pin the results checkout, deployment manifest and analysis/plot entry points there. State the access conditions for the stand-resident originals.

Details and closure criterion in 03_Full_Report.md, Reproducibility appendix, REP-F-0005.

### ISSUE-0019 · Noncritical · Two queue studies explicitly varied topology in rows marked otherwise

**Literature** · p. 5, Table 1, Preud’homme [19] and Morrison–Afek [16]

Both rows show a dash for topology. BatchQueue §3/Figs. 6–7 deliberately contrasts two core pairs with and without shared L2. LCRQ Figs. 6–8 contrasts one processor with threads explicitly pinned across four and plots operation-latency CDFs.

**Revision.** Mark topology present for both. List operation-latency CDF for LCRQ and clarify whether Tail means a specified percentile threshold or any upper-tail distribution. Preserve the open-loop distinction.

Details and closure criterion in 03_Full_Report.md, Literature appendix, LIT-F-0001.

### ISSUE-0020 · Noncritical · Michael–Scott explicitly addresses node reuse

**Literature** · p. 5, Table 1, Michael and Scott [14]

The original §2 and Fig. 1 discuss safe reuse of dequeued nodes, implement a nonblocking free list and return the old dummy at D19. The row can be read as excluding reclamation entirely.

**Revision.** Describe free-list reuse under the original assumptions and specify which general reclamation or timing comparison is absent.

Details and closure criterion in 03_Full_Report.md, Literature appendix, LIT-F-0002.

### ISSUE-0021 · Noncritical · A close SPSC latency study is missing from the comparison

**Literature** · pp. 4–6, §§3.1–3.3 and Tables 1–2

Maffione et al. compare Lamport and FastForward families, embedded and indirect payloads and producer/consumer operating regimes. §5.3 measures two-queue ping-pong using inverse transaction rate. It directly addresses SPSC latency and cache effects with single-item exchanges.

**Revision.** Add the operating-regime and endpoint comparison alongside Torquati; retain RCQ as the item-tail comparator.

Details and closure criterion in 03_Full_Report.md, Literature appendix, LIT-F-0003.

### ISSUE-0022 · Noncritical · B-Queue is in issue 1

**Literature** · p. 28, reference [25]; references.bib, wang2013bqueue

Crossref’s Springer deposit and the first author’s publication list both specify volume 41, issue 1. The local first page confirms the title, volume, pages and 2013 issue year. Online-first was in 2012.

**Revision.** Change number to 1 and rebuild the reference.

Details and closure criterion in 03_Full_Report.md, Literature appendix, LIT-F-0004.

### ISSUE-0023 · Noncritical · The title promises factor effects beyond the exploratory result

**Narrative** · file/printed p. 1 / line 30

Section 7.3 reports stratified hardware ratios by placement. Section 4.3 bundles address pattern with queue/recycler costs, and §8 explicitly leaves RQ1 and RQ2 unresolved.

**Revision.** Use “Prefetching and Tail Latency in Two Inter-Core Queue Packages: A Measurement Protocol and Exploratory Results on One Xeon Platform.”

Details and closure criterion in 03_Full_Report.md, Narrative appendix, NAR-F-0001.

### ISSUE-0024 · Noncritical · The abstract leaves the stopping capture’s inclusion ambiguous

**Narrative** · file/printed p. 1 / line 38

Section 7.1 and ordinal 353 establish that the 354th retained capture contained all 762 FULL returns. The six later scheduled captures lack observations.

**Revision.** Use “We retained 354 captures across all 180 settings, including the final capture, whose queue-full returns triggered the stop.”

Details and closure criterion in 03_Full_Report.md, Narrative appendix, NAR-F-0002.

### ISSUE-0025 · Noncritical · The abstract leaves the measured latency endpoints implicit

**Narrative** · file/printed p. 1 / line 38

Section 7.1 includes producer lateness before publication and consumer action after removal. The abstract only identifies the accepted-event population.

**Revision.** Use “For accepted events, we measured time from scheduled arrival to completion of the consumer action. We counted queue-full returns separately.”

Details and closure criterion in 03_Full_Report.md, Narrative appendix, NAR-F-0003.

### ISSUE-0026 · Noncritical · The abstract invokes an effective-count gate without explaining it

**Narrative** · file/printed p. 1 / line 38

Section 6.7 relates the gate to dependence among tail observations and sets its primary threshold at 200,000. Section 8 applies it to every run.

**Revision.** Use “After accounting for dependence among observations, every capture fell below the effective-count threshold of 200,000 for estimating the 99.9th percentile. We therefore report the observed tails descriptively.”

Details and closure criterion in 03_Full_Report.md, Narrative appendix, NAR-F-0004.

### ISSUE-0027 · Noncritical · Historical margin language reads as current protocol status

**Narrative** · file/printed p. 2, 9–11, 21 / line 82

Page 2 reports adoption of ln(1.05) as a research margin, p.9 calls the same value sensitivity-only, Table 3 says “to be frozen,” and §6.8 still makes future sizing contingent on an unresolved margin. The historical qualification is seven pages away at first recurrence.

**Revision.** Add at §4.4: “At the pre.1 handoff the margin remained open. The later specification adopted ln(1.05) as a research margin (Section 1). The rules below describe the historical design.” Mark Table 3 and the §6.8 freeze language as historical.

Details and closure criterion in 03_Full_Report.md, Narrative appendix, NAR-F-0005.

### ISSUE-0028 · Noncritical · Contribution statements lack adjacent destination references

**Narrative** · file/printed p. 2 / line 62

The protocol outputs are in §§4.4, 6.7–6.8. The distinct parts of the empirical account are in §§7.1–7.3 and §8. The RQs themselves are questions.

**Revision.** Add the two contribution sentences and exact parenthetical references in the contribution table below.

Details and closure criterion in 03_Full_Report.md, Narrative appendix, NAR-F-0006.

### ISSUE-0029 · Noncritical · Six sections need opening guides to their subsections

**Narrative** · file/printed p. 2, 4, 6, 10, 13, 24 / line 1

Sections 2, 3, 4, 6 and 7 have no intervening prose. Section 5 has a useful two-sentence opening that omits its notation and model sequence. The independent heading census finds 26 subsections.

**Revision.** Insert a compact topic-and-order guide before each first subsection. Proposed wording for each parent is supplied below.

Details and closure criterion in 03_Full_Report.md, Narrative appendix, NAR-F-0007.

### ISSUE-0030 · Noncritical · The main text lacks a diagram of the measured event path

**Narrative** · file/printed p. 8, 11, 25 / line 24

The only figure is an informative percentile-versus-ordinal plot. The “Mechanism map” in §5.2 is prose and equations. The underlying event-path relations are available in §§2.3 and 4.2.

**Revision.** Place a diagram next to §4.2 showing scheduled arrival, the producer’s one attempt, a FULL branch ending in a count, and an accepted branch through publication, removal and consumer-action completion. Mark the three additive intervals and refer to it in the text.

Details and closure criterion in 03_Full_Report.md, Narrative appendix, NAR-F-0008.

### ISSUE-0031 · Noncritical · Separate an 18-way context from a 180-way cell

**Notation** · file/printed p. 9, §4.4 Eqs. (12)–(14) / lines 70–80

Each of 18 contexts has five package levels and two hardware states. Carrying the earlier domain through Σ_c omits nine of ten exposures per context unless they are explicitly aggregated. The following sentence intends 180 cells.

**Revision.** Define z=(g,h,c) and use Σ_z E_z p_z^U and N_sched,z in this paragraph; reserve c for contexts in H1/H2/H3.

Details and closure criterion in 03_Full_Report.md, Notation appendix, NOT-F-0002.

### ISSUE-0032 · Noncritical · Distinguish the package level from the set of packages

**Notation** · file/printed p. 9, §4.3–4.4 / lines 61,70

Changing a run from R0 to L1 changes the realized g but leaves 𝒢 unchanged. The other arguments include actual intervals and markers, so the equation does not establish that the package alone predicts a latency.

**Revision.** Use g∈𝒢 at this argument and h for the realized hardware state; explicitly scope the remaining arguments to the event’s run.

Details and closure criterion in 03_Full_Report.md, Notation appendix, NOT-F-0003.

### ISSUE-0033 · Noncritical · Give both hardware whole plots their own within-block index

**Notation** · file/printed p. 11, §5.1 Table 3 / lines 26

A complete temporal block contains both H0 and H1. Treating h_b as a function solely of b gives just one whole-plot effect in that block. The stated split-plot design and block resampling identify the intended grouping.

**Revision.** Use the categorical key (m,b,w) with w∈{H0,H1}, state its numeric code h(w)=±1/2, and use that key in Table 3, Y, g and the run error in Eq. (18).

Details and closure criterion in 03_Full_Report.md, Notation appendix, NOT-F-0004.

### ISSUE-0034 · Noncritical · Qualify the producer ordinal after a FULL return

**Notation** · file/printed p. 7, §4.1 accepted sequence / lines 22

For accepted, FULL, accepted, the second consumed event matches the third producer offer, the second member of the filtered accepted subsequence. §4.1 and the remainder of §6.6 expressly deny FULL an accepted ordinal.

**Revision.** Write “Within each run, consumer row k must match the kth accepted producer row.” Retain the source-row ordinals separately.

Details and closure criterion in 03_Full_Report.md, Notation appendix, NOT-F-0005.

### ISSUE-0035 · Noncritical · State the time reference of the logged response

**Notation** · file/printed p. 8, §4.2 Eq. (11) / lines 52–57

An unchanged run expressed first in ps and then in µs has log responses differing by ln(10⁶). The Table 11 display unit and the integer-unit artifact field do not set a common modeling normalization.

**Revision.** Define Y_r=ln(Q̂_0.999,r/t_ref) and declare one common reference duration across runs, or explicitly specify the physical unit before logging.

Details and closure criterion in 03_Full_Report.md, Notation appendix, NOT-F-0006.

### ISSUE-0036 · Noncritical · Identify the study-specific protocol and packages locally

**Notation** · file/printed p. 10–12, Tables 3–4 / lines 10–26,82–97

Table 5 credits Torquati for the source algorithms while presenting the bounded ordered instantiation. Table 7 names the study treatments R1/R2/L1. Table 12 names ratios for those variants, and Fig. 1 displays their aggregate D532 measurements. Local captions/headers do not distinguish authorship with the required label.

**Revision.** Mark the study-specific instance, protocol, contrast set or D532 experiment as “(ours)” in the relevant table headers or rows and figure caption. Keep external source algorithms and generic metrics unmarked.

Details and closure criterion in 03_Full_Report.md, Notation appendix, NOT-F-0007.

### ISSUE-0037 · Noncritical · Keep the Table 3 caption with its column heads

**Editorial** · p. 10, §5.1, bottom, and p. 11, top; sections/05_cost_model.tex:8–13

The page-10 render ends after the caption, while page 11 begins with “Symbol / Definition and unit.” The source places captionof and tabularx sequentially in a breakable center environment.

**Revision.** Place the caption and table together in a table environment or reserve sufficient space before the heading and caption.

Details and closure criterion in 03_Full_Report.md, Editorial appendix, ED-F-0001.

### ISSUE-0038 · Noncritical · Give Tables 3–6 explicit references in the prose

**Editorial** · p. 10–11, §5.1; sections/05_cost_model.tex:10 / p. 12, §5.3; sections/05_cost_model.tex:82

All 34 active ref occurrences and every printed table mention were matched to the 12-table inventory. No running-text occurrence identifies Tables 3, 4, 5 or 6.

**Revision.** Use the four ready-to-insert sentences in the figure and table inventory.

Details and closure criterion in 03_Full_Report.md, Editorial appendix, ED-F-0002.

### ISSUE-0039 · Noncritical · Expose the entire loss marker in Figure 1

**Editorial** · p. 25, Fig. 1, just left of the hatched band at ordinal 353; sections/07_exploratory_results.tex:29–31

The enlarged page crop shows the ring cut vertically at the band boundary. The plotter places the circular marker at 353 and the span starts at 353.5; their printed extents overlap.

**Revision.** Draw the hatched span behind the scatter artists with an explicit lower zorder, or label ordinal 353 directly; keep the six missing ordinals shaded.

Details and closure criterion in 03_Full_Report.md, Editorial appendix, ED-F-0003.

### ISSUE-0040 · Noncritical · Reflow short final lines in the printed paragraphs

**Editorial** · p. 1, single column, line top approximately 368 pt from page top / p. 2, single column, line top approximately 195 pt from page top

The detailed table reports geometric PDF widths with block-specific denominators, including captions and prose list items. Every location has a closing excerpt and a local revision.

**Revision.** Apply local edits from the detailed inventory and remeasure after pagination settles.

Details and closure criterion in 03_Full_Report.md, Editorial appendix, ED-F-0004.

### ISSUE-0041 · Noncritical · State the block-length sensitivity changes as multipliers

**Editorial** · p. 21, §6.7, paragraph immediately before §6.8; sections/06_methodology.tex:235

The first and last sentences about sensitivity in this paragraph supply the intended multiplicative interpretation.

**Revision.** Write “repeat the analysis at half and twice the reference event block length.”

Details and closure criterion in 03_Full_Report.md, Editorial appendix, ED-F-0005.

### ISSUE-0042 · Noncritical · Preserve the capitalization of Intel in reference [15]

**Editorial** · p. 27, reference [15]; references.bib:192

The bibliography source spells “Intel” correctly but protects only Nehalem from the plain style’s title case transformation.

**Revision.** Use “an {Intel} {Nehalem} Multiprocessor System” in the BibTeX title.

Details and closure criterion in 03_Full_Report.md, Editorial appendix, ED-F-0006.

