# D455 — Bounded native cold raw reconciliation

The D454 sample spends30.81s checking2,502,963 producer observations. Provide a
separate cold native helper for that row loop, retaining the independent Python
implementation as the oracle. Do not select or activate a new scientific method,
source, sample population, treatment, horizon, quantile or effective-count rule.

Keep the exact physical run-ID prefix, offered and accepted ordinals, repeating
record validation, source-to-actual-origin translation, every absolute/relative
clock conversion, producer and consumer order/drain constraints, accepted
publication bracket, FULL fields and complete payload checksum. Reuse the
qualified native joined-byte constructor; the new helper checks the additional
source/clock/checksum conditions and returns the same integer latency sequence.
FULL remains valid data, independently failing zero loss. Normal drain remains
included. Consumer read invocation may precede producer publication; its
dequeue linearization must follow publication. Do not replace that rule with
nonoverlapping response intervals.

Use a bounded C ABI with actual-layout/marker verification,8192 input rows,
4096 output rows, checked pointer ranges/overlap, packed-array extents and
record indices. The caller owns accessible live buffers; integer checks cannot
establish memory lifetime. The kernel performs no allocation or I/O. Output is
provisional until successful complete verification, not publishable on a partial
batch failure. Validate every referenced record before payload access.

The Python adapter bounds and owns packed copies and a single-threaded caller,
uses original hash/EOF/epoch-checked readers, requires a fresh private actual
candidate, completes writes, fsyncs, rehashes the complete candidate and rechecks
its physical identity/epoch. Compare the final full-drain checksum and unmatched
consumer extent before success. Preserve partial candidates and raw originals on
every error. Normalize existing decoder errors into the ordinary failed-join
audit. No JSON can supply a native image: require exact sealed ELF bytes/hash,
ABI and marker. No old Stage17 entrypoint is changed.

Eight Python/debug cases compare exact audits, latencies and joined bytes to the
independent Python oracle, including loss, all-FULL, empty warmup, response/drain,
hash/epoch mutation and20001-row input/output batch crossings. Five native cases
pass normally/ASan/UBSan, with every primary word mutated plus geometry, alias,
index and overflow checks and an independently calculated checksum golden.

The same retained stand capture passes exact previous audits and the identical
D402 numerical result:7.19s raw reconciliation and11.96s total, versus30.81s and
35.63s in D454. Peak RSS is91.92MiB. This qualifies a computational sample only.
The helper is separate from the measured worker and existing default analysis.
The fixed supervisor must bind its exact image and array/resource limits before
using it in the production analysis path. Whole-campaign time/storage/memory,
compact identity/layout feasibility, fixed supervision, source admission and
physical/access/clean-release qualification remain pending. No new experiment
or scientific source artifact is generated here.
