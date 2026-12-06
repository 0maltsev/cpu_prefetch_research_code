# D387 retained-pilot audit and Stage18 preparation

The read-only stand audit completed29 November2026 before00:46Moscow. It read
544 hash-bound JSON objects totaling7474386bytes and verified all180 original
capture summaries against the previously independently verified signed D386
exit. No raw payload, joined binary, archive inverse, new measurement, control
change or stand output write was performed. The PC receives only this audit
report. Signature verification is inherited from the explicitly pinned
[original verification](../../stage17/PILOT-D386-COMPLETE-20261129-01/independent-signature-and-exit-verification.json),
not newly performed by this metadata utility.

| Finding | Result |
| --- | --- |
| Scoped exit SHA256 | `0105fa41e338a75bd52ed7b975c29334bce64689c7785db0ff62fb52836f259a` |
| Family/plan SHA256 | `5409364347310bdfdce6a483a05f80e830abb7cf6379c3c4b63b355fe4c47190` |
| Primary effective-count gates |180 FAIL,0 PASS,0 UNRESOLVED; IPS is DEFINED for all180. |
| Primary effective-count range | Approximately1001.199–103422.269; exact rational values retained in audit. |
| Measurement counts |150325980 offered =150325765 accepted +215 FULL. |
| Measurement zero-loss gate | Failed ordinal117 (capture118,cell82); retained. |
| Warmup counts |751666280 offered =751530276 accepted +136004 FULL;39 zero-loss failures. |
| Secondary p99.99 | Withheld for all180. |
| Maximum correlation horizon |1250events;2500-event moving-block candidate is not an inferential freeze. |
| Repeated-block covariance | Unavailable: one capture per setting. |
| Stage18 freeze/execution authority |false; no official readiness record issued. |

The machine report [pilot-audit.json](pilot-audit.json) includes exact source
bindings and per-capture counts/gates, without latency quantile effects or
treatment ranking. It has SHA256
`55a551ba56521bedf8c3ee5996bafc7c03cdf58d182c7cbd8fd24e1b3a7cac4c`
and234404bytes. Its conditional diagnostic scales each original duration by
`200000/N_eff`, rounded upward exactly, assuming unchanged effective rate.
Defined projections range1.933819490–199.760485695seconds. These are neither
validated predictions nor proposed/frozen durations; no additional run follows
from them. All180 cases, including the FULL case, are retained.

The original family report binds44192728025bytes of pilot archives across1440
files. That historical compressed size does not establish a future quota or
compression guarantee. Original raw and joined data remain on the stand.

The current source paper is `protocol/2.0.0-pre.3/main.pdf` (there is no root
`main.pdf`). Its practical-bound paragraph expressly states no application
budget or authorized engineering decision exists and restricts
`delta_0=log(1.05)` to sensitivity analysis. The current specification10.2 and
freeze checklist agree; the repository Markdown/decision review found no
later approved application bound. Following the owner's instruction to record
none if absent: **application budget none found; delta_star unresolved**.
The owner has not selected a5% practical bound by giving that instruction.

Verification: all nine focused tests pass in Python development mode and the
registered CTest test passes. Protocol integrity, schema fixtures, canonical
fixtures and C++ formatting pass; no native measurement implementation changed.
All links in the six changed/new documents pass. The full documentation check
finds17 pre-existing broken links in historical documents, each byte-identical
to HEAD; those original evidence files were left unchanged. See the
[full link-check output](document-check.log) and
[baseline verification](document-baseline-check.log).
See [CTest log](ctest.log), [registered check log](registered-checks.log), the
[engineering ADR](../../../decisions/0387-stage18-read-only-pilot-planning-audit.md)
and [step-by-step plan](../../../STAGE18_PREPARATION_PLAN.md).

Stage17's signed scoped completion remains final. Stage18 remains blocked by
scientific choices, prospective horizon/covariance/count/budget freezes and
separate trust/access/execution authority. No failed pilot cell is repaired,
excluded, extended or repeated by this audit.
