# Literature Search Log

## Search record

- **Search date:** 2026-08-16.
- **Local source:** all 28 readable PDFs under `resources/papers/`, previously extracted and inspected through metadata, technical design, evaluation, limitations, and source-relevant passages.
- **External sources:** ACM Digital Library and DOI records; IEEE proceedings and DOI records; DBLP; arXiv; the HAL/Inria institutional archive; author or university repositories; Crossref-derived metadata exposed by publisher and institutional records.
- **Metadata rule:** a title, author list, venue, year, pagination/article number, and DOI were accepted only when visible in a primary paper, publisher record, institutional repository, DOI record, or DBLP. Conflicting or unavailable fields were omitted rather than inferred.

## Search expressions

The focused pass used exact-title and identifier searches, including:

- `"A Family of Relaxed Concurrent Queues for Low-Latency Operations and Item Transfers" 10.1145/3565514`;
- `"wCQ: A Fast Wait-Free Queue with Bounded Memory Usage" 2201.02179 10.1145/3490148.3538572`;
- `"NBLFQ: A Lock-Free MPMC Queue Optimized for Low Contention" 10.1109/IPDPS64566.2025.00090`;
- `"Augur: Semantics-Aware Temporal Prefetching for Linked Data Structure" 10.1145/3762997`;
- `"BatchQueue: Fast and Memory-Thrifty Core to Core Communication" 10.1109/SBAC-PAD.2010.34`;
- `"Tales of the Tail" 10.1145/2670979.2670988 open-loop p99.9`;
- combinations of `concurrent queue`, `tail latency`, `99.9 percentile`, `open system`, `open-loop`, `hardware prefetch`, `software prefetch`, `NUMA`, and `producer consumer placement`;
- exact-title metadata checks for every retained bibliography entry, including FastForward, SCQ, Michael--Scott, linked-data prefetching, prefetch control, NUMA, and benchmarking methodology.

## Inclusion and exclusion criteria

Included works had to contribute at least one of the following: a queue algorithm or correctness property; queue-operation or item-transfer latency; explicit upper-tail measurement; hardware- or software-prefetch mechanisms; linked-data address availability; topology/NUMA placement; open-loop workload semantics; or statistical benchmarking guidance. Peer-reviewed primary work was preferred. A preprint was used to inspect wCQ only because its peer-reviewed SPAA version and DOI were also verified.

Excluded from the manuscript were sources whose only connection was a title or secondary summary, papers without enough accessible text to support a material claim, and algorithms that would add an unnecessary queue family to Stage A. Search results about generic server optimization, network queues, or prefetching without a relevant access-pattern or methodology connection were not retained.

## Focused papers inspected

| ID | Work | Inspection depth | Explicit coverage found | Manuscript action |
|---|---|---|---|---|
| E01 | Kappes and Anastasiadis, *A Family of Relaxed Concurrent Queues for Low-Latency Operations and Item Transfers*, TOPC 9(4), Article 16, 2022, DOI 10.1145/3565514 | Full 37-page author manuscript, including definitions, algorithms, Sections 7.2.4--7.2.7, figures, and references | 99.9th-percentile operation, wait, and task latency; closed and rate-imbalanced “open” systems; no HW/SW-prefetch factor | Added to Introduction, Related Work, comparison table, and evidence records |
| E02 | Nikolaev and Ravindran, *wCQ: A Fast Wait-Free Queue with Bounded Memory Usage*, SPAA 2022, pp. 307--319, DOI 10.1145/3490148.3538572; arXiv:2201.02179 | Full peer-reviewed text through algorithm, proof discussion, evaluation, and references | bounded-memory wait-free MPMC queue; x86 and PowerPC throughput evaluation; no tail quantiles or prefetch control | Added as modern progress/memory reference and comparison-table row |
| E03 | Denis and Goedefroit, *NBLFQ: A Lock-Free MPMC Queue Optimized for Low Contention*, IPDPS 2025, pp. 962--973, DOI 10.1109/IPDPS64566.2025.00090 | Full HAL author manuscript, including algorithm, proofs, four-platform evaluation, and median latency plots | bounded lock-free MPMC ring, tagged-pointer and DWCAS variants; throughput and median communication latency; no upper-tail or prefetch control | Added to modern queue review; tagged-pointer form selected only for optional Stage B |
| E04 | Xue et al., *Augur: Semantics-Aware Temporal Prefetching for Linked Data Structure*, TACO 22(3), Article 117, 2025, DOI 10.1145/3762997 | Publisher/DOI/DBLP metadata and full abstract; full article was not accessible | hardware temporal prefetcher for linked-data workloads; abstract-level runtime and metadata claims only | Added for the narrow abstract-supported linked-prefetch claim; coverage limitation recorded |
| E05 | Preud'homme et al., *BatchQueue: Fast and Memory-Thrifty Core to Core Communication*, SBAC-PAD 2010, pp. 215--222, DOI 10.1109/SBAC-PAD.2010.34 | Full eight-page paper, including queue design and evaluation | SPSC cache-line batching, throughput/transfer time, explicit latency trade-off; no upper-tail or prefetch control | Added to Background, Related Work, and comparison table; batching moved to Stage B |
| E06 | Li et al., *Tales of the Tail: Hardware, OS, and Application-Level Sources of Tail Latency*, SoCC 2014, Article 9, DOI 10.1145/2670979.2670988 | Full 14-page paper, including workload, timestamping, tail and NUMA analyses | open-loop Poisson clients, p99.9 response, topology/NUMA and system disturbances | Added to Introduction, methodology, tail-latency review, and comparison table |
| E07 | Michael, *Hazard Pointers: Safe Memory Reclamation for Lock-Free Objects*, TPDS 15(6), 2004, DOI 10.1109/TPDS.2004.8 | Full 14-page paper, including core method and queue example | wait-free safe reclamation for general dynamic lock-free objects | Added to explain why generic linked-queue reuse is a separate mechanism; not used in mandatory dSPSC |

## Bibliography verification actions

- Replaced the FastForward technical-report citation with the peer-reviewed PPoPP 2008 paper, pp. 43--52, DOI 10.1145/1345206.1345215.
- Corrected Nikolaev's SCQ paper from PPoPP to DISC 2019, LIPIcs 146, 28:1--28:16, DOI 10.4230/LIPIcs.DISC.2019.28.
- Verified article numbers and page ranges for RCQ, wCQ, NBLFQ, Augur, BatchQueue, and Tales of the Tail.
- Verified retained DOI and pagination metadata for Michael--Scott, hazard pointers, compiler and jump-pointer prefetching, prefetch control, synchronization, NUMA, and rigorous benchmarking.
- Removed bibliography entries not cited by the revised manuscript; every remaining entry is cited.

## Coverage conclusion and limitations

The closest located queue paper is RCQ because it explicitly reports 99.9th-percentile operation and item-transfer latency. Its “open system” varies producer/dequeuer processing load rather than replaying a schedule of logical arrivals generated independently of queue completion. The focused search found queue-tail, open-loop-tail, and linked-prefetch studies, but did not find one experiment jointly crossing queue representation, verified hardware-prefetch state, feasible per-family software prefetch, placement, working-set class, and pre-generated open-loop p99.9 response.

This is a reviewed-literature statement, not a proof of nonexistence. Full text for Augur was unavailable, and publisher access may omit very recent or non-English work. NBLFQ's final proceedings metadata was available and its author manuscript was inspected. These limitations are carried into `OPEN_QUESTIONS.md` and the manuscript's scope language.
