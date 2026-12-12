# Editorial audit of the D532 dissertation

**Initial review · English · dissertation draft · no target venue.** Seven confirmed open noncritical findings. No critical disclosure was found in the supplied PDF. Table 3’s caption is separated from its contents, four consecutive tables lack a numbered introduction, and the only loss-bearing capture in Figure 1 has a partially hidden marker. The paper’s 111 internal link actions all resolve. No annotation or visible mark was identified as editorial residue.

**Actual access.** Reviewer 01a24c93-24f9-73b0-995b-95babc011bff opened the authoritative 544,382-byte, 28-page dissertation PDF (SHA-256 `b560ffd91aa0801c1d8917ecef098597fcbe7979404c18782a56d52cfe76a229`), rasterized it, inspected all 28 pages, enlarged the figure, formula pages and borderline line, and read the complete printed text. The 20 size/digest checks in the manifest matched, as did paper HEAD `c355a619f6de587397ac23122a797518862a8a98` and code HEAD `cef33870a711debc9fa5ed465a3d31d21eb18835`. The active source starts with the abstract and inline introduction in dissertation.tex and inputs Sections 02–08, including 07_exploratory_results. The separate historical main.pdf and the unimported 01_introduction and 07_conclusion did not enter the inventory. No manuscript build, experiment, stand access, delegation or input change. The inspection uses the supplied PDF, its active sources, references.bib and the seven pinned article artifacts.

Run `D532-20261206-210813`. Framework read in full: Editorial.md, Common.md, ReportFormat.md and ignore.md; manifest consulted for boundaries and pins. [Pinned framework](https://github.com/iamalexkorotin/ToughAIPaperReviewer/tree/04adaedb1e4279763af529e9054e1eceb86c35c0)

## Finding cards

### ED-F-0001 · Noncritical · Keep the Table 3 caption with its column heads

**Where.** p. 10, §5.1, bottom, and p. 11, top; sections/05_cost_model.tex:8–13

The caption is the last content on page 10. The entire symbol table begins on page 11 without its number or title. The page-10 render ends after the caption, while page 11 begins with “Symbol / Definition and unit.” The source places captionof and tabularx sequentially in a breakable center environment. Readers must turn back a page to identify the table.

**Fix.** Place the caption and table together in a table environment or reserve sufficient space before the heading and caption. **Close when verified.** The rendered table opens on the same page as its number, title and first data row.

**Objects.** ED-OBJ-0010, ED-OBJ-0011, ED-OBJ-0041, ED-OBJ-0060.

### ED-F-0002 · Noncritical · Give Tables 3–6 explicit references in the prose

**Where.** p. 10–11, §5.1; sections/05_cost_model.tex:10

Each table has a caption and label, but none of the four is identified by number in running text. All 34 active ref occurrences and every printed table mention were matched to the 12-table inventory. No running-text occurrence identifies Tables 3, 4, 5 or 6. Readers lack an explicit handoff from the exposition to the notation, model roles, queue contract and placement policy.

**Fix.** Use the four ready-to-insert sentences in the figure and table inventory. **Close when verified.** Find a correct numbered prose callout with a stated purpose for each table in the revised PDF.

**Objects.** ED-OBJ-0041, ED-OBJ-0043, ED-OBJ-0045, ED-OBJ-0046, ED-OBJ-0060, ED-OBJ-0061, ED-OBJ-0062, ED-OBJ-0063.

### ED-F-0003 · Noncritical · Expose the entire loss marker in Figure 1

**Where.** p. 25, Fig. 1, just left of the hatched band at ordinal 353; sections/07_exploratory_results.tex:29–31

The hatching’s opaque background obscures the right side of the outlined point for the only loss-bearing capture. The enlarged page crop shows the ring cut vertically at the band boundary. The plotter places the circular marker at 353 and the span starts at 353.5; their printed extents overlap. The point is still locatable, but its shape differs from the complete outline shown in the legend at the most consequential boundary.

**Fix.** Draw the hatched span behind the scatter artists with an explicit lower zorder, or label ordinal 353 directly; keep the six missing ordinals shaded. **Close when verified.** At print size the entire outline for the accepted-event percentile at 353 is visible against the band and matches its legend.

**Objects.** ED-OBJ-0025, ED-OBJ-0070.

### ED-F-0004 · Noncritical · Reflow short final lines in the printed paragraphs

**Where.** p. 1, single column, line top approximately 368 pt from page top

The listed prose endings occupy less than half of their own available line width. The detailed table reports geometric PDF widths with block-specific denominators, including captions and prose list items. Every location has a closing excerpt and a local revision. This is a noncritical space-use rule of the requested audit framework. It carries no venue penalty in this review.

**Fix.** Apply local edits from the detailed inventory and remeasure after pagination settles. **Close when verified.** Each revised prose final line fills at least half the relevant width, or the paragraph closes on the preceding line; verify in the final PDF.

**Objects.** ED-OBJ-0001, ED-OBJ-0002, ED-OBJ-0003, ED-OBJ-0004, ED-OBJ-0005, ED-OBJ-0006, ED-OBJ-0007, ED-OBJ-0009, ED-OBJ-0010, ED-OBJ-0011, ED-OBJ-0012, ED-OBJ-0014, ED-OBJ-0015, ED-OBJ-0016, ED-OBJ-0017, ED-OBJ-0018, ED-OBJ-0019, ED-OBJ-0020, ED-OBJ-0021, ED-OBJ-0023, ED-OBJ-0024, ED-OBJ-0025, ED-OBJ-0026.

### ED-F-0005 · Noncritical · State the block-length sensitivity changes as multipliers

**Where.** p. 21, §6.7, paragraph immediately before §6.8; sections/06_methodology.tex:235

“By one half and two” can be read as an additive change. The same paragraph earlier specifies half/double block-length checks. The first and last sentences about sensitivity in this paragraph supply the intended multiplicative interpretation. A reader following the final instruction in isolation could implement a different sensitivity check.

**Fix.** Write “repeat the analysis at half and twice the reference event block length.” **Close when verified.** The two sensitivity lengths are unambiguously one-half and twice the reference length.

**Objects.** ED-OBJ-0050.

### ED-F-0006 · Noncritical · Preserve the capitalization of Intel in reference [15]

**Where.** p. 27, reference [15]; references.bib:192

The rendered entry lowercases the manufacturer name. The bibliography source spells “Intel” correctly but protects only Nehalem from the plain style’s title case transformation. This is a local proper-name error in a readable, reachable entry.

**Fix.** Use “an {Intel} {Nehalem} Multiprocessor System” in the BibTeX title. **Close when verified.** Reference [15] in the rebuilt PDF prints “Intel Nehalem.”

**Objects.** ED-OBJ-0027, ED-OBJ-0199.

### ED-F-0007 · Noncritical · Identify the producer row by its accepted ordinal

**Where.** p. 18, §6.6; sections/06_methodology.tex:141

The compressed wording can denote the kth physical row in each stream, although the producer stream also contains full returns. Section 4.1 on pp. 7–8 already gives the intended key as run identity plus accepted ordinal. The shortened statement drops the accepted-row qualifier. The local summary admits a false reading after a full return. The detailed specification elsewhere resolves the ambiguity.

**Fix.** Write “Within each run, consumer observation k must match the producer’s kth accepted event.” **Close when verified.** The revised summary states the accepted subsequence and within-run scope.

**Objects.** ED-OBJ-0049.

## Page-by-page visual inspection

| Object | Page | What the render shows | Prose endings |
| --- | --- | --- | --- |
| ED-OBJ-0001 | 1 | Title and abstract are separated from §1; the inset abstract uses its own width. Author space is blank. The paragraph on prior queues continues on p. 2. | 1 below 50% |
| ED-OBJ-0002 | 2 | RQ labels RQ1–3 align with indented question text; the protocol-version paragraph follows the list. §2 and §2.1 both remain attached to opening prose. | 4 below 50% |
| ED-OBJ-0003 | 3 | Continuation of §2.1 ends with the link to §6.9. §§2.2–2.3 headings and paragraphs have distinct spacing; the bottom sentence continues on p. 4. | 3 below 50% |
| ED-OBJ-0004 | 4 | The timestamp paragraph closes before §3; [24] and the §4 reference are distinguishable. The two related-work subheads introduce separate passages. | 1 below 50% |
| ED-OBJ-0005 | 5 | Table 1 has a narrow caption and seven column heads. Dash and checkmark pairs have separate PF and Top./OL columns; the ten study rows stay in view. | 4 below 50% |
| ED-OBJ-0006 | 6 | Table 2 has its own caption and five rows. Its jump-pointer and linked-data cells wrap within their columns. The transition to §4.1 and the half-open horizon are intact. | 2 below 50% |
| ED-OBJ-0007 | 7 | The three aligned count identities at (1)–(3) retain right-hand numbers and final punctuation; prose continues below and across the page. | 1 below 50% |
| ED-OBJ-0008 | 8 | The paired definitions (4)–(7) share lines without touching. (8)–(11) have distinct numbers, radicals/accents and order-statistic subscripts remain readable in the enlarged render. | no applicable ending below 50% |
| ED-OBJ-0009 | 9 | The contrasts (12)–(14) show subscripted brackets and two distinct software effect lines; the final bound-setting paragraph carries onto p. 10. | 3 below 50% |
| ED-OBJ-0010 | 10 | H1/H2/H3 run-in heads are distinct. At bottom, §5.1 and the Table 3 caption are separated from the table body by the page turn. | 2 below 50% |
| ED-OBJ-0011 | 11 | The page opens with Table 3 column heads and eleven data rows but no caption; (15)–(17) and the §5.3 heading stay associated with their prose. | 1 below 50% |
| ED-OBJ-0012 | 12 | The multi-line model has a single (18) aligned to the final line. Table 4’s interpretation, contrast-ID and status columns remain distinguishable; p. 12 borderline ending enlarged. | 1 below 50% |
| ED-OBJ-0013 | 13 | Table 5’s two queue columns and fixed-property labels fit; Torquati figure numbers appear alongside [24] and refer to that work. The bottom paragraph carries over. | no applicable ending below 50% |
| ED-OBJ-0014 | 14 | Table 6 keeps first-touch responsibility separate from verification and allocation home. The near/far paragraph follows the bottom rule. | 1 below 50% |
| ED-OBJ-0015 | 15 | Three residency bullets precede §6.4. Table 7 separates worker, target and hint form. The nested floor and ceiling signs in (19) and its number are visible. | 4 below 50% |
| ED-OBJ-0016 | 16 | The sum and lower-bound parentheses are intact in (20); the factorial count occupies a separate line (21). The isolated word “total.” ends a paragraph. | 2 below 50% |
| ED-OBJ-0017 | 17 | Time estimate (22) retains its superscripts and right-hand number. The literal arrivals_finished fits the text width; §6.5’s final paragraph continues on p. 18. | 3 below 50% |
| ED-OBJ-0018 | 18 | The cross-page run-control paragraph closes before §6.6. Row names, ≥ signs and 200,000 gate are visible; the body ends above its footer. | 1 below 50% |
| ED-OBJ-0019 | 19 | Table 8 shows all seven contrast IDs. Table 9 starts with caption, headers and two H2 rows before the break. The ratio fractions in (23) are separated from the caption. | 2 below 50% |
| ED-OBJ-0020 | 20 | Table 9 repeats all four column headings. Its remaining 18 rows end before the five bootstrap steps; the square-root expression fits step 3. | 3 below 50% |
| ED-OBJ-0021 | 21 | Training order (24) wraps in two lines under one number; mean (25) shows the divisor and summation limits. Subscripts and text below remain separate. | 2 below 50% |
| ED-OBJ-0022 | 22 | Held-out bound text and run-state identifiers remain on distinct lines. The sentence that begins “Table 10 separates…” continues over the page turn. | no applicable ending below 50% |
| ED-OBJ-0023 | 23 | The ending of the Table 10 callout is above the caption. Five category rows fit with consequences aligned. §6.10 distinguishes planned displays in prose from present figures. | 2 below 50% |
| ED-OBJ-0024 | 24 | §7.1’s loss counts and effective design appear above Table 11. Its two numeric rows and microseconds caption stay together. The §7.3 paragraph continues past the float. | 2 below 50% |
| ED-OBJ-0025 | 25 | Figure 1 shows logarithmic ticks, the vertical block divider and one hatched suffix. The loss ring is partly hidden. Table 12 shows four rows and aligned denominators. | 3 below 50% |
| ED-OBJ-0026 | 26 | The discussion and data-availability paragraph occupy the upper page, [1]–[3] below. Near/far widths and ns units remain readable. | 1 below 50% |
| ED-OBJ-0027 | 27 | References [4]–[16] retain hanging indents and full entry endings. [15] renders the proper name “intel” in lowercase. | bibliographic entries only |
| ED-OBJ-0028 | 28 | References [17]–[26] continue in order; [26] ends with volume, article pages and year above the footer. No detached caption or appendix follows. | bibliographic entries only |

## Measured paragraph endings

One body column spans 468 pt (x = 72–540). The abstract spans about 415 pt, the RQ text about 429 pt, numbered list text about 452 pt, and longtable captions 288 pt. Fill is final-line word-box span divided by that block width. Each entry below is a prose endpoint, including a standalone list introduction. Headings, equations, table cells, and bibliography metadata were excluded. An unfinished sentence above a float or page break was followed to its actual end. The p. 12 line is borderline at 233.86/468 pt (49.97%); the 288-dpi crop confirms the final period ends just inside the midpoint. Percentages describe the original rendering. Proposed edits require a fresh render.

| Page / y from top (pt) | Closing text | Fill | Local edit |
| --- | --- | --- | --- |
| 1 / 368 | measurement windows. | 24.17% | End with “The short windows limit what the observed tails can tell us about policy selection.” |
| 2 / 195 | The confirmatory study asks three questions: | 46.06% | Join the lead-in to the first question or write “The confirmatory protocol separates the three research questions below.” |
| 2 / 249 | working-set residency class? | 31.01% | Condense “at common logical capacity and matched working-set residency class” to “at matched capacity and residency class,” retaining the definition of logical capacity. |
| 2 / 466 | two-block exploratory design. | 30.01% | End with “We observed two exploratory blocks, the second incomplete.” |
| 2 / 613 | try-operation, not guaranteed admission. | 41.68% | Combine the last clauses as “Progress guarantees termination of the attempt, not admission.” |
| 3 / 127 | Section 6.9. | 11.78% | Replace the last clause with “must pass the validation gates in Section 6.9.” |
| 3 / 339 | detail [1]. | 9.58% | Use “NUMA-aware structures likewise depend on placement [1].” |
| 3 / 583 | default. | 7.71% | Use “Readback or an independent behavioral check must distinguish the requested state from the default.” |
| 4 / 545 | schedule of logical arrivals. | 27.30% | Use “It varies thread delay without preserving a pregenerated arrival schedule.” |
| 5 / 113 | randomized latency contrasts. | 30.47% | Use “Randomized latency contrasts support inference, while counters describe mechanisms.” |
| 5 / 244 | precision rather than convention [7]. | 36.94% | Condense the closing clause to “and sizing repetitions for precision [7].” |
| 5 / 312 | imbalanced experiment open. | 29.86% | Define open-loop status once: “We require arrivals independent of completion, including in experiments labelled open.” |
| 5 / 360 | topology/open-loop. | 28.27% | Use “PF lists HW/SW control and Top./OL lists topology/open-loop coverage.” |
| 6 / 342 | changes those conclusions. | 26.80% | Use “Stage B tests whether changing to MPSC changes those conclusions.” |
| 6 / 693 | after deletion. | 14.19% | Use “Report the run and its accepted-event latency, and block every contrast that requires this cell.” |
| 7 / 506 | to irregular pointer dependence. | 32.73% | Use “Without a passing seed, compare only the complete packages.” |
| 9 / 202 | definition, and measurement protocol. | 38.75% | Compress “placement definition, and measurement protocol” to “placement and protocol” if the preceding qualifications remain intact. |
| 9 / 310 | exploratory ablations. | 22.30% | Bring “exploratory” forward before listing ablations. |
| 9 / 628 | in Table 8. | 10.94% | Begin the sentence “Table 8 identifies the queue-by-hardware, hardware-by-software, and ring-level contrasts.” |
| 10 / 210 | treatments. | 11.61% | Use “Rj and L1 means cannot be interpreted as a common-policy comparison.” |
| 10 / 306 | H2-specific max-T family. | 26.18% | Start the sentence “The H2 max-T family uses the H1 rules for support, equivalence, blocking and inconclusive outcomes.” |
| 11 / 606 | gate. | 4.92% | Move “regardless of that gate” before the main clause, then shorten “complete queue and reuse package.” |
| 12 / 669 | no column or cell is silently removed or imputed. | 49.97% | Use “A failure blocks that family; all columns and cells remain visible.” |
| 14 / 339 | policies are Stage C treatments. | 32.54% | Start “Stage C covers alternative ... policies” before the list. |
| 15 / 154 | consumer’s remote LLC is never added to it. | 45.58% | Use “Exclude the consumer’s remote LLC.” |
| 15 / 262 | named cache. | 13.66% | Use “Residency classes establish neither equal byte footprints nor guaranteed cache hits.” |
| 15 / 352 | a separately declared exploratory ablation. | 43.62% | Use “Separate ablations would be needed to isolate either worker.” |
| 15 / 710 | beyond one acquired successor. | 31.65% | Use “Linked lookahead ends at the acquired successor.” |
| 16 / 140 | fix arrival, node, and event orders. | 35.13% | Use “Paired seeds fix all three orders.” |
| 16 / 601 | total. | 5.44% | Move the point about additional H3 blocks into the preceding clause. |
| 17 / 172 | exploratory. | 12.12% | Use “An infeasible H3 is narrowed before data collection or reported as exploratory.” |
| 17 / 290 | boundary. | 10.17% | Use “Repeat hardware verification and readback at each whole plot.” |
| 17 / 669 | hot metadata. | 14.37% | Use “Control fields occupy separate lines from hot queue metadata.” |
| 18 / 515 | output, or file I/O occurs on the hot path. | 43.41% | Use “The hot path excludes percentile calculation, allocation, formatting and file I/O.” |
| 19 / 197 | and 0 its predeclared within-contrast baseline. | 47.13% | Use “Here t is the treatment and 0 its prespecified baseline.” |
| 19 / 288 | working-set, and load cells. | 37.91% | Use “The average spans placement, working set and load.” |
| 20 / 573 | and the split-plot structure. | 29.41% | Move “preserving the split-plot structure” ahead of the list of retained items. |
| 20 / 600 | or contrast is selected within a replicate. | 42.90% | Use “Store the whole refitted vector in each replicate, without cell, coefficient or contrast selection.” |
| 20 / 663 | adjusted interval inside [−δ ∗ , δ ∗ ]. | 34.52% | Use “Equivalence requires the entire adjusted interval to lie within the bounds.” |
| 21 / 493 | imputed and no candidate is removed. | 39.07% | Use “An ineligible required cell leaves H3 unresolved, with every candidate retained and no imputation.” |
| 21 / 628 | validation cannot begin while δ ∗ is unresolved. | 47.41% | Use “Freeze the bound before finalizing either count or starting validation.” |
| 23 / 73 | estimability/regime failures. | 28.59% | Use “Table 10 distinguishes invalid runs from failures of estimability or of the regime gate.” |
| 23 / 429 | limited to those contexts. | 25.93% | Use “Only those six contexts may enter a decision table after all three gates pass.” |
| 24 / 253 | latency. | 7.77% | Use “Queue-full returns count as losses and have no consumer latency.” |
| 24 / 375 | paired comparisons. | 20.24% | Use “The block summaries and paired comparisons include this capture.” |
| 25 / 340 | Hatching marks the six uncollected ordinals. | 45.38% | Use “Hatching identifies ordinals 354–359, the six captures left uncollected.” |
| 25 / 400 | percentile wherever it occurs in a pair. | 39.35% | Use “Each available pair retains the loss-bearing capture’s accepted-event percentile.” |
| 25 / 459 | comparisons observed in both. | 30.94% | Use “The last column counts reversals among pairs observed in both blocks.” |
| 26 / 327 | individual events. | 17.89% | Use “The sampled exchanges give no continuous bound on individual event error.” |

## Language review

| Object | Section | PDF and active source | Local reading |
| --- | --- | --- | --- |
| ED-OBJ-0029 | Abstract | pp. 1, dissertation.tex:38 | The opening contrast distinguishes loss from latency. Stopping-capture inclusion and endpoint definitions are cross-referenced to NAR-F-0002/0003. “Warmup” here and “warm-up” in §2 are recognizable variants. |
| ED-OBJ-0030 | 1 | pp. 1–2, dissertation.tex:41–62 | Verify agent and scope across the prior-work comparison and RQ list. “We report the incomplete second block” identifies the reporting agent; the version paragraph dates the research margin. |
| ED-OBJ-0031 | 2.1 | pp. 2–3, sections/02_background.tex:4–10 | The completed-operation definition and the separate sentence on progress avoid promising successful admission. The description assigns index ownership to producer and consumer. |
| ED-OBJ-0032 | 2.2 | pp. 3, sections/02_background.tex:12–18 | The antecedent of “it” in ring traversal is the stream; the node example distinguishes one hop from multiple dependent loads. Timeliness, coverage and accuracy have parallel definitions. |
| ED-OBJ-0033 | 2.3 | pp. 3–4, sections/02_background.tex:20–24 | The immutable-record discussion names the consumer action before its completion timestamp. The following paragraph explicitly says which intervals would double count time. |
| ED-OBJ-0034 | 3.1 | pp. 4, sections/03_related_work.tex:4–8 | Current work and other authors’ studies are attributed in the third person with numbered citations. “It” following the RCQ description has a single immediately preceding study. |
| ED-OBJ-0035 | 3.2 | pp. 4–5, sections/03_related_work.tex:10–14 | Hardware and software approaches are distinguished before the transition from other studies to this protocol. The Mahling sentence continues across the page without lost words. |
| ED-OBJ-0036 | 3.3 | pp. 5–6, sections/03_related_work.tex:16–end | The text spells out PF and Top./OL before both study tables. The meaning of “open-loop” is expressly qualified and the final paragraph narrows the novelty claim. |
| ED-OBJ-0037 | 4.1 | pp. 6–8, sections/04_problem_formulation.tex:4–22 | The run-order prose distinguishes the recurring record index from the accepted ordinal, and specifies that rejected offers have no accepted ordinal. |
| ED-OBJ-0038 | 4.2 | pp. 8, sections/04_problem_formulation.tex:24–57 | Definitions introduce producer and consumer timestamps in sequence. “Only the three D terms” restricts the additive identity and the prose below (10) handles ties and drain. |
| ED-OBJ-0039 | 4.3 | pp. 9, sections/04_problem_formulation.tex:59–65 | R0/R1/R2 and L0/L1 are expanded together, before the hardware and placement codes. “Its address” in the linked-policy paragraph means the immediate successor. |
| ED-OBJ-0040 | 4.4 | pp. 9–10, sections/04_problem_formulation.tex:67–end | The run-in heads identify H1, H2 and H3; “nine ... per context, or 54 per platform” attaches each count to a level. The historical bound wording is addressed by Narrative. |
| ED-OBJ-0041 | 5.1 | pp. 10–11, sections/05_cost_model.tex:6–29 | The notation table pairs symbols with definitions and units but lacks a prose introduction; Table 3 also turns the page without its caption. |
| ED-OBJ-0042 | 5.2 | pp. 11, sections/05_cost_model.tex:31–52 | “Let ... denote” spans (15) grammatically. The following examples explain why “observable or latent” is a distinction between mechanisms rather than a list of additive delays. |
| ED-OBJ-0043 | 5.3 | pp. 11–13, sections/05_cost_model.tex:54–end | The distinction between an intercept, whole-plot error and run error is locally stated. Table 4’s caption explains its purpose, but running prose never points to it. |
| ED-OBJ-0044 | 6.1 | pp. 13, sections/06_methodology.tex:4–6 | Separate sentences identify Stages A, B and C; the concluding sentence makes clear which extensions the exclusion covers. |
| ED-OBJ-0045 | 6.2 | pp. 13–14, sections/06_methodology.tex:8–34 | The two package columns and following paragraph specify the same immutable record and the worker performing the update. The prose lacks Table 5’s number. |
| ED-OBJ-0046 | 6.3 | pp. 14–15, sections/06_methodology.tex:36–70 | Producer-local and consumer-local qualifiers are attached to their own stores. Near/far paragraphs and the three residency bullets supply distinct definitions. Add the Table 6 callout. |
| ED-OBJ-0047 | 6.4 | pp. 15–17, sections/06_methodology.tex:72–125 | The paragraph introducing Table 7 defines retaining. Later the 3,600–5,400 range is explicitly conditional, and the paragraph ending at “total” refers to the count including H3 blocks. |
| ED-OBJ-0048 | 6.5 | pp. 17–18, sections/06_methodology.tex:127–137 | Warm-up reset and measurement start are sequential, and draining the queue is distinguished from clearing caches. The stop flag is identified by its literal name. |
| ED-OBJ-0049 | 6.6 | pp. 18, sections/06_methodology.tex:139–145 | “Producer and consumer row k” drops the accepted-event qualifier present in §4.1. The next paragraph separately distinguishes logical and physical schemas. |
| ED-OBJ-0050 | 6.7 | pp. 19–21, sections/06_methodology.tex:147–235 | The numbered bootstrap steps use explicit verbs. The final sensitivity instruction has ambiguous change units; the earlier “half/double” supplies the intended replacement. |
| ED-OBJ-0051 | 6.8 | pp. 21–22, sections/06_methodology.tex:237–260 | Selection, freezing, unsealing and reporting have distinct subjects and ordered transitions. “These counts” immediately follows the training and validation count discussion. |
| ED-OBJ-0052 | 6.9 | pp. 22–23, sections/06_methodology.tex:262–287 | The replacement paragraph keeps original and replacement identifiers distinct. Table 10 is introduced by an explicit sentence separating invalidity from regime failure. |
| ED-OBJ-0053 | 6.10 | pp. 23, sections/06_methodology.tex:289–end | “Will contain” describes planned displays. The construct-, external- and conclusion-validity clauses each delimit the claims they qualify. |
| ED-OBJ-0054 | 7.1 | pp. 24, sections/07_exploratory_results.tex:4–7 | Past tense and “including the capture that triggered the stop” clearly state which prefix was retained; “its 835,799 offers” refers to ordinal 353. |
| ED-OBJ-0055 | 7.2 | pp. 24, sections/07_exploratory_results.tex:9–32 | The two ordinals, latency values and units appear together. The explicit Figure 1 reference identifies which two observations have different ordinals. |
| ED-OBJ-0056 | 7.3 | pp. 24–25, sections/07_exploratory_results.tex:34–end | The paragraph defines the ratio numerator and baseline before interpreting values below one. The final paragraph gives pair counts separately by block and placement. |
| ED-OBJ-0057 | 8 | pp. 26, sections/08_discussion_conclusion.tex:1–end | The distinction between empirical-window and continuous clock error is explicit. “Neither role” refers to training and held-out validation in the preceding sentence. Data availability names the records, but supplies no PDF link; REP-F-0005 owns that accessibility issue. |

## Figure and table references

| Object | Number | Caption locator | Running text or proposed insertion | Target and rendering |
| --- | --- | --- | --- | --- |
| ED-OBJ-0058 | table.1 | p. 5, sections/03_related_work.tex:27, tab:rw-queues | §3.3 p. 5, “Tables 1 and 2 compare individual papers.” | Concurrent-queue comparison; both PF and Top./OL are paired fields. |
| ED-OBJ-0059 | table.2 | p. 6, sections/03_related_work.tex:56, tab:rw-prefetch-tail | Same sentence, p. 5. | Prefetch/tail studies. Its caption’s backlink to Table 1 also resolves but is unnecessary to establish the prose callout. |
| ED-OBJ-0060 | table.3 | p. 10, sections/05_cost_model.tex:10, tab:notation | None. At §5.1 add “Table 3 defines the symbols and units used in the model.” | Number and caption p. 10; body p. 11. |
| ED-OBJ-0061 | table.4 | p. 12, sections/05_cost_model.tex:82, tab:model-terms | None. After the model add “Table 4 maps each model term to its contrast and inferential role.” | Terms, corresponding RQ/H, exact contrast identifiers and status appear in distinct columns. |
| ED-OBJ-0062 | table.5 | p. 13, sections/06_methodology.tex:14, tab:queue-objects | None. Begin §6.2 with “Table 5 compares the two queues’ capacity, publication rules and timed operations.” | Bounded ring and linked package appear side by side. |
| ED-OBJ-0063 | table.6 | p. 14, sections/06_methodology.tex:44, tab:numa-policy | None. In §6.3 add “Table 6 identifies which worker first touches each allocation and how placement is verified.” | Structure, data home, first-touch responsibility and verification are the four actual heads. |
| ED-OBJ-0064 | table.7 | p. 15, sections/06_methodology.tex:80, tab:prefetch-sites | §6.4 p. 15, “Table 7 fixes every Stage A hint target.” | The columns distinguish target and hint form for producer and consumer. |
| ED-OBJ-0065 | table.8 | p. 19, sections/06_methodology.tex:164, tab:h1-contrasts | §4.4 pp. 9–10, “contrasts in Table 8”; §6.7 p. 19, “Every row of Tables 8 and 9”. | Seven H1 rows, one heading line; the citations resolve to p. 19. |
| ED-OBJ-0066 | table.9 | p. 19, sections/06_methodology.tex:191, tab:h2-contrasts | §4.4 p. 10, “the twenty two-sided contrasts in Table 9”; §6.7 p. 19. | 20 H2 rows over pp. 19–20 with repeated headings. |
| ED-OBJ-0067 | table.10 | p. 23, sections/06_methodology.tex:274, tab:full-classification | §6.9 pp. 22–23, “Table 10 separates invalidity from observed estimability/regime failures.” | Five rows separate invalidity, observed loss, regime failure and effective-count insufficiency. |
| ED-OBJ-0068 | table.11 | p. 24, sections/07_exploratory_results.tex:15, tab:d532-blocks | §7.2 p. 24, “Table 11 gives equal weight to each observed capture.” | The two block rows print 180/180 and 174/180 and the caption specifies microseconds. |
| ED-OBJ-0069 | table.12 | p. 25, sections/07_exploratory_results.tex:39, tab:d532-ratios | §7.3 p. 24, “Each comparison in Table 12 pairs runs ...”. | Four ratio rows, two block columns and one reversal column on p. 25. |
| ED-OBJ-0070 | figure.1 | p. 25, sections/07_exploratory_results.tex:30, fig:d532-latency | §7.2 p. 24, “Figure 1 locates both in execution order.” | One panel, common log latency axis, three percentile series, dashed block divider, outlined FULL and hatched missing suffix. Right edge of FULL marker obscured. |

Uncited objects are Tables 3, 4, 5 and 6. The references to “Fig. 3” and “Fig. 6” in Table 5 describe figures in Torquati [24], not dissertation figures.

## Equation presentation

| Object | Equation | Location | Rendered and grammatical result |
| --- | --- | --- | --- |
| ED-OBJ-0071 | 1 | p. 7, §4.1, sections/04_problem_formulation.tex:17–21 | Offered equals attempted, comma. |
| ED-OBJ-0072 | 2 | p. 7, §4.1, sections/04_problem_formulation.tex:17–21 | Attempted decomposes into accepted and full, comma. |
| ED-OBJ-0073 | 3 | p. 7, §4.1, sections/04_problem_formulation.tex:17–21 | Accepted includes terminal occupancy; period closes the three-line sentence. |
| ED-OBJ-0074 | 4 | p. 8, §4.2, sections/04_problem_formulation.tex:27–39 | Lateness and lookup share the first aligned row. |
| ED-OBJ-0075 | 5 | p. 8, §4.2, sections/04_problem_formulation.tex:27–39 | Enqueue service and admission share the second row. |
| ED-OBJ-0076 | 6 | p. 8, §4.2, sections/04_problem_formulation.tex:27–39 | Residence and dequeue service share the third row. |
| ED-OBJ-0077 | 7 | p. 8, §4.2, sections/04_problem_formulation.tex:27–39 | Delivery and action share the fourth row. |
| ED-OBJ-0078 | 8 | p. 8, §4.2, sections/04_problem_formulation.tex:27–39 | Starred total equals the three-part sum, with a closing period. |
| ED-OBJ-0079 | 9 | p. 8, §4.2, sections/04_problem_formulation.tex:41–56 | Recorded latency carries obs and error; comma correctly continues into “where”. |
| ED-OBJ-0080 | 10 | p. 8, §4.2, sections/04_problem_formulation.tex:41–56 | Quantile hat, ceiling and order-statistic subscript appear together; the estimator sentence ends here. |
| ED-OBJ-0081 | 11 | p. 8, §4.2, sections/04_problem_formulation.tex:41–56 | Log response and its observed-latency argument close before the secondary response list. |
| ED-OBJ-0082 | 12 | p. 9, §4.4, sections/04_problem_formulation.tex:71–79 | Ring sum and j restriction occupy the first aligned row; comma continues. |
| ED-OBJ-0083 | 13 | p. 9, §4.4, sections/04_problem_formulation.tex:71–79 | Linked sum closes the two-effect definition. |
| ED-OBJ-0084 | 14 | p. 9, §4.4, sections/04_problem_formulation.tex:71–79 | Averaged difference ends with a comma before the definition of the averaging brackets. |
| ED-OBJ-0085 | 15 | p. 11, §5.2, sections/05_cost_model.tex:34–51 | Mechanism set is inside the phrase “Let ... denote”, with no intrusive period. |
| ED-OBJ-0086 | 16 | p. 11, §5.2, sections/05_cost_model.tex:34–51 | Operational relation ends with a period before the new sentence on nonadditivity. |
| ED-OBJ-0087 | 17 | p. 11, §5.2, sections/05_cost_model.tex:34–51 | Feasibility inequality has a comma and continues into “where”. |
| ED-OBJ-0088 | 18 | p. 12, §5.3, sections/05_cost_model.tex:59–77 | Four model lines carry one number and final period; sum limits and the random-effects terms remain visible. |
| ED-OBJ-0089 | 19 | p. 15, §6.4, sections/06_methodology.tex:96–124 | Floor, ceiling and outer min/max are legible, with a closing period. |
| ED-OBJ-0090 | 20 | p. 16, §6.4, sections/06_methodology.tex:96–124 | Union-bound parentheses enclose the sum. The operator max is italic in print (bare max in source); use upright operator typesetting for consistency with (19). See notation handoff. |
| ED-OBJ-0091 | 21 | p. 16, §6.4, sections/06_methodology.tex:96–124 | Five factors lead into the textual unit “cells per complete block and platform.” |
| ED-OBJ-0092 | 22 | p. 17, §6.4, sections/06_methodology.tex:96–124 | Study-component superscripts remain visible and the expression flows into “for each study component”. |
| ED-OBJ-0093 | 23 | p. 19, §6.7, sections/06_methodology.tex:151–155 | Two log fractions separated by a minus; trailing comma connects “computed from run summaries”. |
| ED-OBJ-0094 | 24 | p. 21, §6.8, sections/06_methodology.tex:241–253 | Two ordered-pair rows share one number, with a period at the end of the sequence. |
| ED-OBJ-0095 | 25 | p. 21, §6.8, sections/06_methodology.tex:241–253 | Training mean has a block-set subscript under the sum and closes its introductory sentence. |

The operator font in (20) is a typography observation for Notation. No mathematical invalidity follows from the appearance of the word. The typeface question is reserved for that role to prevent duplicate cards.

## Appendices and technical cross-references

There is no appendix in the submitted PDF, no appendix inclusion in the active source graph, and no separate appendix in the manifest. No appendix requires a navigation path. All 41 active labels are distinct. The 34 internal non-bibliographic callouts below resolve to the expected object type and number. A link from Table 2’s caption is included here without counting it as a running-text reference. Coordinates are measured from the top left.

| Object | Origin | Source target | Destination / reason |
| --- | --- | --- | --- |
| ED-OBJ-0103 | p. 2, dissertation.tex:60, x=115.3 pt, y=345.4 pt | sec:problem | section.4 opens p. 6 at the numbered target; Problem Formulation supplies the specified design/timestamps and address streams. |
| ED-OBJ-0104 | p. 2, dissertation.tex:60, x=168.6 pt, y=345.4 pt | sec:methodology | section.6 opens p. 13 at the numbered target; Experimental Methodology closes the historical design range. |
| ED-OBJ-0105 | p. 2, dissertation.tex:60, x=109.1 pt, y=385.4 pt | sec:d532 | section.7 opens p. 24 at the numbered target; Exploratory measurements on the bare-metal stand. |
| ED-OBJ-0108 | p. 3, sections/02_background.tex:8, x=109.2 pt, y=128.6 pt | sec:correctness | subsection.6.9 opens p. 22 at the numbered target; Correctness and validity gates. |
| ED-OBJ-0120 | p. 4, sections/02_background.tex:24, x=208.3 pt, y=291.2 pt | sec:problem | section.4 opens p. 6 at the numbered target; Problem Formulation supplies the specified design/timestamps and address streams. |
| ED-OBJ-0138 | p. 5, sections/03_related_work.tex:20, x=122.6 pt, y=259.7 pt | tab:rw-queues | table.1 opens p. 5 at the numbered target; Concurrent-queue comparison; both PF and Top. |
| ED-OBJ-0139 | p. 5, sections/03_related_work.tex:20, x=153.2 pt, y=259.7 pt | tab:rw-prefetch-tail | table.2 opens p. 6 at the numbered target; Prefetch/tail studies. |
| ED-OBJ-0150 | p. 6, sections/03_related_work.tex:56, x=443.6 pt, y=72.9 pt | tab:rw-queues | table.1 opens p. 5 at the numbered target; Concurrent-queue comparison; both PF and Top. |
| ED-OBJ-0156 | p. 8, sections/04_problem_formulation.tex:40, x=231.7 pt, y=361.4 pt | eq:latency-identity | equation.8 opens p. 8 at the numbered target; additive identity for the three elapsed intervals. |
| ED-OBJ-0157 | p. 8, sections/04_problem_formulation.tex:40, x=118.9 pt, y=429.1 pt | eq:latency-identity | equation.8 opens p. 8 at the numbered target; additive identity for the three elapsed intervals. |
| ED-OBJ-0158 | p. 8, sections/04_problem_formulation.tex:57, x=234.4 pt, y=683.2 pt | eq:empirical-quantile | equation.10 opens p. 8 at the numbered target; non-interpolated empirical quantile. |
| ED-OBJ-0159 | p. 9, sections/04_problem_formulation.tex:80, x=478.9 pt, y=588.9 pt | eq:sw-effect-modification | equation.14 opens p. 9 at the numbered target; difference of two within-family effects. |
| ED-OBJ-0160 | p. 9, sections/04_problem_formulation.tex:80, x=113.7 pt, y=630.2 pt | tab:h1-contrasts | table.8 opens p. 19 at the numbered target; Seven H1 rows, one heading line; the citations resolve to p. |
| ED-OBJ-0161 | p. 10, sections/04_problem_formulation.tex:85, x=161.5 pt, y=130.4 pt | tab:h1-contrasts | table.8 opens p. 19 at the numbered target; Seven H1 rows, one heading line; the citations resolve to p. |
| ED-OBJ-0162 | p. 10, sections/04_problem_formulation.tex:88, x=99.6 pt, y=254.0 pt | tab:h2-contrasts | table.9 opens p. 19 at the numbered target; 20 H2 rows over pp. |
| ED-OBJ-0163 | p. 10, sections/04_problem_formulation.tex:91, x=485.6 pt, y=377.7 pt | sec:h3-validation | subsection.6.8 opens p. 21 at the numbered target; H3 training, validation and the tie-breaking order. |
| ED-OBJ-0164 | p. 11, sections/05_cost_model.tex:19, x=368.7 pt, y=152.2 pt | eq:measurement | equation.9 opens p. 8 at the numbered target; observed time contains clock error. |
| ED-OBJ-0165 | p. 11, sections/05_cost_model.tex:52, x=356.8 pt, y=526.4 pt | eq:ring-distance | equation.17 opens p. 11 at the numbered target; issue interval and lead-time condition. |
| ED-OBJ-0166 | p. 11, sections/05_cost_model.tex:52, x=109.3 pt, y=594.2 pt | sec:problem | section.4 opens p. 6 at the numbered target; Problem Formulation supplies the specified design/timestamps and address streams. |
| ED-OBJ-0170 | p. 14, sections/06_methodology.tex:32, x=122.4 pt, y=115.1 pt | sec:problem | section.4 opens p. 6 at the numbered target; Problem Formulation supplies the specified design/timestamps and address streams. |
| ED-OBJ-0171 | p. 15, sections/06_methodology.tex:75, x=99.0 pt, y=312.7 pt | tab:prefetch-sites | table.7 opens p. 15 at the numbered target; The columns distinguish target and hint form for producer and consumer. |
| ED-OBJ-0172 | p. 16, sections/06_methodology.tex:109, x=397.3 pt, y=364.8 pt | eq:matrix-zero-loss | equation.20 opens p. 16 at the numbered target; matrix-level bound for no full return. |
| ED-OBJ-0173 | p. 16, sections/06_methodology.tex:114, x=388.5 pt, y=589.5 pt | sec:h3-validation | subsection.6.8 opens p. 21 at the numbered target; H3 training, validation and the tie-breaking order. |
| ED-OBJ-0174 | p. 18, sections/06_methodology.tex:141, x=123.7 pt, y=313.9 pt | sec:problem | section.4 opens p. 6 at the numbered target; Problem Formulation supplies the specified design/timestamps and address streams. |
| ED-OBJ-0175 | p. 19, sections/06_methodology.tex:150, x=508.4 pt, y=95.0 pt | eq:empirical-quantile | equation.10 opens p. 8 at the numbered target; non-interpolated empirical quantile. |
| ED-OBJ-0176 | p. 19, sections/06_methodology.tex:158, x=281.0 pt, y=226.3 pt | sec:hypotheses | subsection.4.4 opens p. 9 at the numbered target; Confirmatory hypotheses and the within-family effects. |
| ED-OBJ-0177 | p. 19, sections/06_methodology.tex:158, x=275.8 pt, y=239.2 pt | tab:h1-contrasts | table.8 opens p. 19 at the numbered target; Seven H1 rows, one heading line; the citations resolve to p. |
| ED-OBJ-0178 | p. 19, sections/06_methodology.tex:158, x=305.9 pt, y=239.2 pt | tab:h2-contrasts | table.9 opens p. 19 at the numbered target; 20 H2 rows over pp. |
| ED-OBJ-0179 | p. 21, sections/06_methodology.tex:235, x=144.8 pt, y=87.3 pt | eq:empirical-quantile | equation.10 opens p. 8 at the numbered target; non-interpolated empirical quantile. |
| ED-OBJ-0180 | p. 21, sections/06_methodology.tex:254, x=265.6 pt, y=437.7 pt | eq:h3-order | equation.24 opens p. 21 at the numbered target; frozen candidate order. |
| ED-OBJ-0181 | p. 22, sections/06_methodology.tex:269, x=366.4 pt, y=711.5 pt | tab:full-classification | table.10 opens p. 23 at the numbered target; Five rows separate invalidity, observed loss, regime failure and effective-count insufficiency. |
| ED-OBJ-0182 | p. 24, sections/07_exploratory_results.tex:11, x=102.1 pt, y=427.0 pt | tab:d532-blocks | table.11 opens p. 24 at the numbered target; The two block rows print 180/180 and 174/180 and the caption specifies microseconds. |
| ED-OBJ-0183 | p. 24, sections/07_exploratory_results.tex:11, x=237.2 pt, y=508.3 pt | fig:d532-latency | figure.1 opens p. 25 at the numbered target; One panel, common log latency axis, three percentile series, dashed block divider, outlined FULL and hatched missing suffix. |
| ED-OBJ-0184 | p. 24, sections/07_exploratory_results.tex:35, x=203.6 pt, y=669.0 pt | tab:d532-ratios | table.12 opens p. 25 at the numbered target; Four ratio rows, two block columns and one reversal column on p. |

## Citation links and bibliography

The 55 active citation groups produce 77 individual internal links. The link text is numeric, each destination bears the matching BibTeX key and opens the page bearing that bibliography number. The page images establish that entries [1]–[26] appear in sequence with their publication details. Bibliography entries use plain-style printed text and have no external URI actions. Publication existence, metadata accuracy beyond local typesetting, and substantive support belong to Literature.

| Object | Origin | Printed labels, named targets and pages |
| --- | --- | --- |
| ED-OBJ-0096 | p. 1, dissertation.tex:44 | [10] li2014tail → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0097 | p. 1, dissertation.tex:46 | [6] giacomoni2008fastforward → p. 27; [24] torquati2010spsc → p. 28; [19] preudhomme2010batchqueue → p. 28; [25] wang2013bqueue → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0098 | p. 1, dissertation.tex:46 | [11] luk1996recursive → p. 27; [20] roth1998dependence → p. 28; [21] roth1999jump → p. 28; [26] xue2025augur → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0099 | p. 1, dissertation.tex:48 | [8] kappes2022rcq → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0100 | p. 1, dissertation.tex:48 | [17] nikolaev2019scq → p. 28; [18] nikolaev2022wcq → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0101 | p. 2, dissertation.tex:48 | [3] denis2025nblfq → p. 26. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0102 | p. 2, dissertation.tex:48 | [23] srinath2007feedback → p. 28; [4] ebrahimi2009coordinated → p. 27; [9] lee2012prefetch → p. 27; [12] mahling2025fetch → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0106 | p. 2, sections/02_background.tex:8 | [24] torquati2010spsc → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0107 | p. 2, sections/02_background.tex:8 | [24] torquati2010spsc → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0109 | p. 3, sections/02_background.tex:10 | [14] michael1996queue → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0110 | p. 3, sections/02_background.tex:10 | [13] michael2004hazard → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0111 | p. 3, sections/02_background.tex:10 | [17] nikolaev2019scq → p. 28; [18] nikolaev2022wcq → p. 28; [8] kappes2022rcq → p. 27; [3] denis2025nblfq → p. 26. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0112 | p. 3, sections/02_background.tex:14 | [15] molka2009nehalem → p. 27; [2] david2013synchronization → p. 26. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0113 | p. 3, sections/02_background.tex:14 | [1] calciu2017numa → p. 26. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0114 | p. 3, sections/02_background.tex:16 | [21] roth1999jump → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0115 | p. 3, sections/02_background.tex:18 | [23] srinath2007feedback → p. 28; [4] ebrahimi2009coordinated → p. 27; [9] lee2012prefetch → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0116 | p. 3, sections/02_background.tex:18 | [12] mahling2025fetch → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0117 | p. 4, sections/02_background.tex:22 | [24] torquati2010spsc → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0118 | p. 4, sections/02_background.tex:24 | [22] schroeder2006open → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0119 | p. 4, sections/02_background.tex:24 | [5] friedrich2017omission → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0121 | p. 4, sections/03_related_work.tex:6 | [6] giacomoni2008fastforward → p. 27; [24] torquati2010spsc → p. 28; [19] preudhomme2010batchqueue → p. 28; [25] wang2013bqueue → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0122 | p. 4, sections/03_related_work.tex:6 | [19] preudhomme2010batchqueue → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0123 | p. 4, sections/03_related_work.tex:8 | [14] michael1996queue → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0124 | p. 4, sections/03_related_work.tex:8 | [16] morrison2013queues → p. 27; [17] nikolaev2019scq → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0125 | p. 4, sections/03_related_work.tex:8 | [18] nikolaev2022wcq → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0126 | p. 4, sections/03_related_work.tex:8 | [3] denis2025nblfq → p. 26. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0127 | p. 4, sections/03_related_work.tex:8 | [8] kappes2022rcq → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0128 | p. 4, sections/03_related_work.tex:12 | [11] luk1996recursive → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0129 | p. 4, sections/03_related_work.tex:12 | [20] roth1998dependence → p. 28; [21] roth1999jump → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0130 | p. 4, sections/03_related_work.tex:12 | [26] xue2025augur → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0131 | p. 4, sections/03_related_work.tex:14 | [23] srinath2007feedback → p. 28; [4] ebrahimi2009coordinated → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0132 | p. 4, sections/03_related_work.tex:14 | [9] lee2012prefetch → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0133 | p. 5, sections/03_related_work.tex:14 | [12] mahling2025fetch → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0134 | p. 5, sections/03_related_work.tex:18 | [10] li2014tail → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0135 | p. 5, sections/03_related_work.tex:18 | [22] schroeder2006open → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0136 | p. 5, sections/03_related_work.tex:18 | [5] friedrich2017omission → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0137 | p. 5, sections/03_related_work.tex:18 | [7] kalibera2013rigorous → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0140 | p. 5, sections/03_related_work.tex:38 | [6] giacomoni2008fastforward → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0141 | p. 5, sections/03_related_work.tex:39 | [24] torquati2010spsc → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0142 | p. 5, sections/03_related_work.tex:40 | [19] preudhomme2010batchqueue → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0143 | p. 5, sections/03_related_work.tex:41 | [25] wang2013bqueue → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0144 | p. 5, sections/03_related_work.tex:42 | [14] michael1996queue → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0145 | p. 5, sections/03_related_work.tex:43 | [16] morrison2013queues → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0146 | p. 5, sections/03_related_work.tex:44 | [17] nikolaev2019scq → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0147 | p. 5, sections/03_related_work.tex:45 | [18] nikolaev2022wcq → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0148 | p. 5, sections/03_related_work.tex:46 | [8] kappes2022rcq → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0149 | p. 5, sections/03_related_work.tex:47 | [3] denis2025nblfq → p. 26. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0151 | p. 6, sections/03_related_work.tex:67 | [11] luk1996recursive → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0152 | p. 6, sections/03_related_work.tex:68 | [21] roth1999jump → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0153 | p. 6, sections/03_related_work.tex:69 | [9] lee2012prefetch → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0154 | p. 6, sections/03_related_work.tex:70 | [26] xue2025augur → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0155 | p. 6, sections/03_related_work.tex:71 | [10] li2014tail → p. 27. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0167 | p. 13, sections/06_methodology.tex:6 | [3] denis2025nblfq → p. 26. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0168 | p. 13, sections/06_methodology.tex:20 | [24] torquati2010spsc → p. 28. Each printed number resolves to the corresponding bibliography destination. |
| ED-OBJ-0169 | p. 13, sections/06_methodology.tex:20 | [24] torquati2010spsc → p. 28. Each printed number resolves to the corresponding bibliography destination. |

| Object | Entry | Title in source | Print and link result |
| --- | --- | --- | --- |
| ED-OBJ-0185 | p. 26, [1], references.bib:212 | Black-Box Concurrent Data Structures for NUMA Architectures | 1 printed citation link(s) reach [1] on p. 26. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0186 | p. 26, [2], references.bib:201 | Everything You Always Wanted to Know About Synchronization but Were Afraid to Ask | 1 printed citation link(s) reach [2] on p. 26. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0187 | p. 26, [3], references.bib:114 | NBLFQ: A Lock-Free MPMC Queue Optimized for Low Contention | 5 printed citation link(s) reach [3] on p. 26. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0188 | p. 27, [4], references.bib:179 | Coordinated Control of Multiple Prefetchers in Multi-Core Systems | 3 printed citation link(s) reach [4] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0189 | p. 27, [5], references.bib:267 | Coordinated Omission in NoSQL Database Benchmarking | 2 printed citation link(s) reach [5] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0190 | p. 27, [6], references.bib:1 | FastForward for Efficient Pipeline Parallelism: A Cache-Optimized Concurrent Lock-Free Queue | 3 printed citation link(s) reach [6] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0191 | p. 27, [7], references.bib:278 | Rigorous Benchmarking in Reasonable Time | 1 printed citation link(s) reach [7] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0192 | p. 27, [8], references.bib:102 | A Family of Relaxed Concurrent Queues for Low-Latency Operations and Item Transfers | 4 printed citation link(s) reach [8] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0193 | p. 27, [9], references.bib:156 | When Prefetching Works, When It Doesn't, and Why | 4 printed citation link(s) reach [9] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0194 | p. 27, [10], references.bib:246 | Tales of the Tail: Hardware, OS, and Application-Level Sources of Tail Latency | 3 printed citation link(s) reach [10] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0195 | p. 27, [11], references.bib:125 | Compiler-Based Prefetching for Recursive Data Structures | 3 printed citation link(s) reach [11] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0196 | p. 27, [12], references.bib:235 | Fetch Me If You Can: Evaluating CPU Cache Prefetching and Its Reliability on High-Latency Memory | 3 printed citation link(s) reach [12] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0197 | p. 27, [13], references.bib:55 | Hazard Pointers: Safe Memory Reclamation for Lock-Free Objects | 1 printed citation link(s) reach [13] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0198 | p. 27, [14], references.bib:44 | Simple, Fast, and Practical Non-Blocking and Blocking Concurrent Queue Algorithms | 3 printed citation link(s) reach [14] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0199 | p. 27, [15], references.bib:190 | Memory Performance and Cache Coherency Effects on an Intel Nehalem Multiprocessor System | 1 printed citation link(s) reach [15] on p. 27. Entry starts and ends visibly in the reference block. Intel is lowercased in print. |
| ED-OBJ-0200 | p. 27, [16], references.bib:67 | Fast Concurrent Queues for x86 Processors | 2 printed citation link(s) reach [16] on p. 27. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0201 | p. 28, [17], references.bib:78 | A Scalable, Portable, and Memory-Efficient Lock-Free FIFO Queue | 4 printed citation link(s) reach [17] on p. 28. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0202 | p. 28, [18], references.bib:91 | wCQ: A Fast Wait-Free Queue with Bounded Memory Usage | 4 printed citation link(s) reach [18] on p. 28. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0203 | p. 28, [19], references.bib:21 | BatchQueue: Fast and Memory-Thrifty Core to Core Communication | 4 printed citation link(s) reach [19] on p. 28. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0204 | p. 28, [20], references.bib:136 | Dependence-Based Prefetching for Linked Data Structures | 2 printed citation link(s) reach [20] on p. 28. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0205 | p. 28, [21], references.bib:145 | Effective Jump-Pointer Prefetching for Linked Data Structures | 4 printed citation link(s) reach [21] on p. 28. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0206 | p. 28, [22], references.bib:257 | Open Versus Closed: A Cautionary Tale | 2 printed citation link(s) reach [22] on p. 28. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0207 | p. 28, [23], references.bib:168 | Feedback Directed Prefetching: Improving the Performance and Bandwidth-Efficiency of Hardware Prefetchers | 3 printed citation link(s) reach [23] on p. 28. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0208 | p. 28, [24], references.bib:12 | Single-Producer/Single-Consumer Queues on Shared Cache Multi-Core Systems | 8 printed citation link(s) reach [24] on p. 28. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0209 | p. 28, [25], references.bib:32 | B-Queue: Efficient and Practical Queuing for Fast Core-to-Core Communication | 3 printed citation link(s) reach [25] on p. 28. Entry starts and ends visibly in the reference block. |
| ED-OBJ-0210 | p. 28, [26], references.bib:223 | Augur: Semantics-Aware Temporal Prefetching for Linked Data Structure | 3 printed citation link(s) reach [26] on p. 28. Entry starts and ends visibly in the reference block. |

## Venue and stage profile

| Object | Requirement | Authority / access | Verified fact or limitation | Disposition |
| --- | --- | --- | --- | --- |
| ED-OBJ-0211 | Document extent | Manifest and PDF, 2026-12-06; no venue clause | 28 one-sided Letter pages of 612 × 792 pt. File and printed page numbers run 1–28. References begin on p. 26. | checked |
| ED-OBJ-0212 | Count under official page limit | Manifest and PDF, 2026-12-06; no venue clause | No venue, year, track or limit-counting rule was supplied, so the official count and permitted length are undetermined. | not_applicable |
| ED-OBJ-0213 | Required submission checklist | Manifest and PDF, 2026-12-06; no venue clause | No applicable mandate or required location is known. No reviewer checklist is appended; a local protocol freeze checklist is a different document. | not_applicable |
| ED-OBJ-0214 | Template, margins, anonymity regime, required statements and supplemental placement | Manifest and PDF, 2026-12-06; no venue clause | The source selects 11 pt article, one-inch margins and a single column. No venue or degree-program rules were identified for compliance assessment. | not_applicable |

ED-OBJ-0215 — appendix navigation has no targets in this submission.

## Anonymity and submission boundary

The Editorial default anonymity screen was applied to the supplied manuscript even though the stage is a dissertation draft. The local checkout and the path by which the auditor opened a file are separate from what an external reader can reach. No confirmed disclosure in the PDF. In particular, title searching was unnecessary.

| Object | Channel | Route | Result / limitation |
| --- | --- | --- | --- |
| ED-OBJ-0216 | Cover, body and footer | pp. 1–28 | No byline, affiliation, address, email, signature or acknowledgments. Footers contain page numbers. The platform and processor are study objects. The numbered bibliography attributes third-party work without a statement connecting a named author to the dissertation. |
| ED-OBJ-0217 | Table and figure contents | pp. 5–25, Tables 1–12, Fig. 1 | Literature tables contain cited authors’ names; the sole plotted graphic contains series, platform observables and block labels. No QR code, personal link or signature appears. |
| ED-OBJ-0218 | Document information and attachments | PDF Info dictionary, custom fields and trailer | Author is empty. Creator is LaTeX with hyperref, Producer is pdfTeX-1.40.29 and PTEX.Fullbanner contains TeX version information. No XMP metadata stream, embedded files, forms or JavaScript; title, keywords and subject describe the study. |
| ED-OBJ-0219 | Annotation and link actions | pp. 1–28, complete Annots arrays | All 111 annotations are internal GoTo links with empty Contents. All targets resolve locally. Zero URI actions, external redirects, preprint links, reviewer comments or link paths expose identity. |
| ED-OBJ-0220 | Referenced code and supporting checkout | p. 26, Data availability; REP-OBJ-0023, REP-F-0005 | The PDF names an implementation repository and an evidence record without a URL, archive or attachment. Local evidence is accessible to this audit. Which checkout/history, if any, a reviewer would receive remains unspecified. Reproducibility likewise found no designated anonymous code submission. |
| ED-OBJ-0221 | observations.csv | Audit evidence only, article/observations.csv | CSV contains capture-level fields and ordinals. No PDF hyperlink leads to this file. |
| ED-OBJ-0222 | within-block-ratios.csv | Audit evidence only, article/within-block-ratios.csv | CSV names numerator and baseline ordinals and treatments. No PDF hyperlink leads to this file. |
| ED-OBJ-0223 | clock-qualification.json | Audit evidence only, article/clock-qualification.json | JSON contains policy and clock exchange records. No PDF hyperlink leads to this file. |
| ED-OBJ-0224 | receipt.json | Audit evidence only, article/receipt.json | JSON includes invocation IDs and content digests; these are technical identifiers. No PDF hyperlink leads to this file. |
| ED-OBJ-0225 | plot_latency.py | Audit evidence only, article/plot_latency.py | The script derives its path from __file__ and labels only the plot axes, markers and blocks. No PDF hyperlink leads to this file. |
| ED-OBJ-0226 | RESULTS.md | Audit evidence only, article/RESULTS.md | The document uses relative links to data, report, plot and amendments. No PDF hyperlink leads to this file. |
| ED-OBJ-0227 | latency-by-capture.pdf | Audit evidence only, article/latency-by-capture.pdf | The graph is the same byte sequence as the source figure. Its metadata identify Matplotlib, and the image has no author label. No PDF hyperlink leads to this file. |

## Working comments and editorial residue

| Object | Layer | Scope | Evidence |
| --- | --- | --- | --- |
| ED-OBJ-0228 | Visible manuscript, tables and graphic | pp. 1–28 | All rendered pages inspected, including gutters, margins, table captions, math and chart text. No colored editing insertions, struck alternatives, TODO/FIXME/TBA/XXX or unfilled visible fields. The color and hatching on p. 25 encode data. |
| ED-OBJ-0229 | Collapsed comments and notes | All PDF page annotation arrays | 111 Link annotations, zero other annotation types and zero nonempty Contents fields. No text-note author, revision, widget or attachment layer to open. |
| ED-OBJ-0230 | Source correspondence | dissertation.tex and seven active section files | The older design’s future tenses and practical-bound decisions are introduced on p. 2 as historical protocol text. They are an exposition question (NAR-F-0005), not hidden editorial comments. No raw TeX reference markers or working notes surfaced in print. |
| ED-OBJ-0231 | Ancillary audit material | article/plot_latency.py, RESULTS.md, two CSVs, two JSONs and standalone figure | The script docstring describes the figure, JSON carries operational fields, and the report labels actual comparisons and policy limits. None is a working markup layer in the supplied dissertation. Reviewer accessibility of the checkout is addressed above. |

## Instruction and inventory reconciliation

Editorial §§1–2.3 map to the submission, anonymity and scope tables. §§3–4 map to the 29 language units (abstract, two unsubdivided sections and 26 subsections), 25 numbered displays, 26 bibliography entries, 55 citation groups and 34 non-bibliographic references. §§4.1–4.3 map to the appendix inventory, residue layers and 13 captioned objects. §§5–5.1 map to the 28 page renders and the measured paragraph table. §§6–8 map to the cards, coverage counts and remaining checks. The eight numbered sections and all active subsections were reconciled with the actual inclusion order. Sections 5 and 6 have introductions where present and these were read with the immediately following subsection.

Independent enumeration agrees with the coordinator inventory. Six ordinary table floats, four longtables and two captionof tables make 12; one figure makes 13. Fourteen equation environments plus four alignment environments print 25 numbered equations: some alignments number each row and others give one number to a multiline model. Source citations contain 77 key occurrences in 55 groups corresponding to 26 different entries. The actual PDF contains 77 citation actions and 34 scientific cross-reference actions, all with resolved destinations. The references in the text were checked independently of the caption/label census so absences could be detected.

## Coverage by object type

| Type | Expected / registered | Checked | Partial | Not checked | Not applicable |
| --- | --- | --- | --- | --- | --- |
| page | 28 | 28 | 0 | 0 | 0 |
| language unit | 29 | 29 | 0 | 0 | 0 |
| figure/table | 13 | 13 | 0 | 0 | 0 |
| numbered display | 25 | 25 | 0 | 0 | 0 |
| citation group | 55 | 55 | 0 | 0 | 0 |
| technical reference | 34 | 34 | 0 | 0 | 0 |
| bibliography entry | 26 | 26 | 0 | 0 | 0 |
| submission profile | 4 | 1 | 0 | 0 | 3 |
| appendix inventory | 1 | 0 | 0 | 0 | 1 |
| anonymity channel | 12 | 11 | 1 | 0 | 0 |
| residue layer | 4 | 4 | 0 | 0 | 0 |

The sole partial object concerns access to a future reviewer-facing code package. For the present PDF the hyperlink, annotation, metadata, figure and page checks are complete. No venue-specific eligibility conclusion is possible. No appendix was supplied. No prior findings, author exclusions or verified fixes entered this initial audit. No revision requests received at delivery.

## Handoff and working evidence

Narrative already records the abstract’s stopping-capture ambiguity and historical margin wording. Reproducibility owns the lack of a stable data-access route from p. 26. No second Editorial card was filed for these causes. The operator font at (20) is flagged for Notation without a scientific judgment. No external literature or venue rules were used for this local technical check.

[Object registry](work/Editorial/objects.json) · [Local findings](work/Editorial/findings.json) · [Verification of the 20 input pins](work/Editorial/input-pins.json) · [Annotation and link records](work/Editorial/links.tsv) · [Named PDF destinations](work/Editorial/destinations.txt) · [Figure 1 enlargement](work/Editorial/marker.png) · [Borderline paragraph enlargement](work/Editorial/borderline.png)

