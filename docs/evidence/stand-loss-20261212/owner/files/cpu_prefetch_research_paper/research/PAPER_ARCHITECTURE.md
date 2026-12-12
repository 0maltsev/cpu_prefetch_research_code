# Paper Architecture and Claim Map

## Publication structure

1. **Provisional Abstract** — latency-sensitive context; narrow reviewed-literature gap; bounded SPSC ring and linked 1P1C FIFO; verified HW-PF and feasible per-family SW-PF; open-loop p99.9; intended model and methodology. Rewrite after measurement.
2. **Introduction** — tail consequence (E06); representation contrast (C04, E05, C15–C17, E04); modern queue latency/progress context (E01–E03, C10); narrow gap; RQ1–RQ3; methodological contributions only.
3. **Background** — linearizability/progress; exact mandatory objects and reuse boundary; coherence versus memory ordering; arithmetic versus dependent address availability; timestamp and open-loop concepts.
4. **Related Work** — queue design, linked/regular prefetch, and tail methodology; two readable portrait paper-level comparison tables; position at their controlled intersection.
5. **Problem Formulation** — exact rational-rate schedules over a half-open horizon, retained full outcomes, immutable matched event-record streams, accepted-ordinal producer/consumer join, seed-permuted linked-node cycle, complete-package estimand, exact inverse-ECDF quantile, invocation/linearization/response timestamps, additive versus nested latency intervals, and H1–H3 boundaries.
6. **Operational Performance Model** — in-place notation table; non-additive mechanism map including recycler/event work; explicit full-rank package coding; required `H:S(Q)`; model-term/contrast map and identifiability gates.
7. **Experimental Methodology** — Stages A–C; exact queue/address and consumer-hot-action contracts; logical row schemas plus immutable physical-stream envelopes and storage bounds; lifecycle-aware partial-run manifests; ordered raw observations and accepted-ordinal join with machine-checkable integrity evidence; deterministic warm-up/drain/reset/start; producer/consumer waits and termination; producer-home NUMA policy; common logical capacity and matched residency class; exact rational-rate schedules; service-rate and ring-distance calibration; a common role-partitioned 180-cell block pool; seven H1 and twenty H2 contrasts with separate prospective sizing; complete-block max-T inference and replacement; sealed H3 with 270 training precision elements and 540 pre-selection validation comparisons; cellwise and matrix-level zero-loss gates; full/effective-tail, duration, and correctness gates.
8. **Conclusion** — narrow methodological summary, pre-freeze boundary, unresolved decisions, and explicit deferral of empirical Results and Discussion.

## Confirmatory alignment

| Question | Treatment and response | Model terms | Decision rule |
|---|---|---|---|
| RQ1 | HW state and within-family SW effects; log inverse-ECDF run p99.9 | `Q:H`, `H:S(Q)`, and explicit SW columns | seven H1 max-T intervals after cellwise and matrix zero-loss gates and the `delta_star` gate; its prospective max-T family is sized separately from H2; cross-family software tests are differences of within-family effects |
| RQ2 | defined HW/SW effects by placement, working set, and load | `H:{P,W,A}` and `S(Q):{P,W,A}` | twenty H2 max-T intervals with fixed adjacent/context comparisons and a separate prospective max-T sizing calculation |
| RQ3 | deterministic package/HW selection in six middle-load contexts | training mean of log quantiles and held-out paired contrasts | fixed tie break, completeness/zero-loss gates, 270-element training precision gate, 540-comparison pre-selection validation sizing, and later 54-comparison selected-candidate reporting; stability is supplementary |

The complete Stage A block pool is role-partitioned into `H3_TRAIN`, `H3_VALIDATION`, and `H1H2_SUPPLEMENTAL`. Validation remains sealed through deterministic training selection; H1/H2 may access all complete roles only after the selection record is frozen, validation is unsealed and evaluated, and the H3 access record is sealed.

## Result-dependent content excluded

- numerical treatment effects, fitted coefficients, or observed counter values;
- empirical Results, Discussion, or a result-bearing final Conclusion;
- claims that any queue or prefetch policy is superior;
- a selection recommendation before H3 passes held-out validation;
- hard real-time, bounded worst-case, or platform-independent claims.

Results may be drafted only after correctness, count, zero-loss, clock, topology, hardware-state, effective-tail, and provenance gates pass. Discussion requires multiplicity-controlled contrasts and sensitivity analyses. The final abstract, empirical conclusion, and any decision table remain deferred.
