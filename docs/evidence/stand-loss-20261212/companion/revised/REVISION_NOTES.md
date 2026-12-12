# Revision Notes

## Dissertation continuation, 6 December 2026

Added a separate dissertation entry point with an empirical abstract, a revised introduction, two results tables, a capture-level figure, and a discussion of loss, clock uncertainty, tail precision and placement. The original protocol PDF keeps its recorded identity. [Verification and source records](research/D532_DISSERTATION_EVIDENCE.md).

The peer-review revision adds the executed hardware and load settings, corrects the interpretation of queue timing and the proposed one-sided bootstrap, and compares reversal magnitudes with the research margin. The companion archive includes the data, source and checks needed to reproduce the published summaries offline. Dissertation-specific copies of the shared chapters and bibliography preserve the historical protocol edition. [Evidence index](research/D532_DISSERTATION_EVIDENCE.md) · [Prospective proposal](handoff/PROPOSED-PROSPECTIVE-METHODS-v1.md).

## Pre-edit inspection record

- Repository instruction found and read: `AGENT.md` (623 lines). No `AGENTS.md` exists.
- Current entry point: `paper/main.tex`; included manuscript sections: `paper/sections/01_introduction.tex` through `06_methodology.tex`; bibliography: `paper/references.bib`; normal build: pdfLaTeX, BibTeX, then repeated pdfLaTeX.
- No file named `main(5).pdf` exists in the repository. The sole current manuscript PDF is `paper/main.pdf`, built from the inspected source, and is treated as the reviewed version.
- The 28 readable PDFs under `resources/papers/` and their existing 36-record corpus index were inspected through `research/CORPUS_INDEX.md`; this revision adds no literature claim or citation.
- Baseline build on 2026-08-16: successful, 20 pages, 93 table-cell `Underfull \hbox` notices, no `Overfull \hbox`, LaTeX/BibTeX error, undefined citation/reference, or duplicate-label warning.

## Requirement-to-source checklist prepared before manuscript edits

| Prompt requirement | Planned manuscript locations | Planned documentation/artifacts | Pre-edit status |
|---|---|---|---|
| 1. Inspect before editing | Entire repository and baseline build | This file | Baseline complete |
| 2. Queue-full outcomes | Problem 4.1 and hypotheses; Method 6.4--6.9; presentation/threats | Experiment specification; claims/evidence/open questions; freeze checklist | Planned |
| 3. Safe event-record ownership | Abstract; Background ordering; Problem 4.1--4.2; Method 6.2, 6.5, 6.9 | Experiment specification; claims/evidence; freeze checklist | Planned: choose immutable Stage A records |
| 4. Exact H3 algorithm | Problem H3; Method H3 training/validation | Experiment specification; claims/evidence; freeze checklist | Planned |
| 5. Exact quantile estimator | Problem latency variables; Method statistical protocol and figures | Experiment specification; claims/evidence; freeze checklist | Planned |
| 6. Bootstrap procedure | Method statistical protocol and H3 | Experiment specification; claims/evidence; freeze checklist | Planned |
| 7. Working-set claim | Abstract; RQ1/contributions; Problem treatments; Method topology/working set; threats | Experiment specification; claims/evidence | Planned |
| 8. Practical bound status | Abstract/Introduction; Problem hypotheses; Method repetitions/H3 | Experiment specification; open questions; claims; freeze checklist; status | Blocked: no engineering decision found |
| 9. Concise conclusion | New final manuscript section before references | Architecture/status notes | Planned |
| 10. Editorial and metadata | PDF metadata; cross-references; notation; terminology; bibliography rendering | Open questions/status | Planned |
| 11. Protocol documentation | No publication section required | `PROTOCOL_FREEZE_CHECKLIST.md`; this file | Planned |
| 12. Compile and verify | Entire manuscript | Build artifacts; status; final verification record here | Planned |

## Final requirement resolution

| Requirement | Final location(s) | Resolution | Remaining blocker |
|---|---|---|---|
| 1. Inspect before editing | Repository, `AGENT.md`, `resources/`, `research/CORPUS_INDEX.md`, baseline PDF/build | Complete. No `main(5).pdf` was present; `paper/main.pdf` was the reviewed manuscript. | None |
| 2. Queue-full outcomes | Abstract; Introduction; Problem 4.1, 4.4; Method 6.4--6.10; experiment spec; claims/evidence | Full is a retained, reported drop outcome and never an automatic exclusion or repeat reason. The distinct strict zero-loss gate blocks dependent confirmation without deleting the run. | Final capacities and loads must make the frozen regime feasible. |
| 3. Safe event-record ownership | Abstract; Background 2.3; Problem 4.1--4.2; Method 6.2, 6.5, 6.9; experiment spec | Stage A records are preinitialized and immutable; the producer publishes pointers only, the consumer reads only, and checksum/index-stream audits gate correctness. Mutable lifecycle work is Stage C. | Later implementation must prove language-memory-model mappings. |
| 4. Exact H3 algorithm | Problem H3; Method 6.8; experiment spec; freeze checklist | Fixed ten-candidate package-first order, exact tie break, run-level log-p99.9 training mean, disjoint namespaces, missing-cell rule, paired held-out differences, and one-sided max-T gate are specified. | `delta_star`, `B_boot`, seed, `Rtrain`, `Rval`, and stand budget remain unfrozen. |
| 5. Exact quantile estimator | Problem 4.2; Method 6.7; experiment spec | Non-interpolated inverse empirical CDF `X_(ceil(p*N_r))`; ties retained; pre-horizon accepted events completing in drain included; drops have no latency; no event pooling across runs. | Measurement horizon and effective-tail gates remain pilot-dependent. |
| 6. Bootstrap procedure | Method 6.7--6.8; experiment spec | Separate standardized complete-temporal-block max-T families preserve whole plots, all cells, paired seeds, and split-plot structure. Event moving blocks are diagnostic only and not nested in primary inference. | Freeze `B_boot` and RNG seed. |
| 7. Working-set claim | Abstract; RQ1; Problem 4.1, 4.3; Method 6.3 and threats; experiment spec | Common logical capacity and matched residency class are required; package footprints may differ and byte-for-byte equality is expressly disclaimed. | Final capacities and residency maps are platform-dependent. |
| 8. Practical bound status | Abstract; Introduction; Problem 4.4; Method 6.4, 6.7--6.8; open questions; checklist | `log(1.05)` is sensitivity-only; confirmatory execution is blocked until a treatment-blind engineering record freezes `delta_star`. | Application latency budget and authorized decision makers are absent. |
| 9. Concise conclusion | `paper/sections/07_conclusion.tex` | Methodological Conclusion added before references; it states scope, limitations, freeze conditions, and the absence of empirical claims. | Empirical/final Conclusion remains result-dependent. |
| 10. Editorial and metadata | `paper/main.tex`; all manuscript sections; compiled PDF | Terminology and cross-references audited; title, subject, and keywords embedded; empty author retained because no author data exist. | Author/affiliation and venue metadata remain unresolved. |
| 11. Protocol documentation | `PROTOCOL_FREEZE_CHECKLIST.md`; `EXPERIMENT_IMPLEMENTATION_SPEC.md`; research ledgers; this file | Checklist and handoff now expose every fixed, blocked, and pilot-dependent decision without executable content. | See checklist/open questions. |
| 12. Compile and verify | `paper/main.pdf`; `paper/main.log`; `STATUS.md` | Clean 23-page build; 26/26 bibliography entries/items; no errors, undefined citations/references, duplicate labels, or overfull boxes; all pages visually inspected. | 94 cosmetic underfull table-cell notices only. |

## Final verification record

- Final build date: 2026-08-16.
- Build sequence: pdfLaTeX, BibTeX, pdfLaTeX, pdfLaTeX; additional final LaTeX passes after layout fixes.
- Final PDF: 23 pages, 484,535 bytes; SHA-256 `604f1b4f107df5fbf9e9d947f4db4c09777233b74d535dc86e57b60749611fb8`.
- Log: zero errors, undefined citations/references, duplicate-label warnings, LaTeX warnings, and overfull boxes; 94 cosmetic underfull notices from narrow table cells.
- Render: all 23 pages rasterized and inspected at 110 dpi; no clipping, overflow, accidental blank page, unreadable table, broken formula, or ordering defect.
- PDF text and metadata: exact protocol semantics and the no-results boundary are present; title, subject, and keywords are embedded; author is empty by design pending repository metadata.
- Literature: 36 sources indexed; 26 inspected bibliography entries cited. No citation or literature claim was added in this focused revision.
- Boundary: no experiment implementation, code, executable configuration, pseudocode, data, empirical result, Discussion, or performance recommendation was produced.

## Implementation-handoff revision: pre-edit record (2026-08-17)

### Baseline

- The root instruction file is currently `AGENTS.md` (623 lines); no `AGENT.md` exists. Its title, three-object mandatory core, and RQ1--RQ6 are stale relative to the manuscript.
- All project Markdown, every file under `research/`, `resources/README.md`, all LaTeX/BibTeX sources, and the current compiled paper were inspected before substantive editing.
- Baseline build sequence `pdfLaTeX -> BibTeX -> pdfLaTeX -> pdfLaTeX` succeeded: 23 pages, 484,535 bytes, 26 bibliography entries and 26 generated items, no errors, undefined citations/references, duplicate labels, LaTeX warnings, or overfull boxes; 94 cosmetic underfull table-cell notices.
- Baseline PDF SHA-256: `be6f0772a42fa6dd2e42233d67a3991fef8bb900f7fa23c4f88e6a27a884d465`.
- Metadata contained the current title, subject, keywords, and an intentionally empty author. All 23 baseline pages were rendered at 90 dpi and inspected; no clipping, overlap, accidental blank page, broken glyph, or unreadable table was found.

### Requirement-to-file checklist prepared before substantive edits

| Requirement | Manuscript/specification targets | Repository/handoff targets | Pre-edit finding |
|---|---|---|---|
| 1. Inspect and baseline | all sources and current PDF | this record | complete |
| 2. Authoritative instructions | none | `AGENTS.md`; optional `AGENT.md` deprecation notice | stale instructions confirmed |
| 3. Common block ownership and access chronology | Introduction; Problem H3; Method 6.4, 6.7--6.9 | experiment spec; freeze checklist; open questions; schemas; access protocol | `Rtotal=max(...)` conflicts with separate H1/H2 namespace |
| 4. Warm-up/reset/start | Background timing; Problem timing; Method run controls/correctness | experiment spec; checklist; data dictionary; run schema | transition and logical origin underspecified |
| 5. Genuine low `N_eff` | hypotheses; Method statistical/correctness/validity | experiment spec; checklist; failure schema | spec currently calls it invalid and replaces it |
| 6. Exact Stage A hot path | Abstract if needed; Background; Problem latency; Method object/run controls | experiment spec; checklist; decisions; data dictionary | consumer action, waits, and termination are vague |
| 7. Ordered raw observations | Method timing/storage | experiment spec; checklist; raw-observation schema | histogram is currently allowed as primary storage |
| 8. Producer/consumer join | Problem counts/timing; Method object/correctness gates | experiment spec; data dictionary; raw/run schemas | repeating record index is not an adequate join key by itself |
| 9. Complete-block replacement | Method block design/correctness | experiment spec; checklist; block/failure schemas | replacement authority and block-level semantics absent |
| 10. Calibration contracts | Method prefetch/load calibration | experiment spec; checklist; decisions | service-rate and `d2` contracts need exact non-numeric rules |
| 11. Handoff artifacts/schemas | no publication expansion required | `handoff/` documents and seven schemas | absent |
| 12. Missing freeze items | Method where scientifically relevant | freeze checklist; implementation decisions | required fields absent |
| 13. Queue provenance | Method correctness/provenance | experiment spec; implementation decisions; schemas | license/artifact/adaptation record incomplete |
| 14. Corpus provenance | no citation change planned | `resources/SHA256SUMS.txt`; `resources/SOURCES.tsv`; README/index consistency | README references missing files |
| 15. Packaging | none | root `README.md`; `.gitignore`; remove metadata files | root README/gitignore absent; `.DS_Store` present |
| 16. Synchronize artifacts | Abstract; Introduction; Problem; Model if needed; Method; Conclusion | all normative/research/handoff records | stale histogram, replacement, namespace, warm-up, and action wording present |
| 17. Verification | entire LaTeX project | JSON syntax, checksums, text audits, final hashes | pending after edits |
| 18. Readiness verdict | methodological Conclusion if needed | `handoff/HANDOFF_READINESS_REPORT.md` | absent; target is implementation-ready, not execution-ready |

No platform-, pilot-, budget-, engineering-, or author-dependent value will be marked frozen without evidence.

## Implementation-handoff revision: final closeout (2026-08-17)

- Authoritative instructions are now `AGENTS.md`; `AGENT.md` is a deprecation pointer only.
- Protocol version: `1.0.0-pre.1`.
- Final build sequence: pdfLaTeX, BibTeX, pdfLaTeX, pdfLaTeX.
- Final PDF: 25 pages, 500,182 bytes; SHA-256 `461f7dba9ad34254dd3e82aba7cd1ca36ac712b5a9fcb6f8af13441143983983`.
- Citation audit: 26 BibTeX entries and 26 generated bibliography items; no undefined citation/reference, duplicate-label warning, LaTeX/BibTeX error, or overfull box. The 95 underfull notices are cosmetic table-cell spacing only.
- Visual audit: every page was rendered at 110 dpi and inspected; no clipping, overlap, blank-page, orientation, table-legibility, formula, or glyph defect was found.
- Schema audit: all seven Draft 2020-12 JSON schemas parse with `jq`; protocol-version constants agree.
- Corpus audit: all 28 local PDF hashes verify; `SOURCES.tsv` contains 36 well-formed provenance records, of which 28 correspond to local PDFs and eight to external records.
- Repository-boundary audit: no experiment source code, script, build file, executable bit, generated data, empirical Results, or Discussion was found or created. The exact `.DS_Store` metadata file was removed.
- Readiness verdict: `READY_FOR_IMPLEMENTATION` in a separate coding repository; not ready for pilot or confirmatory execution.

Authoritative artifact hashes are recorded in `handoff/PROTOCOL_VERSION.md`; phase-specific blockers are recorded in `STATUS.md`, `research/OPEN_QUESTIONS.md`, and `PROTOCOL_FREEZE_CHECKLIST.md`.

## Final pre-implementation correction pass: baseline (2026-08-17)

- Governing `AGENTS.md`, both normative documents, all handoff documents and schemas, the required research records, every LaTeX source, and the BibTeX database were read before substantive editing. The complete repository structure was inventoried.
- Incoming protocol version: `1.0.0-pre.1`. Its preserved authoritative hashes are PDF `461f7dba9ad34254dd3e82aba7cd1ca36ac712b5a9fcb6f8af13441143983983`, specification `6c1f2a959736a693599193ed2433b2d143ade7cd5aacb34e3061e202bf9ebea4`, checklist `8cd9488787669d3f05b00588d67d3381889ed7f227c6692550bcb7b7173d1513`, and instructions `8866ea62e33c7b7f4eb80d1a9f40525b355e90a4e36254abf327b61e271f0f7a`.
- Fresh baseline build sequence `pdfLaTeX -> BibTeX -> pdfLaTeX -> pdfLaTeX` succeeded: 25 pages, 500,182 bytes, 26 bibliography entries and 26 generated items, zero LaTeX/BibTeX errors, undefined citations/references, duplicate-label warnings, package warnings, or overfull boxes, and 95 cosmetic underfull table-cell notices.
- The fresh baseline PDF SHA-256 is `c224b92c927558f75be9a3d9ebd24cbe718972ce0c63cc754b063731cf486177`. It differs from the preserved authoritative PDF hash because a fresh LaTeX build is not byte-reproducible under the current toolchain; no scientific source changed before this baseline.
- PDF metadata retains the current title, subject, keywords, and intentionally empty author. All seven existing schemas parse as JSON. No Draft 2020-12 validator was present on the initial executable path; final validation therefore requires a temporary validator outside the repository or must be reported blocked.
- Version decision before correction: **`2.0.0-pre.1`**. The producer/consumer timestamp obligations, joined-row model, raw-stream envelope, and run lifecycle change existing required records incompatibly. Under the repository rule, this is a `MAJOR` primary-data-model revision, not a prerelease patch or additive minor revision.

### Pre-edit requirement-to-file correction matrix

| Defect / requirement | Normative and manuscript targets | Handoff/schema targets | Research/status targets | Pre-edit finding |
|---|---|---|---|---|
| Exact producer/consumer timestamps and equations | specification Sections 3, 5, 8; Problem; Methodology; Model notation | data dictionary; raw schema | claims/evidence | Producer `FULL` attempt completion, handling, lookup, invocation, and consumer invocation are unrepresentable; derived intervals are incomplete. |
| Row identity and integrity placement | specification Sections 2, 8, 12; paper timing/storage | data dictionary; raw/run schemas | decisions/checklist | `run_id` is present only at envelope level while prose says rows contain it; rolling/content/index/delta checksum relationship is not machine-readable. |
| Logical rows versus physical storage | specification Sections 8 and 12; Methodology | raw envelope/schema; data dictionary | open questions/checklist | Production data are forced into one inline JSON `rows` array and no symbolic buffer/storage budget is specified. |
| Run lifecycle and partial failure | specification Sections 2, 10, 11 | run/failure schemas | decisions/checklist | Every Stage A manifest requires raw and join artifacts even for pre-run or early measurement failure. |
| Complete schedule semantics | specification Sections 5 and 12; Problem/Methodology | schedule/run schemas; dictionary | checklist/open questions | Arrival family, horizon, half-open boundary, exact rate, byte artifact, and several semantic invariants are absent or weak. |
| Replacement conditional | specification Section 10.8 | block-plan schema; dictionary | checklist | `if` lacks `required`, so absent `replaces_block_id` activates the replacement branch. |
| Sealing/access enforcement | specification Section 10.6 | freeze schema; access protocol | checklist/open questions | Six contexts can duplicate; selection/unseal hashes, authority roles, transitions, and nonempty affected blocks are not fully enforced. |
| Prospective H3 precision | specification Sections 4.4, 10.6; Problem H3; Methodology H3 | access/checklist/decisions | claims/evidence/open questions | `Rval` uses the 54 post-selection comparisons even though sizing precedes selection. |
| Separate H1/H2 precision | specification Sections 4.4, 10.2; Methodology | checklist/decisions | claims/evidence/open questions | One ambiguous 27-contrast covariance produces `R12`; separate 7- and 20-member families are required. |
| Matrix-level zero-loss feasibility | specification Sections 5.2--5.3; Problem/Methodology | checklist; freeze/decision records | claims/evidence/open questions | Per-cell probing lacks a prospective simultaneous whole-matrix completion-probability gate. |
| Version lineage | all protocol-bearing prose | version/amendment record; every schema `$id`/constant | status/revision/readiness | Incompatible changes cannot overwrite `1.0.0-pre.1`; prior hashes must remain preserved. |
| Real schema validation | none | all seven schemas | readiness/status/revision notes | `jq empty` is only syntax validation; positive/negative Draft 2020-12 and documented semantic checks remain to be proved. |
| Final synchronization and verification | all affected LaTeX | all affected handoff documents | README/status/ledgers/report | Fresh build, render, checksum, stale-language, boundary, and version audits are required after correction. |

No platform value, physical encoding, queue artifact/license, deterministic primitive, calibration result, practical bound, count, seed, budget, authority identity, measurement, or empirical result will be invented during this correction.

## Final pre-implementation correction pass: closeout (2026-08-17)

### Defect disposition

| Defect | Exact resolution | Verification |
|---|---|---|
| Incomplete raw observations | Added handling, lookup, enqueue/dequeue invocation, queue-specific linearization, response, action completion, per-row `run_id`, source ordinals, and every required derived interval; `FULL` forbids accepted-only identity. | Accepted complete joined fixture; rejected FULL-with-ordinal fixture; semantic equations pass. |
| Overlapping latency algebra | Defined admission `p-a`, residence `q-p`, delivery `f-q`, and `L=f-a`; explicitly classified operation services and action time as nested diagnostics. | Integer-tick ordering and all derived identities pass the semantic fixture. |
| Monolithic inline storage | Replaced mandatory inline rows with stream-kind logical definitions plus an external immutable artifact envelope; inline data are test-only; added external decoding/logical validation and symbolic hot/total storage bounds. | Draft schema passes; external format and numerical budget remain correctly blocked. |
| Impossible early-failure manifests | Added lifecycle and independent join states with conditional raw/join/integrity obligations; early and partial failures retain only existing artifacts. | Pre-run invalid fixture passes without raw data; missing producer, consumer, join, or integrity evidence rejects valid completion. |
| Weak integrity placement | Added machine-readable phase evidence for rolling, pre/post content, ordered-index, and address-delta checksums with algorithm IDs and versions. | Missing integrity evidence rejects valid completed Stage A fixture. |
| Inexact schedule | Added kind/family, namespace derivation, exact rational rate, integer encoding/origin/horizon, half-open inclusion, overflow rule, count, and checksums. | Consistent schedule passes; inconsistent count/nonmonotone schedule is rejected by the semantic-validator predicate. |
| Replacement conditional bug | Original plans now require explicit null linkage/authorization/lineage; replacements require nonempty linkage/authorization and lineage. Exact factorial completeness is a semantic, not `uniqueItems`, obligation. | Original and authorized replacement pass; missing authorization fails; both exact 180-cell factorial fixtures pass semantic validation. |
| Weak sealing records | Keyed selection by the exact six contexts; required training hashes/rule/checksum; made unseal, evaluation, release, replacement, and amendment evidence/state/authority conditionals strict; added validation namespace and unseal predecessor hash. | Missing/extra context, missing hash, empty block, wrong predecessor, and missing predecessor-hash negatives fail; corresponding positives pass. |
| Outcome-dependent H3 sizing | Froze 270 training pair/context precision elements and the complete 540 ordered pre-selection validation family; only 54 selected comparisons are reported later. | Paper, specification, checklist, access protocol, ledgers, and schemas synchronized; no outcome-based resizing remains. |
| Ambiguous H1/H2 sizing | Defined separate seven- and twenty-member max-T calculations and `R12=max(R_H1,R_H2)`; retained every contrast definition. | Repository audit finds the combined 27-member family only in explicit prohibition or historical pre-edit findings. |
| Per-cell zero-loss anecdotes | Added simultaneous per-cell upper bounds, planned exposure, a conservative union-bound matrix probability, and pre-frozen confidence/estimator/`pi_matrix`/global reduction rule. | Strict zero-loss confirmation and no-repeat rules remain unchanged repository-wide. |
| Silent version overwrite | Classified the incompatible primary-data revision as `2.0.0-pre.1`, preserved all `1.0.0-pre.1` hashes, added an append-only amendment, updated every schema ID/constant, and recorded new hashes. | No current protocol-bearing artifact uses `1.x`; remaining occurrences are explicit historical lineage or baseline audit text. |

### Schema conformance

- A temporary installation of `jsonschema` 4.25.1 outside the repository selected the Draft 2020-12 validator; no dependency or validator source was added to the repository.
- All seven schemas pass `validator_for(schema).check_schema(schema)`.
- The 25 core fixture expectations pass: 12 positive accepts and 13 required negative rejects, with instance coverage for all seven schemas.
- Eight additional strict freeze/access expectations pass: valid H3 evaluation, H1/H2 release, replacement authorization, and amendment records are accepted; missing unseal reference, wrong predecessor state, empty replacement block list, and missing prior amendment hashes are rejected.
- Semantic checks pass for schedule order/count/horizon, original and replacement 180-cell factorial completeness, explicit original-null convention, replacement identity/ordinal/role/subspace lineage, joined timestamp equations, count reconciliation, valid FULL with zero-loss failure, and valid low effective count with effective-tail failure. The deliberately inconsistent schedule is rejected.

### Final document and repository verification

- Final build sequence: pdfLaTeX, BibTeX, pdfLaTeX, pdfLaTeX using pdfTeX 3.141592653-2.6-1.40.29 and BibTeX 0.99e.
- Final PDF: 27 pages, 511,984 bytes; SHA-256 `f7dccf3db2a4809c8d703d294f1407f91322cbc918cb2083b689c1c755b8d60e`.
- Log: zero errors, undefined citations/references, duplicate labels, LaTeX/package warnings, BibTeX warnings, and overfull boxes; 95 cosmetic underfull table-cell notices.
- Bibliography: 26 entries, 26 distinct cited keys, and 26 generated items.
- Metadata: current title, subject, and keywords; intentionally empty author.
- Visual audit: all 27 pages rendered at 110 dpi and inspected; no clipping, overlap, accidental blank page, orientation defect, unreadable table, broken formula, or glyph defect.
- Corpus: all 28 local SHA-256 checks pass; `SOURCES.tsv` has 36 valid seven-column rows (28 local, eight external), matching 36 unique corpus IDs.
- Research records: 58 evidence/design rows and 46 scoped claim rows.
- Boundary/packaging: no experiment implementation, executable file or bit, script, build file, generated measurement, synthetic result, empirical Results, Discussion, performance recommendation, `.DS_Store`, `__MACOSX`, or AppleDouble artifact exists.

### Authoritative `2.0.0-pre.1` hashes

- `paper/main.pdf`: `f7dccf3db2a4809c8d703d294f1407f91322cbc918cb2083b689c1c755b8d60e`;
- `EXPERIMENT_IMPLEMENTATION_SPEC.md`: `3795f53cfd0b06d94c2fdafa90e71372fc4f0eccd09d084382668f74f2b715ca`;
- `PROTOCOL_FREEZE_CHECKLIST.md`: `6eaa7eda33771ffa721439ee0b3273cf7cb2dabe3c5d4f46da8dec283e672867`;
- `AGENTS.md`: `6e6aac3ead33a604d515d583c018d7a6e74e5b68892ff221d0d48abce86efb8b`.

Final verdict: `READY_FOR_IMPLEMENTATION` in a separate repository; still blocked before pilot and confirmatory execution for the explicitly open implementation, platform, calibration, application, budget, authority, and submission inputs.
