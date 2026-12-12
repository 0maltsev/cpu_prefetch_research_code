# Corpus Index

## Scope and inspection method

The repository contains 28 readable PDFs. Each PDF was converted to temporary plain text and inspected at least at its title/metadata, abstract, technical design, evaluation-method, conclusion, and bibliography portions; topic-specific passages were then searched across the complete extracted text. The temporary extraction is not a research artifact. A focused external update added eight inspected publication records or papers, for 36 indexed records in total; these additions appear after the repository inventory. `resources/SHA256SUMS.txt` covers every included PDF, and `resources/SOURCES.tsv` maps all 36 local/external records to source evidence, access limits, and applicable checksums. Bibliographic metadata is taken from the paper, publisher/DOI record, institutional repository, or DBLP. Fields not established from those sources are marked **unverified** or **not reported**; provenance records do not guess a missing URL.

Abbreviations: HW-PF, hardware prefetching; SW-PF, software prefetching; CL, cache line; SC, sequential consistency; SPSC/MPSC/MPMC, producer/consumer cardinality; NR, not reported.

## Group 1: lock-free and cache-aware ring queues

### C01 — FastForward for Concurrent Threaded Pipelines

- **File / metadata:** `01_fastforward_2008.pdf`; John Giacomoni, Manish Vachharajani, Tipp Moseley; University of Colorado Technical Report CU-CS-1023-07, January 2007. The repository filename says 2008 because the later PPoPP paper is related, but this PDF is the 2007 precursor.
- **Structure and access:** bounded SPSC array ring; sequential slot traversal; cache-line-separated producer/consumer state; blocking behavior layered on a lock-free communication path.
- **Platform/configuration:** Intel and AMD multicore systems in Sec. 5; processor details vary by subexperiment. HW-PF and SW-PF are not experimentally controlled. Placement and queue size are evaluated; item size and memory-order assumptions are implementation-specific; batch size is effectively one for the central mechanism.
- **Workload/metrics:** synthetic pipeline communication plus applications; queue-operation time and application throughput; statistical method NR; background pollution NR.
- **Role/locations:** precursor inspected for the SPSC sequential-access case and cache-line layout. The manuscript cites the verified peer-reviewed PPoPP publication E08 instead. Relevant: Secs. 3.1–3.3 (layout/synchronization), Sec. 5 (evaluation), Sec. 7 (limits).

### C02 — Cache-Aware Lock-Free Queues for Multiple Producers/Consumers and Weak Memory Consistency

- **File / metadata:** `02_cache_aware_queues_2010.pdf`; Anders Gidenstam, Håkan Sundell, Philippas Tsigas; OPODIS 2010 proceedings metadata is **unverified from the extracted title page**.
- **Structure and access:** dynamic MPMC queue composed of array blocks; block-local sequential access with linked transitions; CAS and lazy shared-pointer updates.
- **Platform/configuration:** four-core/eight-hardware-thread Intel Core i7 920, Windows 7 64-bit (Sec. 5). HW-PF/SW-PF, precise placement, item size, batch size, and cache-pollution control NR. Weak-memory operation is part of the algorithmic claim; exact language mapping is not the present paper's baseline.
- **Workload/metrics:** randomized enqueue/dequeue mixes and producer/consumer-skew cases; operations per second; averages shown, uncertainty method NR.
- **Role/locations:** evidence that queue layout, shared-pointer update frequency, and weak-memory synchronization interact. Relevant: Secs. 3–5.

### C03 — A Lock-Free, Cache-Efficient Multi-Core Synchronization Mechanism for Line-Rate Network Traffic Monitoring

- **File / metadata:** `03_lock_free_cache_efficient_monitoring_2010.pdf`; Patrick P. C. Lee, Tian Bu, Girish Chandranmenon; IEEE IPDPS 2010 (venue identified in the paper's bibliography/cross-reference; page range and DOI unverified).
- **Structure and access:** bounded SPSC MCRingBuffer; sequential ring with cached control variables and optional batching.
- **Platform/configuration:** Intel Xeon multicore (Sec. II-C); sibling/non-sibling placement; batches 1 and 50 appear in evaluation. HW-PF/SW-PF state, exact memory ordering, background pollution NR.
- **Workload/metrics:** microbenchmark and trace-driven network-monitoring prototype; throughput and synchronization-access counts; uncertainty method NR.
- **Role/locations:** batching/control-variable caching precedent and warning that throughput-optimized amortization changes latency semantics. Relevant: Secs. II-B–II-C, III-B, V.

### C04 — Single-Producer/Single-Consumer Queues on Shared Cache Multi-Core Systems

- **File / metadata:** `04_spsc_shared_cache_2010.pdf`; Massimo Torquati; University of Pisa Technical Report TR-10-20, 2010; arXiv:1012.1824.
- **Structure and access:** Lamport ring plus unbounded linked and pooled-buffer SPSC variants; sequential ring versus pointer/allocation paths; wait-free claims are stated by the source.
- **Platform/configuration:** multiple shared-cache multicore platforms in Sec. 5; thread placement considered. HW-PF/SW-PF not controlled; queue/pool sizes vary; explicit write-memory-barrier discussion; single-item operations and application kernels.
- **Workload/metrics:** synthetic producer-consumer and kernels; throughput/operation cost; repetition and uncertainty NR; background pollution NR.
- **Role/locations:** comparison boundary for array versus linked SPSC and source-supported progress terminology. Relevant: Secs. 2–5 and Sec. 6.

### C05 — B-Queue: Efficient and Practical Queuing for Fast Core-to-Core Communication

- **File / metadata:** `05_b_queue_2013.pdf`; Junchang Wang, Kai Zhang, Xinan Tang, Bei Hua; *International Journal of Parallel Programming* 41:137–159, 2013; DOI 10.1007/s10766-012-0213-x.
- **Structure and access:** bounded SPSC array ring; sequential access; batching with adaptive backtracking.
- **Platform/configuration:** Intel Xeon X5570 and L5640 systems (Sec. 5); on-die versus cross-processor placement; batch/queue factors evaluated. HW-PF/SW-PF controls, detailed memory order, and background pollution NR.
- **Workload/metrics:** dummy and application workloads; throughput and stability; descriptive plots without a reported inferential method.
- **Role/locations:** establishes batching/backtracking as a distinct queue policy and motivates explicit batch-size control. Relevant: Secs. 2–5.

### C06 — An Efficient Unbounded Lock-Free Queue for Multi-core Systems

- **File / metadata:** `06_unbounded_lock_free_queue_2012.pdf`; Marco Aldinucci, Marco Danelutto, Peter Kilpatrick, Massimo Torquati; Euro-Par 2012, LNCS 7484, pp. 662–673.
- **Structure and access:** unbounded SPSC queue organized as a chain of fixed-size buffers; sequential within buffers, pointer transition between them; source states lock-free/unbounded behavior.
- **Platform/configuration:** Intel and AMD multicore platforms, described in Sec. 5; thread placement and buffer size evaluated. HW-PF/SW-PF, item size, background pollution, and inferential statistics NR; write-memory barriers discussed.
- **Workload/metrics:** synthetic streaming and FastFlow applications; throughput/latency-like operation cost, but not tail percentiles.
- **Role/locations:** supports keeping bounded rings and linked/buffer-chained structures analytically separate. Relevant: Secs. 2, 4, 5.

## Group 2: linked and general concurrent queues/data structures

### C07 — On the Performance of Delegation over Cache-Coherent Shared Memory

- **File / metadata:** `07_delegation_cache_coherent_memory_2015.pdf`; Darko Petrović, Thomas Ropars, André Schiper; PPoPP 2015; DOI 10.1145/2684464.2684476.
- **Structure and access:** delegation-based counters, stacks, and queues using cache-coherent request/response lines; not a lock-free queue baseline for this study.
- **Platform/configuration:** Intel Xeon Westmere and AMD Opteron Magny-Cours; socket placement and cache-coherence effects; source discusses collision between local spinning and HW-PF. SW-PF distance, item/queue size, and tail statistics NR.
- **Workload/metrics:** contended microbenchmarks; throughput and latency observations; no tail distribution.
- **Role/locations:** evidence that polling layout and prefetchers can interact in shared-memory handoff. Relevant: Sec. 3 and evaluation Secs. 4–5.

### C09 — Fast Concurrent Queues for x86 Processors

- **File / metadata:** `09_fast_concurrent_queues_x86_2013.pdf`; Adam Morrison, Yehuda Afek; PPoPP 2013, pp. 103–112; DOI 10.1145/2442516.2442527.
- **Structure and access:** linearizable nonblocking MPMC LCRQ, a linked sequence of bounded circular rings; fetch-and-add hot spots and per-ring array access.
- **Platform/configuration:** four-socket x86 server (Sec. 5); single-/multi-socket concurrency. HW-PF/SW-PF and item sizing NR; allocator/reclamation discussed; batching not central.
- **Workload/metrics:** balanced enqueue/dequeue throughput across thread counts; uncertainty/tail latency NR.
- **Role/locations:** source for contention, atomic retry/serialization, and the need not to equate MPMC evidence with MPSC. Relevant: Secs. 3–5.

### C10 — A Scalable, Portable, and Memory-Efficient Lock-Free FIFO Queue

- **File / metadata:** `10_scalable_portable_lock_free_fifo_2019.pdf`; Ruslan Nikolaev; 33rd International Symposium on Distributed Computing (DISC 2019), LIPIcs 146, Article 28, pp. 28:1–28:16; DOI 10.4230/LIPIcs.DISC.2019.28. The earlier PPoPP attribution was incorrect and has been replaced with the verified proceedings record.
- **Structure and access:** bounded scalable circular queue and unbounded linked composition; MPMC; source provides lock-freedom and linearizability arguments.
- **Platform/configuration:** x86 and POWER systems, including single-/multi-socket cases (Sec. 7); cache remapping and allocator policy discussed. HW-PF/SW-PF, tails, and pollution controls NR.
- **Workload/metrics:** balanced and producer/consumer workloads; throughput with multiple algorithms; statistical method NR.
- **Role/locations:** modern correctness-backed circular/linked design comparison; not adopted silently as MPSC baseline. Relevant: Secs. 5–7.

### C11 — Simple, Fast, and Practical Non-Blocking and Blocking Concurrent Queue Algorithms

- **File / metadata:** `11_michael_scott_queue_1996.pdf`; Maged M. Michael, Michael L. Scott; PODC 1996, pp. 267–275.
- **Structure and access:** linked-node MPMC FIFO with nonblocking CAS algorithm; linearizable and nonblocking per source; memory reclamation assumed external.
- **Platform/configuration:** multiprocessor evaluation in Secs. 3–4; exact modern cache topology inapplicable. HW-PF/SW-PF, placement, queue size, item size, batch, pollution, tail method NR; SC-style pseudocode assumptions predate C++ atomics.
- **Workload/metrics:** throughput under contention and multiprogramming.
- **Role/locations:** primary established linked lock-free queue baseline and reclamation caveat. Relevant: algorithm Sec. 2 and evaluation Secs. 3–4.

### C27 — Black-box Concurrent Data Structures for NUMA Architectures

- **File / metadata:** `27_black_box_numa_2017.pdf`; Irina Calciu, Siddhartha Sen, Mahesh Balakrishnan, Marcos K. Aguilera; ASPLOS 2017; DOI 10.1145/3037697.3037721.
- **Structure and access:** node-replicated linearizable data structures with a hierarchical shared log; includes queue evaluation but is not lock-free throughout.
- **Platform/configuration:** NUMA servers, explicit pinning and per-node memory; queue/data-structure sizes and workload mixes in Sec. 7. HW-PF/SW-PF and tail latency NR.
- **Workload/metrics:** scalability/throughput, sensitivity experiments; no queue tail percentiles.
- **Role/locations:** evidence that NUMA-aware organization and placement can dominate shared-data-structure behavior. Relevant: Secs. 2, 6–7.

## Groups 3–4: hardware and software prefetching

### C12 — Fetch Me If You Can: Evaluating CPU Cache Prefetching and Its Reliability on High Latency Memory

- **File / metadata:** `12_fetch_me_if_you_can_2025.pdf`; Fabian Mahling, Marcel Weisgut, Tilmann Rabl; DaMoN 2025, 9 pp.; DOI 10.1145/3736227.3736231.
- **Structure/access:** B+-trees and binary search; regular and pointer-dependent access; not a queue study.
- **Platform/configuration:** seven x86/ARM systems and local/remote/high-latency memory; software locality hints NTA/T0/T1/T2 and batching/interleaving; HW behavior characterized rather than globally disabled. Node sizes include cache-line-multiple cases.
- **Workload/metrics:** lookup throughput, cache/fill-buffer microbenchmarks; repeated measurements described in evaluation; no queue tail percentiles.
- **Role/locations:** recent evidence that SW-PF instructions are hints and that CPU-specific admission/reliability behavior must be characterized. Relevant: Secs. 2–5, especially Secs. 3.2–3.4.

### C13 — When Prefetching Works, When It Doesn't, and Why

- **File / metadata:** `13_when_prefetching_works_2012.pdf`; Jaekyu Lee, Hyesoon Kim, Richard Vuduc; *ACM Transactions on Architecture and Code Optimization* 9(1), Article 2, 2012; DOI 10.1145/2133382.2133384.
- **Structure/access:** benchmark suite with regular/irregular loops; analyzes compiler SW-PF and stream HW-PF.
- **Platform/configuration:** simulation plus Intel/Core2-era real systems (Sec. 4); several SW distances and HW configurations; cache/bandwidth effects. Placement/queue fields not applicable.
- **Workload/metrics:** speedup, misses, coverage/accuracy/timeliness proxies; benchmark repetitions discussed but no latency tails.
- **Role/locations:** conceptual basis for timeliness, coverage, pollution, bandwidth, and HW/SW interaction. Relevant: Secs. 2–6.

### C15 — Compiler-Based Prefetching for Recursive Data Structures

- **File / metadata:** `15_compiler_prefetch_recursive_structures_1996.pdf`; Chi-Keung Luk, Todd C. Mowry; ASPLOS VII, 1996, pp. 222–233 (venue/pages visible in source references/header; DOI unverified).
- **Structure/access:** linked lists, trees, and recursive structures; greedy/history/jump-like software schemes and prefetch distance.
- **Platform/configuration:** modeled MIPS R10000-like processor; simulated cache/memory parameters. Queue, placement, memory order, background load not applicable.
- **Workload/metrics:** pointer-intensive benchmarks; execution time and cache behavior; simulation statistics.
- **Role/locations:** primary early analysis of why pointer dependence limits lookahead and creates SW overhead. Relevant: Secs. 2–5.

### C16 — Dependence-Based Prefetching for Linked Data Structures

- **File / metadata:** `16_dependence_based_prefetching_1998.pdf`; Amir Roth, Andreas Moshovos, Gurindar S. Sohi; ASPLOS VIII, 1998, pp. 115–126 (**page range unverified from PDF extraction**).
- **Structure/access:** linked structures and load-value dependence chains; dynamic hardware prefetch engine.
- **Platform/configuration:** simulated processor/cache; linked workloads; queue/placement/memory order not applicable.
- **Workload/metrics:** speedup and coverage/accuracy-style measures; simulation methodology.
- **Role/locations:** explains why address-producing loads serialize naive pointer chasing. Relevant: Secs. 2, 4–5.

### C17 — Effective Jump-Pointer Prefetching for Linked Data Structures

- **File / metadata:** `17_jump_pointer_prefetching_1999.pdf`; Amir Roth, Gurindar S. Sohi; ISCA 1999, pp. 111–121; DOI 10.1109/ISCA.1999.765944 (verified against DBLP/IEEE metadata).
- **Structure/access:** linked lists/trees; software and hardware jump pointers at multi-node lookahead distances.
- **Platform/configuration:** simulation; distance/accuracy trade-off explicit; queue and topology fields not applicable.
- **Workload/metrics:** performance, coverage/accuracy and storage overhead.
- **Role/locations:** evidence that pointer lookahead requires extra structure and distance is a trade-off, not a universal constant. Relevant: Secs. 2–4.

### C18 — Software Prefetching for Indirect Memory Accesses

- **File / metadata:** `18_software_prefetch_indirect_accesses_2017.pdf`; Sam Ainsworth, Timothy M. Jones; CGO 2017 (**pages/DOI unverified in PDF**).
- **Structure/access:** indirect arrays and hash-table linked buckets; compiler-inserted helper-loop SW-PF.
- **Platform/configuration:** ARM Cortex-A53 and Intel Haswell; multiple lookahead distances; cache and compiler details in Sec. 5. Queue/topology/memory order not applicable.
- **Workload/metrics:** execution time/throughput and cache behavior; architecture-specific distance results; no tail latency.
- **Role/locations:** primary evidence that profitable SW-PF distance and overhead depend on architecture/access chain. Relevant: Secs. 3–6.

### C19 — An Event-Triggered Programmable Prefetcher for Irregular Workloads

- **File / metadata:** `19_event_triggered_prefetcher_2018.pdf`; Sam Ainsworth, Timothy M. Jones; ASPLOS 2018; DOI 10.1145/3173162.3173189.
- **Structure/access:** irregular arrays, lists of lists, trees/graphs; programmable HW support plus compiler annotations.
- **Platform/configuration:** simulated core/memory system; programmable event distance; queue/topology fields not applicable.
- **Workload/metrics:** suite-level performance, coverage, traffic/energy proxies; no latency tails.
- **Role/locations:** boundary evidence: sophisticated irregular prefetching is distinct from commodity software hints. Relevant: Secs. 2–8.

### C20 — Pointer Cache Assisted Prefetching

- **File / metadata:** `20_pointer_cache_prefetching_2002.pdf`; Jamison Collins, Suleyman Sair, Brad Calder, Dean M. Tullsen; MICRO 2002 (**pages/DOI unverified in PDF**).
- **Structure/access:** pointer chains and object graphs; hardware pointer cache, speculative execution/prefetch.
- **Platform/configuration:** simulated wide-issue superscalar processor; pointer-cache capacities and policies. Queue/topology fields not applicable.
- **Workload/metrics:** execution performance and cache/prefetch behavior.
- **Role/locations:** additional evidence that pointer-chain prefetch needs address-prediction machinery. Relevant: Secs. 2, 4–6.

### C21 — PACMan: Prefetch-Aware Cache Management for High Performance Caching

- **File / metadata:** `21_pacman_2011.pdf`; Carole-Jean Wu, Aamer Jaleel, Margaret Martonosi, Simon C. Steely Jr., Joel Emer; MICRO 2011 (**pages/DOI unverified in PDF**).
- **Structure/access:** multiprogrammed benchmarks; HW-PF plus LLC insertion/replacement management.
- **Platform/configuration:** modeled one- and four-core CMP; prefetch on/off and cache-policy factors; queue fields not applicable.
- **Workload/metrics:** weighted speedup and cache/prefetch behavior; no operation latency tails.
- **Role/locations:** pollution and shared-LLC interaction evidence. Relevant: Secs. 1–6.

### C22 — Feedback Directed Prefetching: Improving the Performance and Bandwidth-Efficiency of Hardware Prefetchers

- **File / metadata:** `22_feedback_directed_prefetching_2007.pdf`; Santhosh Srinath, Onur Mutlu, Hyesoon Kim, Yale N. Patt; HPCA 2007 (**pages/DOI unverified in PDF**).
- **Structure/access:** SPEC workloads with stream-based and other HW prefetchers.
- **Platform/configuration:** simulation; aggressiveness levels; accuracy, lateness, pollution feedback; bandwidth pressure. Queue/topology fields not applicable.
- **Workload/metrics:** IPC, bandwidth, accuracy/timeliness/pollution.
- **Role/locations:** definitions and limitations of prefetch-effect proxies. Relevant: Secs. 1–5.

### C23 — Coordinated Control of Multiple Prefetchers in Multi-Core Systems

- **File / metadata:** `23_coordinated_prefetchers_2009.pdf`; Eiman Ebrahimi, Onur Mutlu, Chang Joo Lee, Yale N. Patt; MICRO 2009 (**pages/DOI unverified in PDF**).
- **Structure/access:** multiprogrammed workloads with per-core HW prefetchers sharing cache/memory.
- **Platform/configuration:** simulated eight-core system; multiple aggressiveness states, shared-resource contention and bandwidth.
- **Workload/metrics:** system performance, bus traffic, per-core effects; no queue latency.
- **Role/locations:** supports treating background interference and per-core prefetch configuration as interaction factors. Relevant: Secs. 3–5.

## Groups 5–6: coherence, synchronization, and NUMA

### C24 — Memory Performance and Cache Coherency Effects on an Intel Nehalem Multiprocessor System

- **File / metadata:** `24_nehalem_memory_performance_2009.pdf`; Daniel Molka, Daniel Hackenberg, Robert Schöne, Matthias S. Müller; PACT 2009; DOI 10.1109/PACT.2009.22.
- **Structure/access:** controlled loads/stores and cache-line states; producer-consumer relevance but no queue.
- **Platform/configuration:** dual-socket Intel Xeon Nehalem, cache/NUMA/QPI placement; sequential/random access and coherence-state preparation; HW-PF considerations in benchmark design.
- **Workload/metrics:** latency and bandwidth microbenchmarks; topology-specific descriptive measurements.
- **Role/locations:** operational basis for placement classes and ownership-transfer terms, not portable numeric constants. Relevant: Secs. III–VII.

### C25 — Everything You Always Wanted to Know About Synchronization but Were Afraid to Ask

- **File / metadata:** `25_synchronization_sosp_2013.pdf`; Tudor David, Rachid Guerraoui, Vasileios Trigonakis; SOSP 2013, pp. 33–48; DOI 10.1145/2517349.2522714.
- **Structure/access:** locks, atomics, and concurrent structures across architectures; includes queues.
- **Platform/configuration:** multiple Intel, AMD, and many-core systems; thread pinning, socket/NUMA relationships, working sets and contention factors. Prefetch states not a controlled queue factor.
- **Workload/metrics:** operation throughput, hardware effects, application cases; tail latency and open-loop arrival NR.
- **Role/locations:** evidence that atomic/coherence costs are topology- and operation-dependent. Relevant: Secs. 2–6.

### C27 — Black-box Concurrent Data Structures for NUMA Architectures

Also indexed in Group 2; its role here is explicit NUMA placement and replication evidence (Sec. 7).

## Group 7: latency methodology and rigorous benchmarking

### C28 — Open Versus Closed: A Cautionary Tale

- **File / metadata:** `28_open_versus_closed_2006.pdf`; Bianca Schroeder, Adam Wierman, Mor Harchol-Balter; NSDI 2006, pp. 239–252.
- **Structure/access:** queueing/workload models, not a concurrent queue implementation.
- **Workload configuration:** open, closed, and partly open arrivals at matched nominal load; synthetic and trace-based cases.
- **Metrics/statistics:** response time and queueing behavior; implementation plus simulation; no CPU-prefetch factors.
- **Role/locations:** primary support for separating open-loop offered load from completion-coupled closed-loop load. Relevant: Secs. 2–7.

### C29 — Coordinated Omission in NoSQL Database Benchmarking

- **File / metadata:** `29_coordinated_omission_2017.pdf`; Steffen Friedrich, Wolfram Wingerath, Norbert Ritter; BTW 2017 Workshopband, LNI, pp. 215–225 (end page inferred from pagination; therefore **unverified**).
- **Structure/access:** benchmark load generators and latency collection.
- **Workload configuration:** target-rate synchronous YCSB compared with omission-avoiding generation; database workload, not queue operations.
- **Metrics/statistics:** latency distributions/maxima and throughput; illustrates missing samples caused by completion-coupled scheduling.
- **Role/locations:** direct coordinated-omission warning and scheduled-arrival timestamp boundary. Relevant: Secs. 2–5.

### C30 — Rigorous Benchmarking in Reasonable Time

- **File / metadata:** `30_rigorous_benchmarking_2013.pdf`; Tomas Kalibera, Richard E. Jones; ISMM 2013; DOI 10.1145/2464157.2464160.
- **Structure/access:** general systems benchmarking methodology.
- **Experimental configuration:** multi-level variation and repetition; examples from managed runtimes and SPEC.
- **Metrics/statistics:** effect sizes, confidence intervals, variance decomposition, repetition allocation; not tail-quantile specific.
- **Role/locations:** source for independent repetitions, hierarchical variation, and uncertainty reporting. Relevant: Secs. 3–10.

## Group 8: memory ordering and producer-consumer correctness

### C26 — Critical Sections and Producer/Consumer Queues in Weak Memory Systems

- **File / metadata:** `26_weak_memory_producer_consumer_1997.pdf`; Lisa Higham, Jalal Kawash; ISPAN 1997, pp. 56–63 (page range corroborated by C06 bibliography).
- **Structure/access:** theoretical producer-consumer protocols under weak memory; variants are not assumed equivalent to C++ queue implementations.
- **Platform/configuration:** formal memory-system models rather than a processor experiment; prefetch, topology, sizes, batching, and background load not applicable.
- **Metrics/statistics:** correctness proofs, no performance experiment.
- **Role/locations:** supports distinguishing coherence from language/architecture memory ordering and requiring a language-level correctness argument. Relevant: formal definitions and Sec. 5.

## Repository-missing items resolved by the focused update

- **C08 — BatchQueue: Fast and Memory-Thrifty Core to Core Communication** (Preud'homme et al., 2010): no PDF in the repository; a full external PDF was inspected and is indexed as E05 below.
- **C14 — Augur: Semantics-Aware Temporal Prefetching for Linked Data Structure** (2025): no PDF in the repository; publisher abstract and authoritative metadata were inspected and are indexed as E04 below. The full article remains inaccessible.

## Focused external literature update

### E01 — A Family of Relaxed Concurrent Queues for Low-Latency Operations and Item Transfers

- **Metadata:** Giorgos Kappes and Stergios V. Anastasiadis; *ACM Transactions on Parallel Computing* 9(4), Article 16, 16:1–16:37, 2022; DOI 10.1145/3565514.
- **Structure/access:** family of preallocated array-based strict or relaxed concurrent queues; RCQS is presented as linearizable and lock-free.
- **Platform/configuration:** large x86 and SPARC systems; thread counts, closed/load-imbalanced conditions, queue variants, operation and task work varied. HW-PF/SW-PF and pre-generated arrivals are not factors.
- **Metrics/statistics:** average and 99.9th-percentile enqueue, dequeue, wait, and task latency; throughput and memory footprint; descriptive comparisons.
- **Role/locations:** closest queue-tail study. Relevant: abstract; Secs. 3, 5–7; especially Secs. 7.2.4–7.2.7 and Figs. 7–10.

### E02 — wCQ: A Fast Wait-Free Queue with Bounded Memory Usage

- **Metadata:** Ruslan Nikolaev and Binoy Ravindran; SPAA 2022, pp. 307–319; DOI 10.1145/3490148.3538572; arXiv:2201.02179.
- **Structure/access:** bounded-memory wait-free MPMC ring based on SCQ, with fast and slow paths.
- **Platform/configuration:** x86 and PowerPC; queue sizes, thread counts, and producer/consumer mixes. Prefetch, tail quantiles, and open-loop schedules not controlled.
- **Metrics/statistics:** throughput and memory use; no upper-tail latency distribution.
- **Role/locations:** current progress/memory baseline and evidence for separating algorithm guarantees from measured tail. Relevant: abstract; Secs. 1–6 and evaluation figures.

### E03 — NBLFQ: A Lock-Free MPMC Queue Optimized for Low Contention

- **Metadata:** Alexandre Denis and Charles Goedefroit; IPDPS 2025, pp. 962–973; DOI 10.1109/IPDPS64566.2025.00090; full HAL author manuscript inspected.
- **Structure/access:** bounded MPMC ring with tagged-pointer and DWCAS forms; source proves lock-freedom and FIFO properties and targets one CAS on the uncontended critical path.
- **Platform/configuration:** four x86, AMD, and ARM systems; producer/consumer thread counts; network-library integration. No explicit HW/SW-prefetch factor.
- **Metrics/statistics:** producer/consumer throughput, CAS-failure rate, median network latency; no tail quantiles or open-loop schedule.
- **Role/locations:** selected tagged-pointer algorithm for optional Stage B only. Relevant: Secs. IV–VI, Algorithms 1–4, Figs. 4–16.

### E04 — Augur: Semantics-Aware Temporal Prefetching for Linked Data Structure

- **Metadata:** Feng Xue, Junliang Wu, Chenji Han, Xinyu Li, Tingting Zhang, Tianyi Liu, Fuxin Zhang; *ACM Transactions on Architecture and Code Optimization* 22(3), Article 117, 117:1–117:27, 2025; DOI 10.1145/3762997.
- **Inspection limit:** publisher abstract plus DOI/DBLP metadata; full text was unavailable.
- **Structure/access:** semantics-aware hardware temporal prefetching for linked-data workloads; not a queue implementation.
- **Metrics/statistics:** abstract reports application performance and metadata overhead; latency quantiles, queue placement, and open-loop load are not established from accessible text.
- **Role/locations:** supports only the narrow claim that recent hardware research targets linked-data temporal prediction.

### E05 — BatchQueue: Fast and Memory-Thrifty Core to Core Communication

- **Metadata:** Thomas Preud'homme, Julien Sopena, Gaël Thomas, Bertil Folliot; SBAC-PAD 2010, pp. 215–222; DOI 10.1109/SBAC-PAD.2010.34.
- **Structure/access:** SPSC cache-line batching with a small fixed metadata footprint.
- **Platform/configuration:** Xeon X5472 core-to-core evaluation; 32-bit items; batching intrinsic to the design; no controlled HW/SW-prefetch or topology sweep.
- **Metrics/statistics:** transfer time and throughput; the paper explicitly identifies increased latency from batching; no tail quantiles.
- **Role/locations:** establishes batching as a separate latency/throughput treatment. Relevant: abstract, Secs. 1–3.

### E06 — Tales of the Tail: Hardware, OS, and Application-Level Sources of Tail Latency

- **Metadata:** Jialin Li, Naveen Kr. Sharma, Dan R. K. Ports, Steven D. Gribble; SoCC 2014, Article 9, 9:1–9:14; DOI 10.1145/2670979.2670988.
- **Structure/access:** null RPC, Memcached, and Nginx services rather than a queue microbenchmark.
- **Platform/configuration:** multicore Linux server; core assignment, interrupt routing, NUMA, background processes, power state; open-loop Poisson clients.
- **Metrics/statistics:** full latency distributions and p99.9; timestamp boundaries and queuing model.
- **Role/locations:** tail-latency and open-loop precedent. Relevant: Secs. 3.2–4.7 and Figs. 5–10.

### E07 — Hazard Pointers: Safe Memory Reclamation for Lock-Free Objects

- **Metadata:** Maged M. Michael; *IEEE Transactions on Parallel and Distributed Systems* 15(6):491–504, 2004; DOI 10.1109/TPDS.2004.8.
- **Structure/access:** wait-free reclamation methodology for dynamic lock-free objects, with a queue example.
- **Platform/configuration:** reclamation threshold and comparison experiments; queue-prefetch factors not applicable.
- **Metrics/statistics:** memory-management overhead and data-structure throughput.
- **Role/locations:** explains why general linked-node reuse cannot be left implicit; not the policy selected for mandatory dSPSC. Relevant: Secs. 1–4 and queue example.

### E08 — FastForward for Efficient Pipeline Parallelism: A Cache-Optimized Concurrent Lock-Free Queue

- **Metadata:** John Giacomoni, Tipp Moseley, Manish Vachharajani; PPoPP 2008, pp. 43–52; DOI 10.1145/1345206.1345215.
- **Structure/access:** cache-optimized SPSC bounded ring for pipeline parallelism.
- **Platform/configuration:** weakly and strongly ordered multicore systems, queue size and core placement; no explicit HW/SW-prefetch treatment.
- **Metrics/statistics:** enqueue/dequeue time and application pipeline performance; no tail quantiles.
- **Role/locations:** peer-reviewed citation replacing the C01 technical-report entry. Relevant: design Secs. 3–4 and evaluation Secs. 5–6.

## Corpus-wide limitations

The reviewed queue and prefetch studies do not jointly control verified HW-PF state, feasible per-family SW-PF, producer/consumer topology, working-set class, pre-generated open-loop offered load, and p99.9 end-to-end FIFO latency. RCQ is closer than the original repository-only assessment because it reports p99.9 queue and item-transfer latencies, and Tales of the Tail supplies a direct open-loop-tail precedent. The remaining gap is therefore the controlled intersection of representation, prefetch policy, topology, and offered load, not the existence of queue-tail or linked-prefetch work in isolation. Full-text access to Augur remains a coverage limitation.
