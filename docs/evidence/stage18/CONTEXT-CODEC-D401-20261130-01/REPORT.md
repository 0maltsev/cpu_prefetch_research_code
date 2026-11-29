# D401 complete primary-codec comparison across18 contexts

**PASSED in761.163s (12m41s) on the stand.** All72 original primary archives
from18 retained captures reconstruct exactly at both existing levels7 and9.
The study processes26,696,930,576 canonical bytes and verifies every original
physical/canonical hash, frame checksum, footer, EOF and source epoch. No new
measurement, source generation, data-file write or historical-data change occurs.

| Profile | Component-accounted new container bytes | Compression calls only |
| --- | ---: | ---: |
| Existing level7 |1,806,172,565 |173.785s |
| Existing level9 |1,760,041,030 |234.636s |

Original containers total4,073,968,377B. Level9 saves46,131,535B, **2.55%**
relative to7, while using about35.0% more compression-call time. Default3 is
unchanged. These component counts include actual encoded payload and declared
framing/header/footer costs; no new durable container is published.

[Full comparison](stand-comparison.json), [summary](summary.json),
[source bindings](source-bindings.json), [body](probe-body.py),
[hash-bound source/image launcher](probe-launcher.py), [progress](stand-progress.log)
and [local verifier](verify_comparison.py) preserve the evidence. Source selection
is the18-context set already declared by D397/D399, one largest retained
control per context, not a new outcome-selected sample. All four phase/worker
streams per capture are checked. This covers every context, **not every one
of180 treatment combinations or future long-window data**.

The exact D396 source closure/native predictor/zstd1.5.7 image remains pinned.
Both levels see every block, with alternating first-profile order. Each decoded
new block equals the original canonical bytes, and each complete decoded hash
matches the independently retained original identity. FULL/error observations
are neither interpreted away nor removed. The inherited progress banner says
'all four levels'; this invocation's explicit profile set and every result row
contain **only7 and9**, as checked by the verifier.

The process requested/verified only its own CPU2 affinity,1200s wall,
1050/1100 CPU seconds and512MiB address space. The communicated estimate was
10–15minutes, with a20-minute cap. The [post-study state](post-study-stand-state.json)
shows original operator/exit services inactive/successful, zero restarts.
No private plan/raw payload returns to the PC; only code/reports/manifests do.
No worker collection, Q15 action, namespace consumption or archive release occurs.

## Revised feasibility finding

The [D402 exact worksheet](../PILOT-D402-PROPOSAL-20261130-01/verify_budget.py)
and [output](../PILOT-D402-PROPOSAL-20261130-01/budget.json) combine measured
context/phase/worker byte costs with a proposed fixed8-block pilot and a
20-block **illustrative confirmatory floor**, using rounded context windows.
Consumer volumes are budgeted as if every offered event is accepted; no
measurement/warmup loss credit is taken. The conditional shared-source/control
costs, old run-ID widths and original source-count rates remain analogies,
not guarantees. Wrappers, filesystem/custody overhead and full future entropy
are not comprehensively qualified. No production level/count/window is selected.

At level9 the base analogy is **6.574TB**, versus **5.127TB** after the existing
workspace/scratch/reserve assumptions: a **1.447TB deficit**, before further
uncertainty or any confirmatory count above20. Level7 gives6.727TB. Thus the
new measurements do not support launching this full pilot-plus-confirmation
campaign on the current budget. A narrow earlier four-extra-block illustration
cannot establish that four pilot blocks suffice scientifically. Allocation
savings from D399/D400 reduce RAM, not retained observations.

This is a conditional deficit, not a mathematical lower bound on every future
codec. Further genuinely lossless representation/custody improvements may
change it. Merely raising7 to9 is insufficient. Scientific coverage/count
adequacy is not reduced to fit disk, and historical evidence is preserved.
The8-block pilot alone has a1.878TB level9 analogy, but launching it now would
not establish a feasible complete campaign. Its measured all-in time also
remains unresolved; compression-call proxies exclude source generation,
native/independent reconstruction, durable custody, control parsing, dependence
analysis and restoration. The earlier D392 full custody proof illustrates why
those costs must be measured separately rather than equated with zstd calls.

[Engineering decision](../../../decisions/0401-stage18-all-context-primary-codec-comparison.md).
No source/codec production implementation changed. Existing correctness and
sanitizer results keep their prior scope; new evidence verifies complete
retained-byte behavior across the72 selected archives. The
[scientific proposal](../../../decisions/0402-stage18-eight-block-pilot-design-proposal.md)
is inactive and requires review before affected implementation. Stage17 stays
complete; Stage18 collection has not started.

Changed/new Markdown links pass. [Global](document-check.log) and
[baseline](document-baseline-check.log) checks retain17 pre-existing errors
in eight unchanged historical files. [Evidence manifest](evidence-manifest.json)
binds this packet and the unchanged implementation/proposal inputs.
