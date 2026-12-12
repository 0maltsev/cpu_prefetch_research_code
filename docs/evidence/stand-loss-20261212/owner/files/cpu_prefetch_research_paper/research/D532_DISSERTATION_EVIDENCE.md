# D532 dissertation evidence

The 6 December 2026 dissertation edition reports the separately approved exploratory study on platform CPU-PREFETCH-V5. The original paper describes the earlier protocol handoff. Session `STAGE18-DEMO360-D532-20261205-01` supplied 354 observations and six explicit uncollected rows. The final custody receipt records `DEMO_STOPPED_PREFIX_VERIFIED`.

For an offline check, extract the co-distributed `D532-review-supplement.zip` and run `python3 verify.py`. The archive contains the per-capture observations, exact joined ratios, clock summary, custody receipt, revised figure source, dissertation sources and rendered PDF. It includes a SHA-256 inventory and an exact-distribution check of the prospective H3 upper-bound example. The report-level reconstruction requires only the Python standard library. The links below point directly to the pinned implementation checkout. The underlying records are pinned to the [implementation release](https://github.com/0maltsev/cpu_prefetch_research_code/tree/cef33870a711debc9fa5ed465a3d31d21eb18835/docs/evidence/stage18/D532-RETAINED-20261206-01/article).

The paper base is [c355a619](https://github.com/0maltsev/cpu_prefetch_research_paper/tree/c355a619f6de587397ac23122a797518862a8a98). Its dissertation was the input to peer review. The SHA-256 manifest in the supplement identifies the revised source files and PDF individually. The archived figure below is the original release. The revised plot draws the loss marker above the hatching for the six uncollected rows.

| Publication evidence | SHA-256 |
|---|---|
| [observations.csv](https://github.com/0maltsev/cpu_prefetch_research_code/blob/cef33870a711debc9fa5ed465a3d31d21eb18835/docs/evidence/stage18/D532-RETAINED-20261206-01/article/observations.csv) | `23a1a55aa67918c124c85f023a722d73a02dce02d88d9d7b8d3f12953ec911c8` |
| [within-block-ratios.csv](https://github.com/0maltsev/cpu_prefetch_research_code/blob/cef33870a711debc9fa5ed465a3d31d21eb18835/docs/evidence/stage18/D532-RETAINED-20261206-01/article/within-block-ratios.csv) | `9f098761bc7ee18ffc9aca18538eea71afeb61d23971b40c46d9d3b64ae89e02` |
| [clock-qualification.json](https://github.com/0maltsev/cpu_prefetch_research_code/blob/cef33870a711debc9fa5ed465a3d31d21eb18835/docs/evidence/stage18/D532-RETAINED-20261206-01/article/clock-qualification.json) | `d3cccb8f0f814f85b00e6fe5cbb5519c729de7c1bca803b83c965930c2e00d1d` |
| [receipt.json](https://github.com/0maltsev/cpu_prefetch_research_code/blob/cef33870a711debc9fa5ed465a3d31d21eb18835/docs/evidence/stage18/D532-RETAINED-20261206-01/article/receipt.json) | `0b0e15460a6f9f6cdd8719f2cfdde51e3b3a1f45b763dd24f724302d2a33aa64` |
| [latency-by-capture.pdf](https://github.com/0maltsev/cpu_prefetch_research_code/blob/cef33870a711debc9fa5ed465a3d31d21eb18835/docs/evidence/stage18/D532-RETAINED-20261206-01/article/latency-by-capture.pdf) | `f722f730f6d5dc5e1880a158eff73fa297cef7462a41c49ecc53f9916e3825ee` |

For the placement comparison in §7.3, select the hardware comparison rows and join their numerator ordinals to the observation table. Within each placement and temporal block, take the median of the available exact p99.9 ratios. Near and far each contribute 45 pairs in block 1 and 42 in block 2. Source ordinals 11 and 314 identify the repeated zero-loss setting with the large latency excursion. Ordinal 353 identifies the retained loss-bearing run.

The [D532 amendment](https://github.com/0maltsev/cpu_prefetch_research_code/blob/cef33870a711debc9fa5ed465a3d31d21eb18835/docs/protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-EXPLORATORY-DEMO-v8-D532.md) identifies the design and clock policy. The [stand inventory](https://github.com/0maltsev/cpu_prefetch_research_code/blob/cef33870a711debc9fa5ed465a3d31d21eb18835/docs/evidence/stage18/DEMO-REQUESTS-D495-20261202-01/stand-planning-observation.json) records the CPU model. Clock qualification outcomes come from the final clock record in the table above. The raw archives remain on the stand.

The initial dissertation PDF was built from `paper/dissertation.tex` with pdfLaTeX, BibTeX and two further pdfLaTeX passes. All 26 bibliography entries resolved. The final build produced 28 pages with no undefined references, duplicate labels or overfull boxes. The shared protocol tables retain some underfull-box notices. The pages were rendered for visual inspection.

## Executed components and verification scope

| Role | Git revision from the deployment record |
|---|---|
| Operator | `953d6eaa478c1c249093c85c133719fb1a09b8e4` |
| Runner | `a466e07cadcb6d97fff33632ff6d464d3aef08db` |
| Worker | `e203ea50b2b475f831911168fbb108dedf3e3bc5` |
| Clock | `5f7b1e85ad48479f8b148b472c5920dda9db7e52` |

Across the two blocks, 381 of 396 scheduled within-block pairs have both observations. The remaining 15 have empty ratio fields. The verifier checks each available pair at p50, p99 and p99.9, recomputes the four p99.9 contrast summaries, and follows the missing rows through the denominators. The checks start from the released per-capture quantities. Auditing the original quantile ranks and autocorrelation estimates event by event requires the retained raw archives.

The revised dissertation has 31 pages and 27 resolved bibliography entries. The original paper and the D532 submission remain identified above. [Response to the review and final checks](D532_REVIEW_RESPONSE.md).
