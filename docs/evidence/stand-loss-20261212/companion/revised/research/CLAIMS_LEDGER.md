# Claims Ledger

## Dissertation findings, 6 December 2026

Within this exploratory dataset, 78 of 183 matched comparisons reversed direction. The largest observed p99.9 occurred in a zero-loss capture. All 354 primary effective counts were below 200,000. These descriptive claims use the [D532 measurements](D532_DISSERTATION_EVIDENCE.md). Formal treatment effects and a validated selection rule remain open. The ledger below records the original protocol claims.

Status values are **ready**, **hypothesis**, **design choice**, **blocked**, and **deferred**.

| ID | Material claim | Evidence | Qualification | Status |
|---|---|---|---|---|
| CL01 | The study concerns observed latency distributions, not hard real-time bounds. | Scope definition | No WCET or deadline guarantee is claimed. | ready |
| CL02 | Tail latency and throughput are different responses. | EM07, EM17–EM20 | Throughput remains secondary. | ready |
| CL03 | The selected ring exposes arithmetic slot addresses. | EM01 | Selected implementation only. | ready |
| CL04 | Torquati dSPSC uses dependent link acquisition and a bounded SPSC node cache. | EM02, EM11 | The bounded fixed-arena/order adaptation has separate gates. | ready |
| CL05 | Linked syntax alone does not establish an irregular realized address stream. | EM27 | A contiguous arena plus FIFO reuse could create stride or periodic behavior. | ready |
| CL06 | A frozen seed-permuted `C+1` node cycle removes accidental unit-stride supply without measured-path permutation work. | EM27 | Address-dependence wording is conditional on the delta/period gate. | design choice |
| CL07 | Immutable event-record address order is a controlled common stream across queue packages. | EM28, EM38 | Same persistent arena, record permutation, fixed payload, read-only consumer work, and producer/consumer index audit are required. | design choice |
| CL08 | Hardware/software prefetch interaction can be beneficial or harmful. | EM14–EM16 | No Stage A direction is asserted. | ready |
| CL09 | Placement and coherence topology can change inter-core paths. | EM09–EM10, EM17 | No portable numeric latency is transferred. | ready |
| CL10 | Shared Stage A data are producer-home; private worker buffers are worker-local. | EM29 | Alternative homes/pages are Stage C. | design choice |
| CL11 | Working-set rules use the producer-home LLC and never sum remote LLC capacities. | EM29, EM42 | Rules require common logical capacity and matched residency class, not equal package bytes. | design choice |
| CL12 | Open-loop logical arrivals do not move when the producer is late. | EM18–EM19 | One admission attempt; a full outcome is retained and separately fails the strict zero-loss regime. | design choice |
| CL13 | Admission, queue residence, and post-dequeue delivery form an exact additive end-to-end partition at queue linearization boundaries; operation diagnostics are nested. | EM25, EM51 | No strict microarchitectural partition is claimed and invocation-response services are never added twice. | design choice |
| CL14 | The primary estimand compares complete queue-design/reuse packages. | EM02, EM27, EM30 | Linked recycler work is included; pointer dependence is not the sole causal difference. | ready |
| CL15 | H1 contains seven exact effect-modification contrasts. | EM31 | IDs: H1-SW-R1, H1-SW-R2, H1-HQ, H1-HS-R1, H1-HS-R2, H1-HS-L1, H1-R12. | hypothesis |
| CL16 | H2 contains twenty exact context contrasts. | EM32 | IDs are H2-{P,W12,W23,A12,A23}-{H,R1,R2,L1}. | hypothesis |
| CL17 | The model includes full-rank nested software columns and `H:S(Q)`. | EM31–EM33 | Exact rank and estimability are pre-analysis gates; no confirmatory HW–SW–context term. | design choice |
| CL18 | H1/H2 practical inference and prospective sizing use separate standardized complete-block bootstrap max-T families. | EM33, EM40, EM56 | Seven- and twenty-member precision calculations yield `R_H1`, `R_H2`, and `R12=max(...)`; no combined 27-member family. | design choice |
| CL19 | H3 is conditionally confirmatory for six middle-load contexts under one deterministic selection algorithm and outcome-independent prospective sizing. | EM34, EM41, EM56 | Training covers 270 unordered pair/context differences; validation sizing covers 540 ordered pre-selection comparisons and reports 54 after selection. | hypothesis |
| CL20 | Leave-one-training-block-out stability is supplementary only. | EM34 | It cannot replace held-out simultaneous precision. | design choice |
| CL21 | `log(1.05)` is only a candidate sensitivity bound. | EM35, EM43 | A treatment-blind application/engineering record must freeze `delta_star` before execution or final replication counts. | blocked |
| CL22 | Stage A has 180 cells per complete block; final replication count remains symbolic. | EM36, EM43, EM56 | H1/H2 planning envelope is conditional on both family-specific precision rules; total is `180*max(max(R_H1,R_H2),Rtrain+Rval)`. | blocked |
| CL23 | Every study stage has a parameterized wall-clock feasibility gate. | EM36 | Pilot must freeze real durations; none are invented here. | design choice |
| CL24 | A changed HW-prefetch state is valid only after readback and behavioral verification. | EM15–EM16 | Unknown engines remain unknown. | design choice |
| CL25 | The primary response is the log non-interpolated inverse-ECDF run p99.9, with p99.99 gated by effective tail count. | EM39; statistical protocol | Accepted events completing during drain are included; drops have no latency and events are never pooled across runs. | design choice |
| CL26 | The narrow literature intersection remains unmeasured in the located papers. | EM21; search log | Search-bounded and limited by Augur access. | ready |
| CL27 | Any queue/prefetch policy reduces p99.9. | none | Empirical statement prohibited before measurement. | deferred |
| CL28 | Counters causally explain a latency contrast. | EM26, EM30 | Randomized response contrasts carry inference; counters are diagnostic. | deferred |
| CL29 | A stable condition-to-policy rule exists. | H3 | Requires precision-gated held-out max-T validation. | deferred |
| CL30 | Results, Discussion, final Conclusions, or a result-bearing Abstract may state findings. | none | Deferred until all gates and analysis pass. | deferred |
| CL31 | A correctly reconciled queue-full return is an observed outcome, not a run-invalidity reason. | EM37 | The run is retained; dependent confirmatory contrasts are blocked by the separate strict zero-loss gate. | design choice |
| CL32 | Stage A immutable records require no record ownership or reuse handoff. | EM38 | Mutable preparation/recycling is a Stage C extension and is outside the Stage A estimand. | design choice |
| CL33 | All confirmatory Stage A blocks belong to one role-partitioned pool and may enter H1/H2 only after the H3 access sequence. | EM44 | Training, validation, and supplemental seed subspaces remain disjoint; premature H1/H2 access is leakage. | design choice |
| CL34 | Warm-up is followed by a deterministic logical reset while cache and hardware-prefetch history remain warm. | EM45 | Persistent mappings and identical reset logic control phase identity; they do not create a cold-cache start. | design choice |
| CL35 | Ordered producer and consumer observations joined by accepted ordinal are the primary latency record. | EM46 | Histograms and quantiles are derived; the repeating record index validates but does not identify an event. | design choice |
| CL36 | Genuine effective-tail insufficiency is an observed estimability failure, not a measurement failure or repetition trigger. | EM47 | The affected cell and dependent contrasts are non-estimable; p99.99 is independently suppressed below its threshold. | design choice |
| CL37 | An invalid Stage A run can be replaced only through a new complete role-compatible 180-cell block. | EM48 | The original block and every run remain retained; replacement is limited by a pre-frozen budget. | design choice |
| CL38 | The Stage A consumer hot action is an index/payload load and fixed private checksum update completed before `f_i`. | EM49 | The mixing operation remains an implementation decision before pilot and must pass generated-code review. | design choice |
| CL39 | Service-rate and ring-distance calibration are treatment-blind prospective contracts. | EM50 | Actual durations, counts, rates, capacities, and distances remain platform/pilot outputs. | design choice |
| CL40 | The logical producer/consumer contract records handling, lookup, operation invocation, linearization, response, and consumer-action boundaries for every applicable row. | EM51 | Every row stores `run_id`; a full producer row retains attempt timing but forbids accepted identity and latency. | design choice |
| CL41 | Logical raw rows are independent of the physical production encoding. | EM52 | External immutable artifacts are production storage; inline JSON rows are fixtures only and exact encoding remains blocked before pilot. | design choice |
| CL42 | Lifecycle-aware manifests represent early and partial failure without fabricating artifacts. | EM53 | A valid completed Stage A run has stricter raw/join/integrity/count/provenance obligations. | design choice |
| CL43 | Integrity evidence explicitly relates rolling, record-content, ordered-index, and address-delta checksums to algorithm/version identities. | EM54 | Exact checksum primitives and canonical serialization remain pre-pilot decisions. | design choice |
| CL44 | Schedule envelopes use exact rational rates and half-open integer-tick horizons with semantic validation of decoded deadlines. | EM55 | Physical schedule encoding and numerical rates/horizons remain unfrozen. | design choice |
| CL45 | A treatment-blind matrix-level zero-loss feasibility bound accounts prospectively for every planned event exposure. | EM57 | Strict confirmatory zero loss remains; confidence method, `pi_matrix`, and numerical inputs are blocked. | design choice |
| CL46 | Selection, unsealing, evaluation, release, replacement, and amendment records require typed evidence and transitions. | EM58 | Cross-record hash, chronology, role, authority, and budget checks remain semantic-validator obligations. | design choice |

## Confirmatory identifier audit

- **H1 family (7):** `H1-SW-R1`, `H1-SW-R2`, `H1-HQ`, `H1-HS-R1`, `H1-HS-R2`, `H1-HS-L1`, `H1-R12`.
- **H2 family (20):** for each context operator `P`, `W12`, `W23`, `A12`, and `A23`, the suffixes are `H`, `R1`, `R2`, and `L1`; the stable ID is `H2-<operator>-<suffix>`.

The manuscript's exact-contrast tables and Section 10.3 of `EXPERIMENT_IMPLEMENTATION_SPEC.md` are the authoritative mathematical definitions. Any change to an identifier, averaging rule, direction, bound, or family requires a pre-result protocol amendment and a new full-rank/precision audit.

## Audit rule for later phases

Every empirical claim must receive a new ledger row naming run IDs or an immutable data snapshot, analysis version, estimand, adjusted uncertainty interval, multiplicity family, exclusions, and applicable factor region before it enters Results or Conclusions.

## Dissertation revision, 6 December 2026 — prior-work scope

The comparative claim concerns scheduled-arrival-to-consumer-completion tails under crossed queue and prefetch conditions. Earlier work already tests cache-sharing placement (BatchQueue), operation-latency distributions across processors (LCRQ), and cache-sensitive SPSC round-trip latency (Maffione et al.). RCQ supplies the item-transfer tail comparator. The Michael–Scott row acknowledges safe free-list reuse under the original assumptions. These statements apply to the dissertation comparison tables; the source locators are in the dissertation update to the evidence matrix. Bibliographic corrections put B-Queue in volume 41, issue 1, and preserve the capitalization of Intel Nehalem.
