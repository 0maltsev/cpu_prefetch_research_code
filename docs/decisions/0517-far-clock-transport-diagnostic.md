# D517 — Bounded far-clock transport diagnostic before another attempt

Runtime04 passes all72 source replays, near0/1 and both far0/8 per-core gates,
but its far cross-core intervals are248–347ns wide, above200ns. Forward
midpoint range is52ns, above50ns. Cleanup and restoration pass. The owner
requests a fix and one new run; an identical retry is not a demonstrated fix.

The current exchange waits for an acquire sequence, then fetches two atomic
payload words on separate cache lines before taking each arrival timestamp.
The responder never uses the request payload. The initiator needs its reply
payload for later analysis, but has only one exchange outstanding and does not
publish the next request until that payload has been copied. These dependent
remote loads may unnecessarily widen the causal arrival bounds.

Prospectively allow one fixed baseline/candidate/candidate/baseline software
diagnostic sequence on the restored stand. Each condition captures100000
round trips in each direction on CPUs0/8, using the accepted MONOTONIC_RAW
reader and existing acquire/release semantics. The candidate separates waiting
for publication from payload retrieval: take arrival time immediately after
acquiring publication; omit the unused request payload read and copy reply
payload after the receive timestamp. Keep the existing three-line storage,
sequence numbers, payload stores, endpoint affinity and timeout policy.

Preallocate/prefault observations before sampling; analyze/report only after
both threads join. Retain every diagnostic observation on the stand, plus
source/header/image hashes and compiler commands. Use the same private runtime
for all four conditions, parent CPU2, identical process resource limits,
at most15s wall/15s CPU per condition and2GiB address space. Stop on any
timeout, incomplete exchange, invalid clock read or cleanup failure. Never
repeat until a desired outcome or select a successful condition as qualification.

Only the diagnostic process's own affinity changes. No governor, IRQ, MSR,
clocksource, boot, isolation, compaction, source realization, measurement count
or acceptance limit is changed. No60s qualification span, campaign Window,
qualified clock owner, Q15 or experimental capture is created. These are
software transport diagnostics, not pilot/confirmatory performance evidence.
Any production repair still requires focused/sanitizer checks, clean image
provenance and fresh complete qualification in a separately admitted attempt.

## Prospective cache-line-transfer contrast

The fixed first ABBA completes normally with zero causal regressions. Original
widths are214/398ns then367/363ns; arrival-first candidate widths are245/357ns
then144/255ns. This is inconclusive and does not demonstrate a gate repair.
Retain all four conditions and do not repeat or promote a favorable direction.

Next allow exactly one separate fixed ABBA sequence contrasting that unchanged
arrival-first candidate with one storage-layout variant: collocate sequence
and both atomic payload words within one64-byte-aligned slot, while keeping
forward and backward slots on distinct cache lines. Actual sysfs reports64-byte
coherence lines on both selected packages. This removes extra ownership
transfers on publication as well as payload retrieval, testing a distinct
mechanism. Keep timestamps, loads/stores/orders, reader, CPUs,100000 observations
per direction, private libraries and all previous resource/stop bounds identical.
No OS changes or qualification authority are added. Retain all observations
separately. An unsuccessful contrast ends these transport hypotheses without
a production patch or identical campaign retry presented as a fix.
