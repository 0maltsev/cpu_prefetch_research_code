# Status

## Dissertation edition, 6 December 2026

The [dissertation](paper/dissertation.pdf) now includes two empirical sections based on the verified D532 prefix. Coverage was 180/180 and 174/180. All 354 effective counts fell below the primary threshold. Confirmatory inference and policy selection remain unresolved. The handoff state below applies to the original protocol edition.

The review revision distinguishes when the consumer observes an event from when it releases capacity. It corrects the derivation of the proposed held-out upper bound, records the executed D532 settings and provides an offline check of the reported ratios. The proposed [confirmatory methods](handoff/PROPOSED-PROSPECTIVE-METHODS-v1.md) require adoption and verification before use.

## Overall state

**Protocol `2.0.0-pre.1` is `READY_FOR_IMPLEMENTATION` in a separate coding repository; it is not ready for pilot or confirmatory execution.** This is a major prerelease revision because the normative primary-data model, physical-stream envelope, lifecycle, join, schedule, block, and access records are incompatible with `1.x`. The registered title, RQ1--RQ3, two-object mandatory Stage A core, five Stage A packages, seven H1 contrasts, twenty H2 contrasts, scientific estimands, and strict confirmatory zero-loss rule are unchanged. The superseded `1.0.0-pre.1` hashes and the append-only amendment are preserved in `handoff/PROTOCOL_VERSION.md` and `handoff/AMENDMENTS.md`.

## Completed manuscript content

- provisional Abstract;
- Introduction and RQ1--RQ3;
- Background;
- Related Work;
- Problem Formulation with exact logical-arrival, timestamp, join, quantile, and H1--H3 definitions;
- Operational Performance Model;
- Experimental Methodology, including all pre-experiment design, correctness, reproducibility, precision, sealing, and presentation rules;
- concise methodological Conclusion that makes no empirical claim.

The paper retains the title *Prefetching and Tail Latency in Lock-Free Inter-Core Queues: Effects of Access Pattern, Placement, and Offered Load*. Stage A contains the bounded SPSC ring and linked 1P1C FIFO-plus-recycler packages; Stage B NBLFQ MPSC and Stage C robustness remain exploratory.

## Corrected implementation contract

- Every logical producer, consumer, and joined row stores `run_id`. Producer and consumer records distinguish operation invocation, queue-specific linearization, response, and consumer-action completion. A `FULL` producer record retains attempt timing but cannot carry an accepted ordinal, consumer row, or latency.
- End-to-end latency has the exact additive identity `admission + residence + post-dequeue delivery`. Producer lateness, record lookup, enqueue service, dequeue service, and consumer action are nested or overlapping diagnostics and are never added twice.
- Logical row semantics are independent of physical storage. Production envelopes reference immutable external artifacts with schema/format identity, encoding, units, endianness, compression, row/byte counts, ordering, sources, and SHA-256; inline rows are fixtures only. Symbolic hot-buffer and total-storage bounds cover `N_eff>=200000` and `Nruns=180*Rtotal` without invented sizes.
- Lifecycle and join states permit honest early and partial failure records. A valid completed Stage A run requires producer/consumer raw artifacts, passed join audit, joined data, complete counts, provenance, and machine-readable integrity evidence. Correctly reconciled full and genuine low-effective-count runs remain valid while failing independent estimability gates and never authorize replacement.
- Schedules use exact rational offered rates, explicit absolute/delta integer-tick encoding, a half-open horizon, namespace/seed derivation, overflow rule, count, and checksums. Cross-record semantic validation proves decoded order, count, horizon membership, namespace separation, and matched-treatment sharing.
- Original blocks use explicit null replacement fields. Replacements require new identity, ordinal, role-compatible seed subspace, authority, and retained lineage. The semantic validator, not array uniqueness, proves the exact 180-cell Cartesian product and whole-plot order.
- Selection is keyed by exactly six stable H3 contexts. Unseal, evaluation, H1/H2 release, replacement, and amendment records require typed authorities, states, nonempty block sets, immutable artifact IDs/hashes, namespace identity, and predecessor references; unresolved cross-record chronology and authority segregation are explicit semantic-validator duties.
- Prospective H1 and H2 precision is calculated separately, yielding `R_H1`, `R_H2`, and `R12=max(R_H1,R_H2)`. H3 training covers 270 unordered pair/context differences; validation sizing covers all 540 ordered pre-selection comparisons and later reports only the selected 54.
- A treatment-blind matrix-level no-full feasibility bound covers all planned event exposure before freeze. Strict confirmatory zero observed full outcomes remains unchanged; confirmatory outcomes cannot tune loads or trigger repetition.

## Research and handoff artifacts

- `research/CORPUS_INDEX.md`: 36 unique sources, comprising 28 readable local PDFs and eight external records;
- `resources/SHA256SUMS.txt`: verified hashes for all 28 local PDFs;
- `resources/SOURCES.tsv`: 36 well-formed seven-column provenance rows, 28 local and eight external;
- `research/EVIDENCE_MATRIX.md`: 58 evidence/design rows;
- `research/CLAIMS_LEDGER.md`: 46 scoped claims plus the unchanged H1/H2 identifier audit;
- `research/STYLE_GUIDE.md`, `PAPER_ARCHITECTURE.md`, `OPEN_QUESTIONS.md`, `REVISION_REPORT.md`, and root `REVISION_NOTES.md`;
- `EXPERIMENT_IMPLEMENTATION_SPEC.md` and `PROTOCOL_FREEZE_CHECKLIST.md`;
- `handoff/`: version/amendment lineage, decisions, data dictionary, access protocol, readiness report, and seven non-executable JSON schemas;
- `paper/references.bib`: 26 inspected and cited bibliography entries.

## Final verification

- Build: `pdflatex -interaction=nonstopmode -halt-on-error main.tex`, `bibtex main`, then two identical pdfLaTeX passes under pdfTeX 3.141592653-2.6-1.40.29 and BibTeX 0.99e (TeX Live 2026).
- PDF: `paper/main.pdf`, 27 pages, 511,984 bytes, SHA-256 `f7dccf3db2a4809c8d703d294f1407f91322cbc918cb2083b689c1c755b8d60e`.
- Log: zero errors, undefined citations/references, duplicate labels, LaTeX/package warnings, BibTeX warnings, and overfull boxes; 95 cosmetic underfull notices originate from narrow table cells.
- Bibliography: 26 BibTeX entries, 26 distinct cited keys, and 26 generated bibliography items.
- Metadata: current title, pre-experiment subject, and keywords are embedded; author is intentionally empty because no repository evidence supplies authorship.
- Visual audit: all 27 pages were rendered at 110 dpi and inspected. No clipping, overlap, unreadable table, broken formula, accidental blank page, orientation error, or glyph defect was found.
- JSON Schema: all seven files parse and pass a real Draft 2020-12 meta-schema check. Twenty-five core temporary fixtures produced 12 expected accepts and 13 expected rejects; eight additional strict access/freeze cases produced four accepts and four expected rejects. Coverage includes every schema.
- Semantic fixtures: the documented validator accepted the consistent schedule, exact original/replacement factorial blocks, valid interval equations, and retained full/low-effective-count states; it rejected the inconsistent schedule and verified count arithmetic, lineage, ordinals, and gate status.
- Corpus: all 28 local PDF checksums verify; source/provenance and unique corpus counts agree at 28 local plus eight external.
- Version/hashes: every schema ID and version constant is `2.0.0-pre.1`; current authoritative hashes are recorded in `handoff/PROTOCOL_VERSION.md`; historical `1.0.0-pre.1` hashes remain unchanged.
- Boundary: no experiment implementation, source code, script, build file, executable configuration, executable bit, generated measurement, synthetic datum, empirical Results, Discussion, empirical conclusion, or performance recommendation exists.

## Remaining blockers by phase

### Before implementation

- select exact queue artifacts, versions, licenses, and reuse/adapt/independent-implementation mode;
- select implementation language/toolchain, atomic API and memory-order mapping, source architecture, and semantic-validator architecture;
- select and version the physical raw-data format, RNG/seed derivation, permutation, consumer mixing, rolling/content checksum primitives, schedule encoding, overflow rule, and canonical serialization.

### Before pilot

- inventory an eligible target platform and establish affinity, NUMA/page placement, privileged hardware-prefetch control/readback, topology, clock, relax instruction, and counter capabilities;
- implement and pass semantic/refinement/progress, unit/property/stress/sanitizer, generated-code, address-pattern, checksum, raw-stream, and integrity gates;
- freeze physical row sizes, buffer/copy/storage capacity, treatment-blind pilot/calibration durations and repetitions, provisional capacities, placement maps, workload horizons/rates, recovery rule, and feasible `d2` candidates.

### Before confirmatory execution

- freeze the application-derived `delta_star`, environmental limits, calibrated capacities/rates/`d2`, schedule horizons, matrix zero-loss estimator/confidence/`pi_matrix`/global reduction rule, and counter encodings;
- freeze `R_H1`, `R_H2`, `R12`, `Rtrain`, `Rval`, `Rtotal`, `B_boot`, all seeds, immutable roles, stand-hours, replacement budget/stop rule, and named validation/replacement authorities;
- seal the complete protocol record before confirmatory outcomes or held-out validation become accessible.

### Before submission

- supply authorship/affiliation, acknowledgements/conflicts/funding where applicable, venue/template/anonymity/accessibility requirements, and production limits;
- decide whether to retrieve additional literature for intentionally unverified or abstract-only records;
- write empirical Results, Discussion, and a result-bearing Conclusion only after validated measurements and the frozen analysis have been completed.

The authoritative detailed blockers are `research/OPEN_QUESTIONS.md` and `PROTOCOL_FREEZE_CHECKLIST.md`.

## Explicit boundary confirmation

No experiment was implemented or run. No C++, Python, shell script, pseudocode, benchmark, analysis, plotting, hardware-control, build-system, or executable configuration was added. No synthetic or empirical result, Results or Discussion section, final empirical Conclusion, or performance recommendation was generated.
