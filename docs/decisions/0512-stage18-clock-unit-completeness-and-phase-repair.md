# D512 — Correct clock units, exchange completeness and phase interference

## Confirmed correctness defects

The pair collector supplies absolute nanosecond readings to its exchanges, but
the evaluator interprets timestamp differences as picoseconds. Its offset, width
and drift bounds therefore do not enforce their documented physical values.
The collector also substitutes failed initiator exchanges with four zeros and
discards responder failure status; zero placeholders can look like perfect
zero-width intervals. Neither bug proves runtime02's per-core tail rejection
was caused by software, and the previous cross-core PASS is not sufficient proof
of the intended limits.

Restore intended units using checked origin-relative nanosecond-to-picosecond
conversion with a common origin, while keeping window scheduling and wait
timeouts in nanoseconds. Retain overflow/read-failure outcomes as failures.
Failed exchanges must make capture incomplete/unqualified, never silently supply
valid-looking zeros, repeat, or reduce required counts. No numerical threshold
or evaluator interpretation is relaxed.

## Same-helper phase interference

Each pinned worker originally allocates/prefaults its80MB timestamp vector before
its own loop and analyzes it after its own loop. There is no coordination with
its peer: preparation or allocation/copy/sort analysis can overlap the other's
sampling. This is a confirmed ordering gap, not proof such overlap caused the
retained failure. Coordinate completion of both preparations before either timed
sequence and completion of both sequences before either analysis. Preserve exact
prime/sample counts and before/after pinning checks; invalid CPU or preparation
failure must not strand the other worker at a barrier.

Test conversion boundaries, explicit failed-exchange rejection and phase/lifetime
ordering with software evidence and relevant sanitizers. Build a clean corrected
clock image separately and qualify its actual bytes/source/codegen. Other native
images remain their separately qualified unchanged aaac33b7 bytes. A new native
qualification implementation is not retroactive proof of older observations.

D511 selects the next finite runtime03 campaign. Fresh full-scale near and far
clock qualification remains conditional and once-only, with all original limits.
If the per-core10us tail problem remains, stop rather than tuning the platform,
changing the threshold or retrying. No new measurements are authorized merely
by this engineering decision.
