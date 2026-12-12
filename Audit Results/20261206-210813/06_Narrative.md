# Narrative audit — D532 dissertation

Run D532-20261206-210813. Initial English review, dissertation draft, no target venue. Assigned reviewer 01a24c8b-61d6-7420-97c8-00f9b5fb740c. Instruction source ToughAIPaperReviewer 04adaedb1e4279763af529e9054e1eceb86c35c0. Read Narrative, Common, ReportFormat, ignore and the run manifest. No user exclusions or previous issue registry.

## Access and first reading

I opened the authoritative 28-page dissertation.pdf (b560ffd91aa0801c1d8917ecef098597fcbe7979404c18782a56d52cfe76a229, 544,382 bytes), extracted its text, rendered all 28 pages, and inspected the page sequence and Figure 1. Printed page numbers equal the one-based file indices. I read the active dissertation.tex and the seven section inputs reached from lines 64–71, checked the bibliography binding and the included figure. I compared file hashes with the manifest, including the identical article and manuscript figure PDFs. The active introduction is inline; sections/01_introduction.tex, sections/07_conclusion.tex and main.pdf are outside the typeset dissertation. References occupy pp. 26–28; there is no appendix. Paper paths below are relative to /home/omaltsev/research/cpu_prefetch_research_paper/paper. Article files are in /home/omaltsev/research/cpu_prefetch_research_code/docs/evidence/stage18/D532-RETAINED-20261206-01/article.

A systems reader wants to know whether a hardware or queue-specific software prefetch policy helps the long end of scheduled-arrival-to-completion time without confusing a rejected offer with a short latency. Queue studies and memory studies supply parts of that question. A ring can address a future slot directly, whereas the next link must first be loaded and node reuse adds work. The longer-term protocol fixes comparisons and separate training/validation gates. The actual evidence is a single-platform, two-block exploratory series, complete once and truncated on loss in block two. Its strongest illustration is a very long accepted-event tail with every offer accepted, separate from the observed loss; paired directions often change. Short windows, unequal second-block coverage, placement-dependent timing qualification and lack of an independent validation set preclude a treatment recommendation. No independent role conclusion was used in this reading.

**Main result of the audit.** The abstract’s medians and matched-direction count survive a report-level recheck. Section 8 distinguishes descriptive observations, causal explanations, equivalence and deployable selection with care. Eight noncritical findings concern the title’s implied scope, abstract interpretation, historical tense and navigation. All 83 Narrative objects have been checked, including the closest-work comparison against Literature. No critical Narrative finding, previously verified fix or orange finding.

## Finding cards

| Local ID | Severity · confidence | Finding | Evidence objects |
| --- | --- | --- | --- |
| NAR-F-0001 | Noncritical · supported | The title promises factor effects beyond the exploratory result | NAR-OBJ-0001 |
| NAR-F-0002 | Noncritical · confirmed | The abstract leaves the stopping capture’s inclusion ambiguous | NAR-OBJ-0004 |
| NAR-F-0003 | Noncritical · confirmed | The abstract leaves the measured latency endpoints implicit | NAR-OBJ-0002, NAR-OBJ-0028 |
| NAR-F-0004 | Noncritical · confirmed | The abstract invokes an effective-count gate without explaining it | NAR-OBJ-0008, NAR-OBJ-0030 |
| NAR-F-0005 | Noncritical · confirmed | Historical margin language reads as current protocol status | NAR-OBJ-0017, NAR-OBJ-0040, NAR-OBJ-0061, NAR-OBJ-0062 |
| NAR-F-0006 | Noncritical · confirmed | Contribution statements lack adjacent destination references | NAR-OBJ-0018, NAR-OBJ-0026, NAR-OBJ-0027 |
| NAR-F-0007 | Noncritical · confirmed | Six sections need opening guides to their subsections | NAR-OBJ-0045, NAR-OBJ-0046, NAR-OBJ-0047, NAR-OBJ-0048, NAR-OBJ-0049, NAR-OBJ-0050 |
| NAR-F-0008 | Noncritical · confirmed | The main text lacks a diagram of the measured event path | NAR-OBJ-0079 |

### NAR-F-0001 — The title promises factor effects beyond the exploratory result

**Noncritical · open · supported.** dissertation.pdf file/printed p. 1; dissertation.tex line 30. “Effects of Access Pattern, Placement, and Offered Load”

The subtitle invites readers to expect estimated contributions from each named factor. Section 7.3 reports stratified hardware ratios by placement. Section 4.3 bundles address pattern with queue/recycler costs, and §8 explicitly leaves RQ1 and RQ2 unresolved. Readers discovering the work by title may expect an identified access-pattern effect or load-response result. The body and abstract qualify the evidence, so this is a scope cue.

Use “Prefetching and Tail Latency in Two Inter-Core Queue Packages: A Measurement Protocol and Exploratory Results on One Xeon Platform.”

**Closure.** Title identifies the descriptive evidence and avoids promising resolved factor effects.

### NAR-F-0002 — The abstract leaves the stopping capture’s inclusion ambiguous

**Noncritical · open · confirmed.** dissertation.pdf file/printed p. 1; dissertation.tex line 38. “before the first capture with queue-full returns stopped collection”

“Before the first capture” can place the loss-bearing capture outside the reported 354. Section 7.1 and ordinal 353 establish that the 354th retained capture contained all 762 FULL returns. The six later scheduled captures lack observations. Including the trigger matters to the latency and paired summaries. The correct counts in the body make the repair local.

Use “We retained 354 captures across all 180 settings, including the final capture, whose queue-full returns triggered the stop.”

**Closure.** The abstract identifies both the stop rule and the terminal capture’s membership.

### NAR-F-0003 — The abstract leaves the measured latency endpoints implicit

**Noncritical · open · confirmed.** dissertation.pdf file/printed p. 1; dissertation.tex line 38. “A high latency percentile measures what happened to the events that entered.”

An abstract reader cannot distinguish time spent inside the queue from the scheduled-arrival-to-completion interval. Section 7.1 includes producer lateness before publication and consumer action after removal. The abstract only identifies the accepted-event population. Operation service time and queue residence are plausible alternative readings of the headline microseconds. The full text defines the interval precisely.

Use “For accepted events, we measured time from scheduled arrival to completion of the consumer action. We counted queue-full returns separately.”

**Closure.** The standalone abstract gives start, end and accepted-event population.

### NAR-F-0004 — The abstract invokes an effective-count gate without explaining it

**Noncritical · open · confirmed.** dissertation.pdf file/printed p. 1; dissertation.tex line 38. “below the specified effective-count threshold”

The gate is central to the limit on policy selection. A nonspecialist reader cannot tell what distinguishes the effective count from the number of accepted events. Section 6.7 relates the gate to dependence among tail observations and sets its primary threshold at 200,000. Section 8 applies it to every run. Readers may mistake a failed precision gate for missing events, or interpret small ratios as measured equivalence. The numerical summaries themselves survive.

Use “After accounting for dependence among observations, every capture fell below the effective-count threshold of 200,000 for estimating the 99.9th percentile. We therefore report the observed tails descriptively.”

**Closure.** The abstract explains the kind of information assessed and the consequence of failing the gate.

### NAR-F-0005 — Historical margin language reads as current protocol status

**Noncritical · open · confirmed.** dissertation.pdf file/printed p. 2, 9–11, 21; sections/04_problem_formulation.tex line 82. “No application latency budget or authorized engineering decision exists in the repository.”

Section 1 dates the original design, but readers landing in §4.4 encounter a current-sounding claim that no decision exists. Page 2 reports adoption of ln(1.05) as a research margin, p.9 calls the same value sensitivity-only, Table 3 says “to be frozen,” and §6.8 still makes future sizing contingent on an unresolved margin. The historical qualification is seven pages away at first recurrence. A reader may apply the wrong margin status when moving from protocol to results. The chronology is recoverable and §8 correctly limits inference.

Add at §4.4: “At the pre.1 handoff the margin remained open. The later specification adopted ln(1.05) as a research margin (Section 1). The rules below describe the historical design.” Mark Table 3 and the §6.8 freeze language as historical.

**Closure.** A reader entering §§4–6 can distinguish historical freeze conditions, the later research margin and the absence of an empirical equivalence decision.

### NAR-F-0006 — Contribution statements lack adjacent destination references

**Noncritical · open · confirmed.** dissertation.pdf file/printed p. 2; dissertation.tex line 62. “We report the incomplete second block”

The introduction gives a broad roadmap in its penultimate paragraph, but lacks parenthetical destinations next to the protocol and empirical contributions. The protocol outputs are in §§4.4, 6.7–6.8. The distinct parts of the empirical account are in §§7.1–7.3 and §8. The RQs themselves are questions. Readers must map a long historical design to a short results section unaided at the contribution statement; no extra claimed contributions are required.

Add the two contribution sentences and exact parenthetical references in the contribution table below.

**Closure.** Each contribution has an immediately adjacent reference to the actual section(s) developing it.

### NAR-F-0007 — Six sections need opening guides to their subsections

**Noncritical · open · confirmed.** dissertation.pdf file/printed p. 2, 4, 6, 10, 13, 24; sections/06_methodology.tex line 1. “Experimental Methodology”

Five parent sections begin directly with a subsection. The sixth names its general purpose without previewing all its children. Sections 2, 3, 4, 6 and 7 have no intervening prose. Section 5 has a useful two-sentence opening that omits its notation and model sequence. The independent heading census finds 26 subsections. The ten-part methodology and transition from historical protocol to executed evidence are particularly difficult to navigate. The technical material is present.

Insert a compact topic-and-order guide before each first subsection. Proposed wording for each parent is supplied below.

**Closure.** All six parent openings preview the actual subsection topics in reading order. Sections 1 and 8 have no numbered subsections.

### NAR-F-0008 — The main text lacks a diagram of the measured event path

**Noncritical · open · confirmed.** dissertation.pdf file/printed p. 8, 11, 25; sections/04_problem_formulation.tex line 24. “Latency variables”

No main-text figure depicts what is timed for an accepted event or where a rejected event exits. The only figure is an informative percentile-versus-ordinal plot. The “Mechanism map” in §5.2 is prose and equations. The underlying event-path relations are available in §§2.3 and 4.2. A reader must mentally reconstruct the distinction between end-to-end delay, queue residence and loss. This affects accessibility; the textual definitions are present.

Place a diagram next to §4.2 showing scheduled arrival, the producer’s one attempt, a FULL branch ending in a count, and an accepted branch through publication, removal and consumer-action completion. Mark the three additive intervals and refer to it in the text.

**Closure.** A cited explanatory diagram in the main text depicts the two outcomes and the endpoints without attributing a consumer latency to FULL.

## Cross-domain checks and limitations

The Practice worksheet (work/Practice/recheck.log) independently agrees with the 180/174 observed runs, all three cited ordinals, all 354 effective counts below threshold, the available-set near/far medians, the four reversal counts, and the 354 markers per percentile series. These checks support the numerical wording of the narrative. They do not measure microarchitectural causes. Practice also finds that restricting block 1 to common far-placement support gives 0.872 instead of 0.891. Section 7.3 explicitly identifies its estimand as the median over available pairs. These are different summaries; the published available-set number matches its description.

Theory and Algorithms worksheets (work/Theory/checks.txt and work/Algorithms/checks.txt) agree on the block medians, effective-count failure, reversal arithmetic and full rank of the 180-row fixed design. Both show a distinction in the prospective one-sided H3 bootstrap critical value. Coordinator should carry their mathematical disposition into any technical assessment of §6.8; Narrative’s checked conclusion is only that the data lack held-out validation and the paper makes no recommendation. Notation owns the repeated H1 symbol (hypothesis family versus hardware state). Editorial owns technical cross-reference and layout integrity; the explicit Figure 1 callout is present on p.24.

Second pass, NAR-OBJ-0012 — checked. Section 1, p.2, limits the gap to the reviewed combination of packages, prefetch policies, topology and open-loop tails. LIT-OBJ-0104, 0108 and 0109 distinguish the closest comparators by endpoint. Maffione, Lettieri and Rizzo (2019), §§5.2–5.3, compare SPSC queue and payload variants and derive average round-trip cost from the transaction rate of a two-queue ping-pong. RCQ is the closer item-tail precedent. Adding Maffione beside Torquati in §3.1 would clarify what D532 contributes by timing individual accepted events from an independent arrival schedule. The omitted comparator is recorded under LIT-F-0003. The bounded wording on p.2 supports a checked, no_issue_found verdict within Narrative. LIT-OBJ-0105–0107 agree that variation, direction changes and loss are descriptive and policy selection remains prospective. Literature records separate access limits for the exact RCQ journal version and Augur citations. These limit source-level conclusions and any broader priority claim. [Literature report](05_Literature.md) · [Maffione et al.](https://doi.org/10.1002/spe.2675) No raw event archive was inspected; independent raw extraction, measurements, formal model verification and cross-paper novelty adjudication lie outside this role. Peer working evidence is labeled as such; acceptance and global issue IDs are coordinator-owned.

## Object inventory and reconciliation

The source inclusion graph and rendered headings independently give eight numbered sections, six parents with children and 26 numbered subsections (3+3+4+3+10+3). The three H1–H3 run-in paragraphs belong to §4.4; the data-availability run-in belongs to §8. One figure contains one plot with three series, with no independent panels. Twelve numbered tables appear, connected to the appropriate section objects below; data validation and typesetting have different owners. The separate diagram obligation remains an object even when the count of such diagrams is zero.

For textual promises I segmented the title, each abstract statement, the introductory argument/RQs/two contribution paragraphs and all four conclusion paragraphs by substantive assertion. Repeated wording across locations is traced both ways; qualifications travel with the claim. Two integrated contributions come from the prose; there is no separate contributions list. Concept objects cover the prerequisites of the stated task, elapsed-time measure, comparisons and gate interpretation. Source or PDF locators accompany every result.

| Type | Inventory | Checked | Partial | Not checked | N/A |
| --- | --- | --- | --- | --- | --- |
| Promise | 29 | 29 | 0 | 0 | 0 |
| Contribution | 2 | 2 | 0 | 0 | 0 |
| Prerequisite | 16 | 16 | 0 | 0 | 0 |
| Section | 8 | 8 | 0 | 0 | 0 |
| Subsection | 26 | 26 | 0 | 0 | 0 |
| Image | 1 | 1 | 0 | 0 | 0 |
| Diagram | 1 | 1 | 0 | 0 | 0 |
| Total | 83 | 83 | 0 | 0 | 0 |

Inventory complete for the pinned Narrative scope. All applicable Narrative checks are complete. Coverage numbers count checks, including positive results and repeated passages under distinct obligations. Findings count distinct primary issues.

## Detailed checks by object

Each row is a stable object. “—” means no local finding at this scope. Source lines are one-based; short quotations from the typeset text use normalized punctuation or mathematical typography. For promises the specialist column names the domain for reconciliation; the cross-domain account above gives actual evidence available at handoff.

### Promises and evidence

| ID · promise wording | Locator | Support and disposition | Material conditions | Permissible wording | Specialist / issue |
| --- | --- | --- | --- | --- | --- |
| NAR-OBJ-0001 · Effects of Access Pattern, Placement, and Offered Load | dissertation.pdf p. 1, dissertation.tex:30 | Sections 4.3 and 6.10 compare bundled queue packages; §7.3 stratifies hardware ratios by placement. It neither isolates address dependence nor estimates a load effect. §8 leaves formal RQ1/RQ2 unresolved. | One processor, one complete block, partial replication, no confirmatory contrasts. | Title the work as a protocol and exploratory measurements across settings. | Practice / Algorithms / NAR-F-0001 |
| NAR-OBJ-0002 · A queue-full return measures whether an event entered a bounded queue. | dissertation.pdf p. 1, dissertation.tex:38 | §7.1 defines FULL as a rejection and measures accepted-event time from the scheduled arrival through the consumer action, including drain. Abstract gives the population but leaves both time boundaries implicit. | A service-time tail could differ greatly from a scheduled-arrival tail. | Define the measured interval in the opening. | Practice / NAR-F-0003 |
| NAR-OBJ-0003 · The exploratory design crossed five queue/software packages | dissertation.pdf p. 1, dissertation.tex:38 | §4.3 defines R0/R1/R2/L0/L1. §7.1 enumerates the 5 × 2 × 2 × 3 × 3 factors, five-second warmup and one-second window on the named Xeon. | Coverage once per setting is established in block 1. | Keep exploratory, factor counts and platform in the abstract. | Practice / — |
| NAR-OBJ-0004 · before the first capture with queue-full returns stopped collection | dissertation.pdf p. 1, dissertation.tex:38 | §7.1 says “including the capture that triggered the stop.” observations.csv ordinal 353 has status RETAINED_FULL and a nonempty p99.9. 180 + 174 includes it. | Only ordinals 354–359 are missing. | Specify that capture 354 (zero-based ordinal 353) ends and belongs to the retained sequence. | Practice / NAR-F-0002 |
| NAR-OBJ-0005 · The median run-level p99.9 was 10.02 and 9.86 | dissertation.pdf p. 1, dissertation.tex:38 | Table 11 and medians of nonmissing capture p999_ps / 1,000,000 give 10.0202465 and 9.863953 µs. A block median is computed across run summaries. | 180 vs 174 runs; sample composition changes after the stop. | Keep “first and observed second blocks”; make no temporal improvement claim. | Practice / — |
| NAR-OBJ-0006 · it rose from 12.14 to 2,746.26 | dissertation.pdf p. 1, dissertation.tex:38 | Ordinals 11 and 314 match on R1/H1/far/LLC/0.50; 12.141475 and 2746.256766 µs; both offered=accepted. §8 declines causal attribution. | Two observed runs; no repeated treatment distribution or maximum-delay bound. | Retain the singular “at one repeated setting”. | Practice / — |
| NAR-OBJ-0007 · reversed between blocks in 78 of 183 matched comparisons | dissertation.pdf p. 1, dissertation.tex:38 | Table 12 numerators 31+18+13+16=78; denominators 84+32+33+34=183. Pairing ratio rows by treatment and context across blocks independently gives 78 strict sign changes. | Several pairs share observations; §7.3 explicitly states dependence. | Descriptive count among matched comparisons; no reversal probability. | Practice / — |
| NAR-OBJ-0008 · All captures fell below the specified effective-count threshold. | dissertation.pdf p. 1, dissertation.tex:38 | §6.7 p.21 gives 200,000 and serially correlated tail observations; §8 gives 354 failures. Each nonempty rational effective_count in observations.csv is below 200,000. The abstract never explains what “effective” counts. | The gate limits inference even where many offers were accepted. | Briefly explain correlation-adjusted information and its consequence. | Theory / Practice / NAR-F-0004 |
| NAR-OBJ-0009 · the limits of policy selection from short measurement windows | dissertation.pdf p. 1, dissertation.tex:38 | §8 names short windows, shared baselines, missing H1 cells, clocks, and absence of either H3 role. §4.4 explains the independent selection requirement. | No validated rule on these data and no claim that short runs can never be useful. | Keep this limitation specific to the present study. | Practice / — |
| NAR-OBJ-0010 · it concerns observed latency distributions | dissertation.pdf p. 1, dissertation.tex:44 | §4.2 defines the inverse empirical quantile and §7.2 presents bounded windows and their variation. §8 explicitly disallows inference about the cause of the excursion. | An observed tail is no worst-case guarantee. | Observed, run-level distributions on this platform. | Theory / Practice / — |
| NAR-OBJ-0011 · a numeric “prefetch distance” is not a representation-independent treatment | dissertation.pdf p. 1, dissertation.tex:46 | §2.2 contrasts arithmetic lookahead with a dependent link load; §4.3 and Table 7 separate the bundled ring hints from consumer-only linked one-hop. | The linked package also pays for recycler operations; the primary comparison is between packages. | Describe feasible queue-specific hint policies. | Algorithms / — |
| NAR-OBJ-0012 · the reviewed literature does not jointly isolate | dissertation.pdf p. 2, dissertation.tex:50 | §1 limits the claim to the reviewed conjunction. Literature traces ring/list placement to Torquati, hardware/software interaction to Lee et al., and item tails to RCQ. Maffione et al. (2019), omitted from §3, measure mean round-trip latency in a two-queue SPSC ping-pong test. D532 measures per-item scheduled-arrival p99.9 across queue/prefetch packages and records rejected offers separately. | The bounded gap is intelligible. RCQ journal-version and Augur citation checks remain open in Literature. The search cannot establish an unrestricted priority claim. | Retain the scope qualifier. In §3.1 identify Maffione et al. as the close SPSC cache/latency comparison and RCQ as the item-tail precedent. | Literature · LIT-F-0003 / — |
| NAR-OBJ-0013 · How do verified hardware-prefetch configurations and feasible, family-specific software-prefetch policies modify | dissertation.pdf p. 2, dissertation.tex:55 | RQ1 is prospective. §4.4 and Table 8 specify seven contrasts. §7.3/Table 12 gives observed directional comparisons; §8 disclaims formal resolution. | Package-level comparison, equal logical capacity and residency class, recorded tails. | Use “observed ratios” for the present evidence. | Practice / Algorithms / — |
| NAR-OBJ-0014 · How do producer–consumer placement, working-set residency, and offered load change | dissertation.pdf p. 2, dissertation.tex:56 | Table 9 prespecifies twenty contrasts. §7.3 gives near H1/H0 medians 1.034/1.034 and far 0.891/0.904, but does not fit the interaction or determine a useful distance across loads. | Each placement has 45 and 42 observed pairs; clock and missingness qualify these comparisons. | Describe placement stratification; retain the broader question as prospective. | Practice / — |
| NAR-OBJ-0015 · Can independently precision-gated training and held-out measurements support | dissertation.pdf p. 2, dissertation.tex:57 | §6.8 sizes train and validation before opening, freezes candidates before unsealing and limits selection to six load-0.50 contexts. §8 says neither role was executed here. | Selection requires independent evidence for all required comparisons. | Defer RQ3. | Algorithms / Theory / — |
| NAR-OBJ-0016 · seven contrasts for H1 and twenty for H2 | dissertation.pdf p. 2, dissertation.tex:60 | Tables 8–9 enumerate seven identifiers and 4 effects × 5 context operators. §6.7 keeps their families separate. H1 here names a hypothesis family; H1 in Table 12 is a hardware state. | Counts refer to planned contrasts; §7.3 uses different descriptive pair counts. | Retain prospective language; coordinator may reconcile symbol reuse with Notation. | Theory / Notation / — |
| NAR-OBJ-0017 · it registered ln(1.05) as an application-independent research margin | dissertation.pdf p. 2, dissertation.tex:60 | §1 dates the change from pre.1 to pre.3; §4.4 p.9 again says no authorized decision exists and calls log(1.05) sensitivity only. Table 3 and §6.8 preserve historical future tense. §8 correctly limits near-one ratios. | These dated statements can coexist; identifying the vintage where the later reader needs it prevents confusion. | Date the inherited statements and point back to the updated margin. | Theory / Reproducibility / NAR-F-0005 |
| NAR-OBJ-0018 · The empirical question here is how much run-level tail latency and the direction of paired comparisons varied | dissertation.pdf p. 2, dissertation.tex:62 | Tables 11–12 and the comparison of ordinals 11/314 answer this exact question. The preceding paragraph points to §7 for measurements; the contribution sentence itself gives no specific adjacent destinations. | A descriptive contribution supported by the incomplete second block. | Point directly to §§7.1–7.3 and §8. | Practice / NAR-F-0006 |
| NAR-OBJ-0019 · the two runs’ p99.9 values differed by over two orders of magnitude | dissertation.pdf p. 26, sections/08_discussion_conclusion.tex:4 | 2746.256766 / 12.141475 exceeds 226; the loss-bearing capture instead gives 17.298764 µs. Text acknowledges the underlying cause is unidentified. | Individual observations and observed acceptance within windows only. | Retain “at the repeated … setting” and the explicit causal limitation. | Practice / — |
| NAR-OBJ-0020 · Nor does a single loss-bearing capture establish a loss rate for its treatment across blocks. | dissertation.pdf p. 26, sections/08_discussion_conclusion.tex:4 | §7.1 gives 762/835,799 = 0.0912% for this capture and distinguishes that denominator from 295,299,109 offers overall. §8 confines inference accordingly. | Only one capture recorded FULL; its own observed rate is available. | Keep the per-window and across-treatment quantities distinct. | Practice / — |
| NAR-OBJ-0021 · insufficient tail precision to establish a practical speedup or equivalence | dissertation.pdf p. 26, sections/08_discussion_conclusion.tex:6 | §6.7 sets the effective-count gate; all 354 retained captures miss it. Table 12 has descriptive ratios without simultaneous intervals. §8 rejects equivalence under the research margin. | A raw empirical quantile remains defined for each accepted-event population. | Report descriptive quantiles and do not infer equivalence. | Theory / Practice / — |
| NAR-OBJ-0022 · These qualification intervals characterize sampled exchanges | dissertation.pdf p. 26, sections/08_discussion_conclusion.tex:6 | clock-qualification.json gives both directions, near widths 136–143 ns, far 252–380 ns, strict 200 ns and exploratory 500 ns limits; four per-core strict passes. Policy flags deny continuous guarantee and correction. | §8 discloses earlier failures informed limits, fixed before this run. | Keep the sampled-exchange qualification and omit eventwise error conclusions. | Practice / Reproducibility / — |
| NAR-OBJ-0023 · the formal RQ1 and RQ2 contrasts unresolved | dissertation.pdf p. 26, sections/08_discussion_conclusion.tex:8 | §7 reports 180 then 174 settings, last six H1 absent, dependent pairs and placement-specific clock qualification. Near/far ratios give descriptive variation; §8 makes no estimated causal effect claim. | Different sets enter the block medians. | State that neither formal family was resolved. | Practice / — |
| NAR-OBJ-0024 · it supplies no deployment selection rule | dissertation.pdf p. 26, sections/08_discussion_conclusion.tex:8 | The §6.8 independent roles and frozen candidate choice are absent in the §7 executed design. §8 explains precisely what failed to qualify as selection evidence. | Exploratory runs could inform the questions, without serving as held-out validation. | Keep the conclusion restricted to the reported data. | Algorithms / — |
| NAR-OBJ-0025 · a traceable account of which tail differences, changes of direction and losses were observed | dissertation.pdf p. 26, sections/08_discussion_conclusion.tex:8 | §7.1 locates the loss; §7.2 identifies the matched outlier by ordinal; §7.3 identifies pair definitions, counts and incompleteness. §8 then names observations, ratios, clock record and receipt. | Derived article files accessible locally; raw archives remain on stand. | Describe traceability at the capture and pairing levels. | Reproducibility / — |
| NAR-OBJ-0080 · operating-system activity, power state, thread placement, and non-uniform memory access can widen upper quantiles | dissertation.pdf p. 1, dissertation.tex:44 | The claim motivates measuring a tail on pinned cores. §3.3 revisits the service-latency literature; §6.10 and §8 treat these as possible disturbances/conditions and explicitly decline attribution of the observed excursion. | Background claim about a body of work, not a diagnosis of D532. | Preserve the conditional “can” and cited context. | Literature / — |
| NAR-OBJ-0081 · The queue literature has also moved beyond mean throughput. | dissertation.pdf p. 1–2, dissertation.tex:48 | §1 identifies a concrete 99.9th-percentile queue comparator, then distinguishes progress and memory-footprint results in other work. Table 1 contrasts the response columns, preventing the blanket claim that all earlier queue studies measured only throughput. | Examples under the reviewed scope; external source fidelity is Literature’s check. | Retain the named counterexample and precise type of difference. | Literature / — |
| NAR-OBJ-0082 · prefetch studies expose timeliness, accuracy, pollution, bandwidth, and hardware–software interaction | dissertation.pdf p. 2, dissertation.tex:48 | §2.2 unpacks these concepts and §3.2 distinguishes memory/runtime responses from FIFO tail latency. The claim describes these cited studies and motivates the joint comparison. | The distinction concerns the cited response variables. NAR-OBJ-0012 records the bounded literature comparison and source-access limits. | Refer to the reviewed prefetch studies only. | Literature / — |
| NAR-OBJ-0083 · The implementation repository records the D532 observations by capture ordinal | dissertation.pdf p. 26, sections/08_discussion_conclusion.tex:10 | Direct inspection confirms observations.csv, within-block-ratios.csv, clock-qualification.json and receipt.json contain the four named classes of data. p.26 explicitly identifies stand custody for raw archives. | Derived data available to this audit. Actual raw-event custody and third-party reproducibility are separate questions. | Keep the availability statement at the named artifact level. | Reproducibility / — |

### Contribution references and destinations

| ID · contribution | Locator | Immediate reference and actual destination | Proposed navigation | Issue |
| --- | --- | --- | --- | --- |
| NAR-OBJ-0026 · Prospective protocol and historical design handoff | dissertation.pdf p. 2, dissertation.tex:60 | The explicit “Sections 4 through 6” points to §4.4 hypotheses, §5.3 model and §§6.7–6.8 gates. These are identifiable prospective design outputs distinct from descriptive measurements. This is running prose, with no parenthetical reference adjacent to the design contribution. | “The prospective protocol specifies package contrasts and a held-out selection test (Sections 4.4, 6.7 and 6.8).” | NAR-F-0006 |
| NAR-OBJ-0027 · Empirical account of variation, stopping and interpretive limits | dissertation.pdf p. 2, dissertation.tex:62 | One integrated result rather than three independent contributions. §7.1 gives retained coverage and loss, §7.2 the paired excursion, §7.3 direction changes, §8 the limits. The earlier reference to §7 is real but broad, and §1’s contribution paragraph lacks these destinations. | “We report the retained sequence and its loss-triggered stop (Section 7.1), variation in tails and comparison direction (Sections 7.2–7.3), and the limits of inference (Section 8).” | NAR-F-0006 |

### Background and task statement

| ID · object | First need / locator | Check, grounds and result | Issue |
| --- | --- | --- | --- |
| NAR-OBJ-0028 · Bounded admission and accepted-event latency | dissertation.pdf p. 1, dissertation.tex:38 | First needed in the abstract. Its first two sentences distinguish loss and the accepted population, but omit the scheduled start and consumer-completion end. §2.3 and §7.1 supply them later. A service-time reader needs both endpoints at first use. | NAR-F-0003 |
| NAR-OBJ-0029 · p99.9, per-run versus pooled percentile | dissertation.pdf p. 1, dissertation.tex:38 | “median run-level” cues the aggregation level; §4.2 orders accepted observations, takes the ceiling rank and retains drain completions. §7.2 illustrates a median across 180 captures and explains why pooling weights high loads more. | — |
| NAR-OBJ-0030 · Dependence-adjusted effective count | dissertation.pdf p. 1, dissertation.tex:38 | The abstract first relies on the gate. §6.7 p.21 relates it to tail-indicator autocorrelation and gives the 200,000 threshold; §8 explains failure precludes speedup/equivalence. The abstract needs a brief interpretation for a reader seeing 295 million offers later. | NAR-F-0004 |
| NAR-OBJ-0031 · SPSC, FIFO, progress and legitimate FULL | dissertation.pdf p. 1–3, dissertation.tex:38 | Abstract spells out single-producer/single-consumer for the ring. §2.1 gives a linearization point and distinguishes progress of a try-operation from guaranteed admission; this makes the retained FULL case intelligible. | — |
| NAR-OBJ-0032 · Ring lookahead, dependent traversal, recycler and pattern gate | dissertation.pdf p. 1, 3, dissertation.tex:46 | Introduction derives arithmetic versus load-dependent addresses and warns that arena allocation can look regular. §2.1 traces sentinel/recycler use; §2.2 gives the one-hop limit. §4.1 adds the actual stride/period gate. | — |
| NAR-OBJ-0033 · Hardware versus software prefetch and verification | dissertation.pdf p. 1–3, dissertation.tex:46 | The introduction grounds why predictability differs; §2.2 defines timeliness, coverage, accuracy and pollution; §6.4 distinguishes default and changed state, readback and behavioral probes. A requested state alone is never presented as universal hardware-off. | — |
| NAR-OBJ-0034 · Placement, working-set class, NUMA and footprint | dissertation.pdf p. 2, 14–15, dissertation.tex:55 | RQ1 presumes matched residency; §2.2 introduces cache/coherence paths and §6.3 explains near/far, producer-home storage and footprint thresholds. The explicit denial of equal byte sizes or guaranteed cache hits is important to interpreting §7. | — |
| NAR-OBJ-0035 · Open-loop offered load, lateness and drain | dissertation.pdf p. 1–4, dissertation.tex:48 | §2.3 explains that waiting for a prior completion hides stalls. §4.1 gives fixed arrival times, one attempt, and no retry; §4.2 retains accepted arrivals finishing during drain. §7.1 states what the demo actually did. | — |
| NAR-OBJ-0036 · Event identity and accepted ordinal | dissertation.pdf p. 7–8, sections/04_problem_formulation.tex:22 | §4.1 specifies independent producer/consumer observations and matches accepted ordinal inside run. The repeated record index is only a validation field, which explains how a FULL row can lack both a consumer and a latency. | — |
| NAR-OBJ-0037 · Latency partition versus diagnostic intervals | dissertation.pdf p. 3–4, 8, sections/02_background.tex:24 | §2.3 already names admission, residence and delivery; §4.2 shows telescoping scheduled arrival to checksum completion and warns nested operations overlap. §5.2 explicitly denies an additive causal interpretation of counters. | — |
| NAR-OBJ-0038 · Package estimand versus isolated address mechanism | dissertation.pdf p. 1, 9, dissertation.tex:46 | §1 introduces the stride ambiguity. §4.3 compares complete ring and linked-plus-recycler packages; §6.10 adds unequal footprints and reuse. This supports a package comparison subject to precision, without claiming a pure address effect. | — |
| NAR-OBJ-0039 · Block, whole plot, matched direction | dissertation.pdf p. 1, 15–16, 24–25, dissertation.tex:38 | Abstract flags matched comparisons. §6.4 places each hardware state around a group of cells; §7.1 states reversed order in block two. §7.3 holds context fixed and defines below-one as lower numerator latency. Reader can reconstruct a reversal without assuming independent trials. | — |
| NAR-OBJ-0040 · Practical margin and simultaneous families | dissertation.pdf p. 2, 9–10, dissertation.tex:60 | §1 distinguishes an application-independent log margin from deployment. §4.4 explains an interval wholly inside or beyond a band. The meanings are accessible, but the present-tense historical freeze status at p.9 breaks chronological continuity. | NAR-F-0005 |
| NAR-OBJ-0041 · Sealed selection and validation | dissertation.pdf p. 2, 10, 21–22, dissertation.tex:57 | RQ3 calls for training and held-out data before §4.4 specifies six contexts and ten candidates. §6.8 explains training choice, freezing, unsealing and reporting. §8 says the demo served neither role. | — |
| NAR-OBJ-0042 · Clock qualification versus latency correction | dissertation.pdf p. 2, 18, 26, dissertation.tex:62 | §6.6 explains timing provenance; §8 states the two threshold regimes, sampled exchanges and absence of correction. Clock interval widths are neither latency observations nor a continuous bound. | — |
| NAR-OBJ-0043 · Nonstandard task statement and success criteria | dissertation.pdf p. 2, 9–10, 24–26, dissertation.tex:62 | Inputs are planned open arrivals and captured accepted/failed attempts in a crossed design; outputs here are per-run tails, paired direction and loss counts. The descriptive success criterion is a traceable retained prefix. A separate confirmatory success rule uses precision, regime and held-out gates. The paper explicitly differentiates these tasks; no standard-task exemption is needed. | — |

### Structure and navigation by parent

| ID · object | First need / locator | Check, grounds and result | Issue |
| --- | --- | --- | --- |
| NAR-OBJ-0044 · Introduction | dissertation.pdf p. 1–2, dissertation.tex:41 | No numbered children. Establishes event-pipeline stakes, representation mechanism, bounded literature gap, three future questions and a distinct empirical question. The last two paragraphs supply the chronological bridge and broad §7 pointer. | — |
| NAR-OBJ-0045 · Background | dissertation.pdf p. 2–4, sections/02_background.tex:1 | Heading goes directly to §2.1. Actual order is queue objects and semantics, cache paths and hints, then ordering and latency observation; this sequence is coherent but unannounced. | NAR-F-0007 |
| NAR-OBJ-0046 · Related Work | dissertation.pdf p. 4–6, sections/03_related_work.tex:1 | Heading goes directly to §3.1. The three parts establish queue baselines, linked/regular prefetch mechanisms, then open-load/tail methodology; Tables 1–2 and the scoped synthesis appear at the end. | NAR-F-0007 |
| NAR-OBJ-0047 · Problem Formulation | dissertation.pdf p. 6–10, sections/04_problem_formulation.tex:1 | Heading goes directly to §4.1. Readers encounter schedules and records before latency variables, package estimand, then three confirmatory hypotheses. None of those transitions is previewed before §4.1. | NAR-F-0007 |
| NAR-OBJ-0048 · Operational Performance Model | dissertation.pdf p. 10–13, sections/05_cost_model.tex:1 | Opening separates possible mechanisms from estimable responses and rejects an additive physical interpretation. It does not preview the notation table or say a full-rank model follows the mechanism map. | NAR-F-0007 |
| NAR-OBJ-0049 · Experimental Methodology | dissertation.pdf p. 13–23, sections/06_methodology.tex:1 | Heading goes directly to §6.1. Its paragraph explains A/B/C, not the ten subsections. No advance path through timing, exact contrasts, sealed validation, correctness and validity threats; the longest section costs the most navigation. | NAR-F-0007 |
| NAR-OBJ-0050 · Exploratory measurements on the bare-metal stand | dissertation.pdf p. 24–25, sections/07_exploratory_results.tex:1 | Heading goes directly to §7.1. The transition from archived specification to actual results is marked by title and past tense; stops/coverage, per-run latency and matched comparisons follow in that order without a section preview. | NAR-F-0007 |
| NAR-OBJ-0051 · Discussion and conclusion | dissertation.pdf p. 26, sections/08_discussion_conclusion.tex:1 | No numbered children. Three paragraphs move from loss versus excursions to precision/clock limits to the disposition of RQ1–3. The final run-in data-availability paragraph locates the supporting record types. | — |

### Every subsection and its explanatory function

| ID · object | First need / locator | Check, grounds and result | Issue |
| --- | --- | --- | --- |
| NAR-OBJ-0052 · §2.1 Queue semantics and experimental objects | dissertation.pdf p. 2–3, sections/02_background.tex:4 | Linearizability and progress precede the bounded ring, linked node pool and safe reclamation; the last paragraph excludes wider MPMC comparisons. | — |
| NAR-OBJ-0053 · §2.2 Coherence, placement, and access pattern | dissertation.pdf p. 3, sections/02_background.tex:12 | Placement/coherence supplies the cost intuition, address predictability motivates unequal hint policies, then timeliness and verification qualify simple “on/off” expectations. | — |
| NAR-OBJ-0054 · §2.3 Ordering and latency observation | dissertation.pdf p. 3–4, sections/02_background.tex:20 | Release/acquire, immutable records and observable checksum define what completes; logical arrivals motivate the transition to the timestamp model. | — |
| NAR-OBJ-0055 · §3.1 Inter-core and concurrent queues | dissertation.pdf p. 4, sections/03_related_work.tex:4 | SPSC layout/batching is contrasted with MPMC scope; the RCQ comparison names both the shared tail metric and the differing arrival design. | — |
| NAR-OBJ-0056 · §3.2 Prefetching linked and regular accesses | dissertation.pdf p. 4–5, sections/03_related_work.tex:10 | Added metadata and speculative traversal explain why a multi-hop hint would change the object; hardware/software interaction motivates verification. | — |
| NAR-OBJ-0057 · §3.3 Tail-latency methodology | dissertation.pdf p. 5–6, sections/03_related_work.tex:16 | Open versus closed arrivals and the independent repetition unit motivate measurement. Tables 1–2 inventory scope and qualify the claimed conjunction. | — |
| NAR-OBJ-0058 · §4.1 System, arrivals, and controlled address streams | dissertation.pdf p. 6–8, sections/04_problem_formulation.tex:4 | Capacity, unchanged arrival deadlines, seed-permuted node/record paths and count identities establish inputs and post-run matching. The FULL branch has no accepted ordinal. | — |
| NAR-OBJ-0059 · §4.2 Latency variables | dissertation.pdf p. 8, sections/04_problem_formulation.tex:24 | Defines endpoints before the additive identity and distinguishes observation error, drain completion and the non-interpolated run quantile. | — |
| NAR-OBJ-0060 · §4.3 Treatments and primary estimand | dissertation.pdf p. 9, sections/04_problem_formulation.tex:59 | Five packages, context variables and hardware states precede the primary estimand; recycler costs remain bundled and multi-hop equivalence is explicitly excluded. | — |
| NAR-OBJ-0061 · §4.4 Confirmatory hypotheses | dissertation.pdf p. 9–10, sections/04_problem_formulation.tex:67 | Within-family effects precede the contrast and margin; H1/H2/H3 run-in heads then distinguish effect modification, context, and sealed selection. Current-sounding margin status needs the historical label in NAR-F-0005. | NAR-F-0005 |
| NAR-OBJ-0062 · §5.1 Notation | dissertation.pdf p. 10–11, sections/05_cost_model.tex:6 | Table 3 gathers timestamps, measurement error, packages, log response, margin and random effects before the equations; its “to be frozen” inherits the dated pre.1 viewpoint. | NAR-F-0005 |
| NAR-OBJ-0063 · §5.2 Mechanism map | dissertation.pdf p. 11, sections/05_cost_model.tex:31 | Mechanism markers overlap; counters cannot allocate causal time. Ring lead-time relation selects a feasible level, and the linked successor needs a load. Despite the title this subsection contains equations and prose only. | — |
| NAR-OBJ-0064 · §5.3 Full-rank run-level model | dissertation.pdf p. 11–13, sections/05_cost_model.tex:54 | Explicit package indicators lead to the mixed model, Table 4 maps terms to RQs, and the text explains whole-plot errors, platform conditioning and limitations before inference. | — |
| NAR-OBJ-0065 · §6.1 Staged design | dissertation.pdf p. 13, sections/06_methodology.tex:4 | Sets mandatory Stage A apart from prospective contention and lifecycle extensions. No measured MPSC, overload or SMT result follows. | — |
| NAR-OBJ-0066 · §6.2 Queue packages, address order, and correctness contract | dissertation.pdf p. 13–14, sections/06_methodology.tex:8 | Table 5 contrasts the physical objects at fixed logical capacity and spells out recycler work; the following text explains immutable records and release/acquire handoff. | — |
| NAR-OBJ-0067 · §6.3 Frozen Stage A data placement and working sets | dissertation.pdf p. 14–15, sections/06_methodology.tex:36 | Table 6 fixes home/first touch, then defines near/far and capacity thresholds for three classes. The close explicitly distinguishes class from observed hit behavior. | — |
| NAR-OBJ-0068 · §6.4 Prefetch treatments, cells, and feasibility | dissertation.pdf p. 15–17, sections/06_methodology.tex:72 | Table 7 locates software targets; arithmetic derives ring lookahead. Hardware verification, reference load, matrix exposure and feasible block budget follow before the duration equation. | — |
| NAR-OBJ-0069 · §6.5 Platform and open-loop run controls | dissertation.pdf p. 17–18, sections/06_methodology.tex:127 | Records platform and warmup choices, explains retained allocations and reset, then traces busy poll, late offers and drain; independent deadlines carry through measurement. | — |
| NAR-OBJ-0070 · §6.6 Timing and diagnostic counters | dissertation.pdf p. 18, sections/06_methodology.tex:139 | Clock gates precede ordered rows; the join and budget make the measurement path legible. Diagnostic timing/counters have their own runs to preserve primary timing. | — |
| NAR-OBJ-0071 · §6.7 Statistical protocol and exact contrasts | dissertation.pdf p. 19–21, sections/06_methodology.tex:147 | Run-level response and exact contrast families precede a complete-block bootstrap; the closing passage distinguishes within-run effective count from between-run inference. | — |
| NAR-OBJ-0072 · §6.8 H3 training and validation gate | dissertation.pdf p. 21–22, sections/06_methodology.tex:237 | Candidate ordering precedes mean-log selection; 270/540 prospective comparisons lead to 54 reported held-out comparisons. Ordered access records explain leakage prevention. | — |
| NAR-OBJ-0073 · §6.9 Correctness and validity gates | dissertation.pdf p. 22–23, sections/06_methodology.tex:262 | Object correctness precedes run validity and block replacement. Table 10 separates corruption, valid FULL, regime failure and insufficient effective count; this explains why ordinal 353 remains evidence. | — |
| NAR-OBJ-0074 · §6.10 Planned presentation and threats to validity | dissertation.pdf p. 23, sections/06_methodology.tex:289 | Prospective plots and threats are explicitly described as future. The package, external-platform and precision caveats prepare the shift to an exploratory sample. | — |
| NAR-OBJ-0075 · §7.1 Executed design and coverage | dissertation.pdf p. 24, sections/07_exploratory_results.tex:4 | Defines executed factors, time boundaries and first-loss stop before giving the observed counts and the terminal window denominator. | — |
| NAR-OBJ-0076 · §7.2 Latency within and between captures | dissertation.pdf p. 24, sections/07_exploratory_results.tex:9 | Table 11 explains weighting, identifies the repeated setting and distinguishes the extreme tail from loss; text points directly to Figure 1. | — |
| NAR-OBJ-0077 · §7.3 Prefetch comparisons within a temporal block | dissertation.pdf p. 24–25, sections/07_exploratory_results.tex:34 | Defines ratios and missing pairs before Table 12; separates median ratios from paired direction changes. Placement paragraph explicitly reserves formal interaction for a precision analysis. | — |

### Image function and interpretation limits

| ID · object | First need / locator | Check, grounds and result | Issue |
| --- | --- | --- | --- |
| NAR-OBJ-0078 · Figure 1, single shared-axis panel | dissertation.pdf p. 25, sections/07_exploratory_results.tex:30 | Inspected the rendered page, caption, §7.2 callout and asset. Three percentile series share scheduled ordinal and logarithmic µs axes; the vertical division separates blocks, the ringed p99.9 denotes the loss capture, and hatching denotes the uncollected suffix. The largest point lies earlier in block 2. This directly supports the distinction between an extreme accepted-event tail and the stop. A single axis contains all series; no panel compares causal effects. | — |

### Mandatory explanatory diagram

| ID · object | First need / locator | Check, grounds and result | Issue |
| --- | --- | --- | --- |
| NAR-OBJ-0079 · Main-text explanatory diagram check | dissertation.pdf p. 11, 25, sections/05_cost_model.tex:31 | The “Mechanism map” defines a set, a relation and a lead-time inequality. The only rendered figure is Figure 1, a measured outcome plot. Neither depicts input arrivals, accepted/FULL branches, two workers or the latency endpoints. A small event-path figure at §4.2 would explain the main setup directly. | NAR-F-0008 |

### Proposed parent-section openings for NAR-F-0007

| Insert before | Suggested text |
| --- | --- |
| §2.1 | We first describe the two FIFO packages and their admission semantics, then explain how placement and address order affect prefetch opportunities. Finally, we distinguish publication order, queue residence and end-to-end delay. |
| §3.1 | We compare inter-core queues, prefetch mechanisms for regular and linked accesses, and methods for observing tails under open arrivals. The comparison tables identify the dimensions that motivate our design. |
| §4.1 | We define the arrival process and address streams, derive the latency measures, and specify the queue packages and estimand. We then state the three prospective confirmatory hypotheses. |
| §5.1 | Table 3 collects the notation used below. We use it first to relate event-path mechanisms to latency and then to specify the run-level model and its planned contrasts. |
| §6.1 | We introduce the study stages, queue contracts, data placement and prefetch treatments (§§6.1–6.4). We then describe run controls and timing (§§6.5–6.6), statistical contrasts and held-out selection (§§6.7–6.8), and the validity gates, planned outputs and threats (§§6.9–6.10). |
| §7.1 | We report the executed settings and the loss-triggered stop, compare latency across individual captures, then examine paired prefetch comparisons within each temporal block. |

## Mandatory-check index and handoff

First reading and audience are recorded above. Narrative §§2.1–2.2 map to the prerequisite rows, including the explicit task object. Sections 3–5 map to the promises and contribution tables. Section 6 maps to all eight parents, 26 children and the historical-margin object; §6.1 maps to Figure 1 and §6.2 to the separate diagram check. Sections 7–8 map to the cards, repairs, cross-domain account and detailed tables. Related Work is assessed for argumentative function. No external novelty validation, prior-iteration comparison or venue-specific synopsis is implied.

Verification material includes the pinned source lines, first-reading note, PDF text and renderings, and the two local JSON lists in work/Narrative/. Initial issue states are open; no earlier issue was available to close, re-open or dismiss. Second-pass history: the coordinator requested reconciliation with the completed Literature review. This closed the pending check on NAR-OBJ-0012. LIT-F-0003 remains open under Literature.
