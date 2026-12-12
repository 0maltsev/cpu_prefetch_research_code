# Evidence Matrix

## Dissertation evidence, 6 December 2026

D532 supplies measured evidence for the exploratory edition. Run-level observations support the loss and latency statements. Matched ratios support the direction and placement summaries. The final receipt and clock records support the reported scope and limits. [Evidence index](D532_DISSERTATION_EVIDENCE.md). The matrix below describes the original protocol.

Locations refer to records in `CORPUS_INDEX.md`; external IDs E01–E08 are defined there. Hypothesis rows use prior work to motivate a test, not to assert an unmeasured result.

| ID | Claim or planned argument | Source and precise location | Applicability limit | Treatment |
|---|---|---|---|---|
| EM01 | Cache-separated bounded SPSC rings traverse arithmetic slot addresses and can isolate producer/consumer cursors. | C04 Sec. 2, Figs. 2–3; E08 design Secs. 3–4; C05 Secs. 2–3 | Selected designs only; no tail benefit implied. | Design fact |
| EM02 | Torquati's dSPSC publishes a singly linked successor and recycles removed nodes through a bounded SPSC cache. | C04 Sec. 3, Figs. 5–6 | Source uses fallback allocation; fixed-arena exhaustion is this study's bounded adaptation and needs a refinement gate. | Design fact and scoped adaptation |
| EM03 | General linked MPMC queues require an explicit safe-reuse policy. | C11 algorithm Sec. 2; E07 Secs. 1–2 and queue example | Does not imply hazard pointers are mandatory for SPSC dSPSC. | Fact |
| EM04 | Lock-free and wait-free progress properties do not by themselves specify a latency distribution. | C10 Secs. 3–6; E02 Introduction and correctness sections | Definition-level distinction; no observed-tail claim. | Fact/inference |
| EM05 | Batching can reduce coherence communication while delaying visibility. | E05 abstract and Secs. 1–3; C05 Secs. 2–3 | BatchQueue/B-Queue; not a Stage A factor. | Prior design result |
| EM06 | Modern bounded MPMC queues differ in semantics, progress, and memory use. | C10 Secs. 4–7; E01 Secs. 3–6; E02 Secs. 2–5; E03 Secs. IV–V | Algorithms are not interchangeable baselines. | Prior designs |
| EM07 | RCQ explicitly measures p99.9 operation, wait, and task latency. | E01 Secs. 7.2.4–7.2.7, Figs. 7–10 | Its “open system” uses processing-load imbalance, not pre-generated arrivals. | Prior result |
| EM08 | NBLFQ is a bounded lock-free MPMC ring optimized for low contention and evaluated with throughput and median network latency. | E03 abstract; Secs. IV–VI; Figs. 4–16 | No upper-tail or PF control; tagged-pointer assumptions are platform-specific. | Prior result/Stage B basis |
| EM09 | Inter-core coherence and atomic costs depend on operation and topology. | C24 Secs. IV–VII; C25 Secs. 2–6 | Numeric magnitudes are platform-specific. | Prior observation |
| EM10 | NUMA placement changes shared-data-structure communication paths. | C27 Secs. 2, 6–7; C24 Secs. III–VII | Motivates placement; does not predict effect direction. | Prior observation |
| EM11 | Linked traversal reveals a future address through a dependent load; arithmetic stream methods do not directly transfer. | C15 Secs. 1–3; C16 Secs. 1–4 | Advanced hardware may learn temporal relationships. | Mechanism fact |
| EM12 | Jump pointers enable multi-hop lead by adding metadata and maintenance. | C17 Secs. 2–4, especially Sec. 2.2 | A jump-pointer FIFO is a new queue variant, not a neutral prefetch level. | Prior design result |
| EM13 | Recent hardware work targets semantics-aware temporal prefetching for linked-data workloads. | E04 publisher abstract | Full article unavailable; no queue or tail claim supported. | Abstract-supported prior work |
| EM14 | Prefetch benefit depends on timeliness, coverage, accuracy/use, pollution, bandwidth, and overhead. | C13 Secs. 2–6; C22 Secs. 1–5 | Primarily application runtime/IPC, not queue tail. | Synthesis |
| EM15 | Hardware and software prefetch can cooperate or interfere. | C13 Secs. 3, 5–6; C23 Secs. 1, 4–5 | Direction for the selected queues is unmeasured. | Prior observation |
| EM16 | Software-prefetch hint behavior and useful lead can vary by CPU and memory distance. | C12 Secs. 2–4; C18 Secs. 3–6 | No portable numeric distance. | Prior observation |
| EM17 | Tail latency is sensitive to placement, NUMA, background work, and power state in multicore services. | E06 Secs. 3–4, Figs. 5–10 | Server workloads, not in-process queue microbenchmark. | Prior observation |
| EM18 | Open arrivals are scheduled independently of completion; open and closed systems can behave differently at matched load. | C28 Secs. 1–7 and Fig. 1 | System-model principle applied here to an in-process queue. | Methodological fact |
| EM19 | Completion-coupled load generation can omit arrivals during a long response. | C29 Secs. 2–3 and Listing 1 | Database demonstration; principle transfers to scheduled queue arrivals. | Methodological fact |
| EM20 | Independent repetitions and uncertainty must be assigned at the level where variation enters. | C30 Secs. 3–10 | Tail dependence and split-plot bootstrap are additional design choices. | Methodological fact |
| EM21 | Reviewed work does not jointly cross queue representation, verified HW/SW PF, topology, pre-generated open-loop load, and p99.9 event latency. | Paper-level table; E01, E04, E06; C04, C13, C28 | Search-bounded statement, not proof of absence. | Literature synthesis |
| EM22 | H1 tests software effect modification, queue-by-hardware, hardware-by-software, and ring-level contrasts in log p99.9. | EM01–EM16; H1 registry | Seven exact IDs; no raw cross-family on-policy mean comparison. | Hypothesis |
| EM23 | H2 tests four defined prefetch effects across five context operators. | EM09–EM16, EM18–EM19; H2 registry | Twenty exact IDs; software effects average hardware and hardware effect averages packages. | Hypothesis |
| EM24 | H3 requires an independently precision-gated rule to be non-inferior on held-out blocks for six predeclared middle-load contexts. | EM20–EM21; H3 protocol | Prospective sizing covers 540 pre-selection ordered comparisons; 54 selected comparisons are later reported and no rule exists before data. | Conditional validation hypothesis |
| EM25 | Timestamp intervals partition end-to-end latency, whereas mechanism markers can overlap. | C28 Secs. 1–3; C29 Sec. 2; C24/C25 measurement analyses | Operational identity does not identify microarchitectural causal time. | Definition/design rule |
| EM26 | Counter changes cannot replace randomized latency contrasts. | C13 Secs. 4–6; C24 measurement method; C25 analysis | Counters remain useful diagnostics. | Inference rule |
| EM27 | A contiguous linked-node arena with FIFO recycling could realize a regular or periodic address stream despite dependent linkage. | EM02, EM11–EM12; protocol audit | This risk is an inference from layout/reuse, not an observed outcome. | Confound and design response |
| EM28 | Matching immutable event-record order across packages prevents payload addresses from becoming an uncontrolled family difference. | Common-event protocol; EM25–EM26 | Design control; queue metadata streams remain different. | Design rule |
| EM29 | Producer-home shared data and worker-local private buffers give one verifiable Stage A NUMA policy. | C24 Secs. III–VII; C27 Secs. 2, 6–7 | Producer-home LLC, not summed LLC capacity, defines shared-data residency. | Evidence-backed design choice |
| EM30 | The linked recycler and node-reuse path are part of the complete linked package and cannot be causally subtracted from the primary response. | EM02–EM03, EM25–EM26 | Matched subpath/counter runs are diagnostic only. | Estimand boundary |
| EM31 | H1 software comparisons must be differences of within-family effects. | EM11–EM16; explicit effect definitions | Ring distances and linked one-hop are different treatments. | Statistical design rule |
| EM32 | A finite contrast registry is required to make multiplicity and averaging reproducible. | EM20; manuscript/spec registries | Seven H1 and twenty H2 contrasts only. | Statistical design rule |
| EM33 | Standardized complete-block bootstrap max-T intervals are the selected simultaneous procedure over each frozen contrast vector. | EM20 plus predeclared bootstrap design | Procedure choice; run-level quantiles enter once and no inner event variance is added. | Statistical design choice |
| EM34 | Held-out rule validation needs its own prospective precision and inaccessible validation blocks. | EM20 | Minimum counts, deterministic selection, 270-pair training sizing, 540-member pre-selection validation sizing, and 54 reported comparisons are protocol choices. | Validation design rule |
| EM35 | A practical bound must reflect actionability and deployment cost, not sampling variance alone. | Engineering estimand definition | `log(1.05)` remains blocked pending a treatment-blind application record. | Protocol requirement |
| EM36 | Run-count feasibility requires a wall-clock model and stand-budget review before confirmation. | EM20; parameterized duration identity | No duration is fabricated; optional stages are narrowed first. | Feasibility design rule |
| EM37 | Excluding or preferentially repeating a valid run because it returned full would condition the dataset on a treatment-affected outcome. | Estimand audit; count identities | Full/drop remains observed; strict zero loss is a separate regime gate. | Inference and design rule |
| EM38 | Immutable Stage A records remove overwrite/reuse races while preserving the matched record-address stream. | Language-model ownership audit; EM28 | Mutable preparation cost is deliberately moved to Stage C. | Correctness design rule |
| EM39 | A primary empirical quantile must specify an order statistic and one-run inclusion boundary. | EM20; statistical protocol | Non-interpolated inverse ECDF selected; no cross-run event pooling. | Statistical definition |
| EM40 | Resampling run-level temporal blocks without a nested event variance layer avoids counting run-quantile uncertainty twice. | EM20; model/estimand audit | Event moving blocks remain effective-count and sensitivity tools only. | Statistical design rule |
| EM41 | H3 selection must be deterministic and independent of validation outcomes and diagnostics. | EM20; held-out validation protocol | Fixed candidate order and arithmetic mean of log run responses. | Validation design rule |
| EM42 | Common logical capacity and matched residency class do not imply equal package byte footprints. | EM02, EM29–EM30 | Package-specific metadata and recycler bytes remain in the estimand. | Estimand clarification |
| EM43 | Without an application-approved `delta_star`, final precision counts and confirmatory execution are undefined. | Engineering estimand definition; EM35–EM36 | `log(1.05)` remains sensitivity-only. | Blocking protocol requirement |
| EM44 | A common role-partitioned Stage A block pool reconciles H1/H2 reuse with sealed H3 validation. | Prospective access-control design; H3 protocol | This is a leakage-prevention rule, not literature evidence or an observed benefit. | Validation design rule |
| EM45 | A drained deterministic logical reset can preserve mappings while defining a reproducible measurement origin after warm-up. | Prospective phase-control audit | Cache and hardware-prefetch history remain warm; randomized order and recovery control residual carryover. | Measurement design rule |
| EM46 | Accepted-ordinal joining preserves logical identity without mutating shared event records. | Count/FIFO invariant audit; EM28, EM38–EM39 | Correct only after exact count, pointer, index, duplication, omission, and ordering checks pass. | Data and correctness rule |
| EM47 | Repeating a valid run after observing low effective count would condition collection on a treatment-affected tail process. | Prospective estimability audit; EM20, EM37, EM39–EM40 | Genuine low count/high autocorrelation is distinct from sample loss or corruption. | Inference and design rule |
| EM48 | Complete-block inference requires replacement at the complete-block level rather than within a failed temporal block. | Split-plot/bootstrap design; EM20, EM33, EM40 | Replacement applies only to invalid measurement/correctness failures and is prospectively capped. | Statistical design rule |
| EM49 | An explicit fixed-structure consumer checksum action makes the Stage A work and completion boundary auditable across packages. | Prospective compiler/correctness audit; EM28, EM38 | Exact integer mixing and generated-code signature remain pre-pilot implementation records. | Workload design rule |
| EM50 | Conservative service-rate and `d2` calibration can set loads/lookahead without consulting confirmatory effects. | EM14–EM16, EM18–EM20; prospective calibration contract | Numeric outputs are platform-specific and remain blocked. | Calibration design rule |
| EM51 | Operation response timestamps can overlap across cores; queue-specific linearization boundaries give a nonnegative operational residence interval and an exact additive path while preserving invocation-response diagnostics. | Linearizability definition; timestamp-contract audit | Instrumentation and clock overhead require later implementation acceptance; no measured cost is asserted. | Timing design rule |
| EM52 | A logical row contract can remain scientifically stable while a later implementation selects a binary or columnar physical encoding. | Reproducibility and storage-contract audit | Encoding, row size, endianness, compression, and copy policy remain pre-pilot freezes. | Data architecture rule |
| EM53 | Conditional lifecycle artifacts prevent an early failure record from claiming nonexistent producer, consumer, or joined data. | Failure-state and schema satisfiability audit | The implementation semantic validator must retain every artifact actually produced. | Manifest design rule |
| EM54 | Machine-readable integrity relationships require checksum algorithm/version identity as well as values and artifact SHA-256. | Reproducibility/integrity audit | SHA-256 fixes stored bytes; logical rolling/content algorithms remain independent freeze items. | Integrity design rule |
| EM55 | Exact rational offered rates and half-open integer-tick horizons avoid implicit floating-point and deadline-boundary ambiguity. | Open-loop schedule audit; EM18–EM19 | Cross-item ordering/count/horizon checks require semantic validation. | Schedule design rule |
| EM56 | Prospective precision must be independent of later candidate selection and preserve the registered H1/H2 family split. | Multiplicity and selection-leakage audit; EM20, EM33–EM34, EM41 | Uses 7 H1, 20 H2, 270 training-pair, and 540 pre-selection validation sets; counts remain pilot-dependent. | Statistical design rule |
| EM57 | A union-bound lower probability can conservatively account for simultaneous full-event exposure without assuming event independence. | Prospective zero-loss estimand audit; EM18–EM20, EM37 | Estimator, simultaneous confidence level, dependence treatment, application threshold, and inputs remain blocked. | Feasibility design rule |
| EM58 | Typed selection/access records can schema-enforce required evidence and state transitions, while referenced hashes, chronology, roles, and authority segregation require semantic validation. | Access-control/schema audit; EM41, EM44 | No authority identity or validation outcome exists in this repository. | Access-control design rule |

## Section map

- **Introduction:** EM01, EM07–EM21.
- **Background:** EM01–EM20.
- **Related Work and table:** EM01–EM21.
- **Problem Formulation and H1–H3:** EM18–EM25, EM27–EM39, EM44–EM58.
- **Operational Performance Model:** EM09–EM16, EM22–EM36.
- **Experimental Methodology:** EM01–EM20, EM22–EM58.

## Scope boundary

Stage A does not evaluate a new general-purpose FIFO, wait-free deadline guarantees, arbitrary payloads, MPMC scaling, or programmable research prefetchers. Stage B selects tagged-pointer NBLFQ only as a contention extension. Stage C isolates robustness factors. Numeric hardware behavior, fitted effects, and recommendations remain unmeasured.

## Dissertation revision, 6 December 2026 — queue comparators

| Source and locator | Evidence used in dissertation Tables 1–2 |
|---|---|
| [BatchQueue](https://doi.org/10.1109/SBAC-PAD.2010.34), §3, Figs. 6–7; [Morrison and Afek](https://doi.org/10.1145/2442516.2442527), Figs. 6–8 | BatchQueue varies L2 sharing. LCRQ compares single-processor and four-processor placements and reports the CDF of individual operation latency. |
| [Michael and Scott](https://doi.org/10.1145/248052.248106), §2, Fig. 1, E1/D19; [Maffione, Lettieri and Rizzo](https://doi.org/10.1002/spe.2675), §§5.1–5.3, Figs. 20–21 | Michael–Scott returns old dummy nodes to a free list. Maffione et al. compare embedded and indirect payloads and infer mean closed-loop round-trip time from transaction rate. Same-socket and cross-socket setups use different machines. |
| [Kappes and Anastasiadis](https://doi.org/10.1145/3565514), §§7.2.4–7.2.7, Figs. 8–10; [Augur publisher abstract](https://api.crossref.org/works/10.1145/3762997) | RCQ measures operation, wait and task tails under closed and worker-rate-imbalanced workloads. Augur's abstract supports semantic node correlations, speedup and metadata storage. Unverified evaluation dimensions are marked unknown. |
