# D532 dissertation evidence

The 6 December 2026 dissertation edition reports the separately approved exploratory study on platform CPU-PREFETCH-V5. The original paper describes the earlier protocol handoff. Session `STAGE18-DEMO360-D532-20261205-01` supplied 354 observations and six explicit uncollected rows. The final custody receipt records `DEMO_STOPPED_PREFIX_VERIFIED`.

The links assume the implementation and paper repositories are sibling directories. Hashes identify the inputs to the publication.

| Publication evidence | SHA-256 |
|---|---|
| [observations.csv](../../cpu_prefetch_research_code/docs/evidence/stage18/D532-RETAINED-20261206-01/article/observations.csv) | `23a1a55aa67918c124c85f023a722d73a02dce02d88d9d7b8d3f12953ec911c8` |
| [within-block-ratios.csv](../../cpu_prefetch_research_code/docs/evidence/stage18/D532-RETAINED-20261206-01/article/within-block-ratios.csv) | `9f098761bc7ee18ffc9aca18538eea71afeb61d23971b40c46d9d3b64ae89e02` |
| [clock-qualification.json](../../cpu_prefetch_research_code/docs/evidence/stage18/D532-RETAINED-20261206-01/article/clock-qualification.json) | `d3cccb8f0f814f85b00e6fe5cbb5519c729de7c1bca803b83c965930c2e00d1d` |
| [receipt.json](../../cpu_prefetch_research_code/docs/evidence/stage18/D532-RETAINED-20261206-01/article/receipt.json) | `0b0e15460a6f9f6cdd8719f2cfdde51e3b3a1f45b763dd24f724302d2a33aa64` |
| [latency-by-capture.pdf](../../cpu_prefetch_research_code/docs/evidence/stage18/D532-RETAINED-20261206-01/article/latency-by-capture.pdf) | `f722f730f6d5dc5e1880a158eff73fa297cef7462a41c49ecc53f9916e3825ee` |

For the placement comparison in §7.3, select the hardware comparison rows and join their numerator ordinals to the observation table. Within each placement and temporal block, take the median of the available exact p99.9 ratios. Near and far each contribute 45 pairs in block 1 and 42 in block 2. Source ordinals 11 and 314 identify the repeated zero-loss setting with the large latency excursion. Ordinal 353 identifies the retained loss-bearing run.

The [D532 amendment](../../cpu_prefetch_research_code/docs/protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-EXPLORATORY-DEMO-v8-D532.md) identifies the design and clock policy. The [stand inventory](../../cpu_prefetch_research_code/docs/evidence/stage18/DEMO-REQUESTS-D495-20261202-01/stand-planning-observation.json) records the CPU model. Clock qualification outcomes come from the final clock record in the table above. The raw archives remain on the stand.

The dissertation PDF was built from `paper/dissertation.tex` with pdfLaTeX, BibTeX and two further pdfLaTeX passes. All 26 bibliography entries resolved. The final build produced 28 pages with no undefined references, duplicate labels or overfull boxes. The shared protocol tables retain some underfull-box notices. The pages were rendered for visual inspection.
