# D404: cold reversible zigzag before byte-plane compression

Status: ACCEPTED ENGINEERING WORK under existing archive-optimization and
Stage18 continuation authority. Scientific D402 remains proposed. No research
measurements, source generation, hardware changes, data deletion, namespace
consumption, custody exception or default codec activation is authorized here.

D403 leaves a conditional185GB archive gap at its best observed level3.
Apply a bijection to each existing column/moddelta uint64 word before byte
planes: `u=((v<<1) XOR (0-(v>>63))) mod 2^64`; inverse
`v=(u>>1) XOR (0-(u&1))`, also modulo2^64. It maps small negative differences
near zero but requires no signed-value assumption. Every possible word,
sentinel, padding byte and invalid observation remains exactly reconstructible.
No field is predicted from a source or omitted. Columns/row widths/block
boundaries and measurement/cohort/quantile/loss definitions stay unchanged.

First verify an independent packed-byte Python reference against explicit
extreme-word goldens and a scalar per-word oracle, including random words,
partial blocks, maximum geometry and invalid inputs. A native implementation,
if warranted, must be separately hash-bound/sealed and pass targeted normal/
ASan/UBSan tests, reference parity, formatting and static analysis before use.
Do not change the old predictor or byte-plane implementation/image.

The finite first stand check reads the same72 D403 original primary archives,
verifies complete physical/frame hashes and decodes only block indices
`{0,floor(block_count/2),block_count-1}` per archive. Compare same-block payload
sizes at fixed zstd3 with/without zigzag; reconstruct every sampled byte.
This is a software screening sample, not a complete canonical-archive proof
or future campaign budget. Preserve that distinction in the report.
Estimate1–2minutes; wall cap240s, CPU210/220s, address space512MiB and
process-only CPU2 affinity. Research services must be inactive. All original
files remain read-only and epoch/hash bound; return only reports/code/manifests.

Only a promising sample permits the next engineering step: separately estimated
complete72-archive native/reference byte/hash reconstruction and resource
worksheet. No passing prefix, sample size ratio, compression-call timing or
conditional forecast establishes a durable archive profile, future entropy,
scientific adequacy, full lifecycle time or launch authority. Candidate profile
metadata/framing must be included before estimating full container sizes.

The complete screening check PASSED in25.158s:216 sampled blocks/225760528
canonical bytes, payload12071209→10465394B at3 (13.30% reduction). This is
sufficient to implement and software-test the isolated native mapping, not
to admit the codec or campaign. The scalar native code and packed-byte Python
reference must agree in both directions on arbitrary bytes and complete
selected source blocks. They use separate algorithms; unsigned arithmetic
keeps wrapping/extreme values defined. Preserve the exact screening-source
snapshot because the public module subsequently gains the native wrapper.

The next finite proof is all72 complete originals at fixed candidate level3,
with D403's hash-bound complete level3/7 results as historical baselines.
Predeclared estimate6–10minutes, wall cap1200s, CPU1050/1100s, address space
512MiB and process-only CPU2 affinity. Every forward result and decoded inverse
must agree with the independent Python zigzag/byte-plane reference; full
original/new canonical hashes, complete physical/frame/footer/EOF identities
and file epochs must match. Include explicit new image/implementation metadata
in accounted sizes. Both old and new native images remain explicitly sealed;
no mutable library lookup/default replacement is allowed. Return only reports.
Full production/custody/analysis throughput is not measured by compression
calls or this read-only proof; resource arithmetic remains conditional.

The [evidence packet](../evidence/stage18/ZIGZAG-D404-20261130-01/REPORT.md)
records each finite check and its actual outcome. Further production format,
durable publication/reopen/corruption, independent reconstruction, resource,
access and readiness qualifications remain mandatory. Historical data,
scientific matrix/gates and exact D402 review bytes stay unchanged.
