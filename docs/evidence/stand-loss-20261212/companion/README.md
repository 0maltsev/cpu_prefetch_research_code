# Companion evidence recovered on 12 December 2026

The paper repository supplied 31 distinct files (908,176 bytes). The principal recovery is the exact English dissertation examined by the 6 December audit, together with its source and the authors’ contemporary interpretation. Its 28-page PDF is 544,382 bytes and has SHA-256 `b560ffd91aa0801c1d8917ecef098597fcbe7979404c18782a56d52cfe76a229`, matching the original audit manifest. The revised PDF has a different hash and is available in the supplement. [Reviewed dissertation](reviewed/paper/dissertation.pdf) · [Audit manifest](../../../../Audit%20Results/20261206-210813/manifest.md)

## Reading the editions

| Directory | Paper commit | Evidence |
|---|---|---|
| `protocol/` | `be919bb48455617377052ce20c0ae77e6e606d2b` | Pre-experiment claim and evidence maps, unresolved questions, revision analysis, the authors’ synthesis of 36 literature records and its source register. |
| `reviewed/` | `c355a619f6de587397ac23122a797518862a8a98` | First D532 results and discussion, original dissertation PDF, TeX and bibliography, contemporary evidence index and ledgers. The protocol and dissertation share several source files at this revision. |
| `revised/` | `9820efa0c65b3bd27eb41caab3cea24530d9f035` | Updated comparison with prior queue studies, revised claim limits, unresolved questions and cumulative revision and readiness records. The supplement supplies the revised dissertation, review response and D532 evidence index. |

The initial D532 edition reported 78 reversals of direction across 183 comparisons available in both temporal blocks. It distinguished the largest p99.9 at zero-loss ordinal 314 from the loss-bearing ordinal 353. All 354 captured runs fell below the primary effective-count threshold of 200,000. The later edition added a common-support placement comparison, distinguished observed handoff from capacity release and corrected the proposed one-sided bootstrap construction. These editions interpret the same exploratory prefix on one machine. The six remaining scheduled rows were uncollected. [First results](reviewed/paper/sections/07_exploratory_results.tex) · [Revised claim ledger](revised/research/CLAIMS_LEDGER.md) · [Revised supplement](../../../../Audit%20Results/20261206-dissertation-revision/D532-review-supplement.zip)

The released observations CSV contains per-capture summaries. The ratio CSV, clock report and receipt match tracked files under `docs/evidence/stage18/D532-RETAINED-20261206-01/article/` byte for byte. The reviewed figure is already tracked there as `latency-by-capture.pdf`; its historical TeX path is `paper/figures/d532-latency.pdf`. No additional producer or consumer event streams were identified in the companion sources. Statements about stand retention or readiness in the historical files describe their authors’ knowledge at the time. This recovery provides no independent event-level verification or confirmatory inference.

## Provenance and deduplication

The source of every preserved file is the local repository `/home/omaltsev/research/cpu_prefetch_research_paper`. All three locally referenced commits were inspected. The provenance table gives the exact commit, original path, Git blob ID, byte count and SHA-256 for each selected source path at each revision where it occurs. Preserved files contain the original blob bytes, including historical relative links. The table maps shared text to a single copy. For earlier cumulative status, readiness and revision notes it points to the revised record containing the earlier text. [Provenance table](provenance.tsv)

Content comparison used SHA-256 over file bytes, including uncompressed ZIP members. The baseline consisted of the following local inputs.

- Code checkout `cef33870a711debc9fa5ed465a3d31d21eb18835` and supplied `/tmp/prefetch-preserve-tracked.tsv` with 11,508 entries and SHA-256 `a5082620861b9de3955c2097b92885f543a41690d870dec02a6a3bc7f36faeb9`.
- All 56 files under the code checkout’s `Audit Results/`. The digest of the UTF-8 inventory, sorted by path, with each record encoded as SHA-256, tab, code-relative path and LF, is `8aea541f9e025a9ef517c5d4d3d5468cf49cd1bd042e710ff8d093467196bef2`.
- All 22 members of `Audit Results/20261206-dissertation-revision/D532-review-supplement.zip` (archive SHA-256 `00f6d7e2d2616c62c9d2e11e42fe7b0b29e3c8001fd757ad9726b674cb9b8b4b`). The 21 content members matched the internal checksum list. The member inventory includes the checksum list itself and identifies byte matches in the tracked index. [Supplement members](supplement-members.tsv)

In the provenance table, a preserved location is relative to this directory. A tracked or audit location is relative to the code root. An exclamation mark separates an archive path from a member. For example, the reviewed source can be read with its original figure by following the tracked location in its provenance row.

## Search coverage

The companion search covered the sibling worktrees under `/home/omaltsev/research`, project-named archives, and the paper repository’s reachable revision history. In `phd_research_multirepo` at `f9937ca582476de135d074b3ffeb492e9f5df166`, the inventory included `artifacts/`, `reports/`, `research/`, `papers/` and `repos/`. Candidate checks used archive and file names, project and session identifiers, queue and measurement terms, research text and structured data, and relevant Git history. Matches to the code project referred to its planning format. The FIFO prefetch counterexample modeled shared-backend state preparation for a different workload. Neither yielded measurements or analyses of this queue experiment.

The other sibling projects were `dsl_research_code` and `numa_pci_research_code`. No additional project-specific archive was identified there. This was a targeted companion search. It did not forensically examine opaque build caches, private stores or unreachable Git objects. Code-repository deployment bundles and software packages were outside the companion payload. Literature PDFs, editorial instructions and administrative navigation were excluded. All retrieval and comparison used local reads.
