# D514 — Keep qualification endpoints active and anchor actual window starts

D513's prospective restored-stand diagnostic finds valid causality, drift and
60s spans, but later exchange intervals are261–289ns wide, above200ns. Its
first windows are130/171ns wide and pass. The active-pacing contrast makes all
six intervals pass at130–159ns while retaining all observations and numerical
limits. This supports a waiting-state mechanism; the contrast does not isolate
frequency scaling from every other cache/scheduling effect. Linux documents
utilization-dependent [performance scaling](https://www.kernel.org/doc/html/latest/admin-guide/pm/cpufreq.html)
and [idle-state management](https://www.kernel.org/doc/html/latest/admin-guide/pm/cpuidle.html).
No governor, frequency limit, IRQ, boot or clocksource setting is changed.

Correct the helper's waiting mechanics: keep the initiator runnable with PAUSE
while pacing windows, and opt the two exchange endpoints into active fallback
waiting with the same wall-clock timeout. Preserve the existing fast-spin
limit; the diagnostic's maximal spin override is not production policy.
The active policy defaults false for unrelated callers. Qualification worker
CPU use increases; its existing CPU set and per-pair wall allocation remain.
Queue workers already poll with the selected relaxation primitive. This change
adds no workload/treatment, accepted event, sampled exchange or clock correction.

The active diagnostic also exposes a genuine scheduling defect: spans are
59999999487/59999999952ns, short of60s by513/48ns. Targets are anchored before
the first actual start, whereas acceptance compares actual first/last starts.
Anchor subsequent windows to the recorded first start. Keep the original three
windows,100000 exchanges each way and prescribed minimum span. Do not relax
the evaluator or remove samples. Deterministic delayed-first-start tests must
reject the old schedule and verify the corrected span.

Retain actual starts and post-capture per-direction/window diagnostics in the
bounded console: counts, causal regressions, intervals, widths, midpoint ranges
and each gate. The existing raw artifact grammar remains unchanged and truthful.
Add no logging/analysis to sampled exchanges. Validate native normal, ASan/UBSan,
TSan, formatter and relevant strict codegen checks before sealing a clean image.

This repairs prerequisite implementation, not a threshold or scientific-factor
decision. It does not explain runtime03's per-core11.8us tail. D513's plain,
descriptor and isolated diagnostics did not reproduce that tail. A new campaign
must freshly pass the original full-scale per-core and cross-core gates; no
diagnostic or old boolean is promoted to qualification authority.
