# Open Questions

## Questions after the exploratory measurements

The cause of the 2,746.26 µs p99.9 at ordinal 314 and the loss mechanism at ordinal 353 remain unidentified. Can the placement pattern persist in complete blocks with adequate effective counts and qualified clock precision? Can sealed validation establish a policy rule? [D532 evidence](D532_DISSERTATION_EVIDENCE.md). The proposed prospective upper-limit and access rules still require formal adoption and implementation checks before a confirmatory use. The following register belongs to the original handoff.

The repository is structurally ready to hand to an implementation repository, but it is not ready for pilot or confirmatory execution. The questions below require implementation, platform, pilot, budget, or author evidence. None may be resolved from confirmatory treatment outcomes.

## Before implementation architecture is finalized

1. **Queue source, provenance, and license.** For the Torquati ring, Torquati dSPSC/recycler, and optional NBLFQ, establish whether an official artifact exists, its exact license, and whether code will be reused unchanged, adapted, or independently implemented. Record every semantic adaptation and the resulting claim boundary. No source or license is inferred from a paper citation.
2. **Implementation language and atomic model.** Select the language standard, atomic API, expected atomic width/alignment, memory-order mapping, and lock-free reporting mechanism. These choices must support the refinement and generated-code gates in the implementation specification.
3. **Primary data persistence architecture.** Select the storage/envelope architecture, external immutable artifact boundary, append-only layout, join-audit/integrity relationships, and semantic-validator architecture. The logical rows are fixed; the exact physical encoding is chosen and frozen later before pilot.
4. **Deterministic primitives.** Select and version the RNG and seed-derivation function, permutation algorithm and rejection behavior, schedule encoding/overflow rule, rolling-checksum and record-content checksum algorithms, and the exact fixed-structure integer-mixing operation used by the consumer.
5. **Target platform class and privileged-control interface.** Identify an eligible CPU/NUMA platform family and the authorized interface for topology, affinity, page placement, hardware-prefetch readback/change, and clock evidence. A coding architecture may not assume controls that the target platform cannot expose.

## Before pilot execution

6. **Queue implementation evidence.** Freeze the selected provenance/license records, algorithm adaptations, language mapping, refinement arguments, and expected progress boundaries. Pass unit, property, stress, sanitizer, atomic lock-freedom, and package-specific generated-code gates.
7. **Concrete platform inventory.** Record CPU model, stepping, microcode, sockets, cache domains, line size, memory population, firmware/power settings, SMT state, NUMA nodes, eligible near/far core pairs, and page-residency facilities. A platform without the mandatory producer-home near and far placements is ineligible for confirmatory RQ2.
8. **Verified changed hardware-prefetch state.** Decide the exact engine or engine set, record the privileged authority, change and read back the state, and distinguish it with regular-stream and pointer-behavior probes. If verification fails, the hardware contrast is unavailable on that platform.
9. **Clock and processor-relax mappings.** Establish cross-core monotonicity, skew, drift, resolution, serialization, read/boundary cost, integer-tick conversion, and the non-sleeping relax instruction used by both worker waits.
10. **Physical raw format, buffer, and storage capacity.** Freeze physical-format record ID, encoding, row layout/sizes, integer time unit, endianness, lossless post-run compression, copy policy, and canonical serialization. Resolve the symbolic producer/consumer/joined storage formulas and prove that preallocated buffers and durable storage cover the longest planned calibration/pilot horizon without measured-path I/O or overflow. Buffer overflow remains a measurement failure, not a reason to shorten data selectively.
11. **Warm-up and namespace records.** Freeze the warm-up seed derivation, all common Stage A role subspaces, schedule/event/node streams, measurement-origin phase checks, and a provisional treatment-blind recovery policy. The numerical warm-up duration remains a pilot output through the frozen rule.
12. **Calibration execution parameters.** Freeze service-calibration duration, independent repetition count, one-sided 95% lower-bound estimator, and separately measured producer/consumer latency and issue-interval procedures for `d2`. No rate, capacity, or distance is assumed here.

## Before confirmatory execution

13. **Common capacities, mappings, and calibrated loads.** Freeze near/far capacities from producer-home cache evidence, measured ring/linked package footprints, persistent record/node arena mappings, `mu_cell`, `mu_ref`, and the three common offered rates. Freeze the matrix-level zero-loss estimator, simultaneous confidence level, per-cell upper bounds, planned exposure, `pi_matrix`, and global reduction rule. Any load reduction applies to every cell treatment-blind before confirmation.
14. **Ring latency-matched distance.** Resolve `d2` separately wherever platform, placement, or working-set capacity changes calibration quantities, using ring-off data only. A cap that collapses `d2` to `d1` requires pre-freeze ineligibility or capacity revision.
15. **Warm-up, horizon, and recovery outputs.** From blinded pilot data, freeze the maximum tail-indicator lag `h_max`, slowest valid accepted-event rate `rho_min`, `tau_corr=h_max/rho_min`, warm-up duration `max(5 s,10*tau_corr)`, common applicable measurement horizon, moving-event-block diagnostic length, recovery interval, and acceptance rule.
16. **Primary practical bound.** `log(1.05)` is sensitivity-only. A treatment-blind engineering record must freeze `delta_star` using an application latency budget, extra hint instructions, hardware-state complexity, clock resolution, blinded baseline variation, and deployment/maintenance cost.
17. **H1/H2 precision and bootstrap.** After `delta_star`, freeze separate H1 seven-family and H2 twenty-family covariance/critical-value inputs, `R_H1`, `R_H2`, `R12=max(R_H1,R_H2)`, `B_boot`, bootstrap RNG seed, and the exact confidence-bound estimator. A combined 27-member family is prohibited; the previous 3,600--5,400-run range is planning-only.
18. **H3 precision and access control.** Freeze `Rtrain>=12` from the 270 complete pre-selection unordered pair/context standard errors and `Rval>=8` from the one-sided max-T half-width over all 540 ordered pre-selection comparisons. Freeze final immutable block roles, the validation custodian/unsealing authority, selection-signature mechanism, and access-audit storage. Selection may expose only the 54 later relevant comparisons and may not resize validation. Missing, invalid, full-regime-failed, or effective-tail-inestimable required cells leave H3 unresolved.
19. **Replacement and stop authority.** Freeze `R_replacement_max`, the named replacement authority, available replacement hours, and the stop record. An invalid cell makes its original 180-cell block incomplete; only a new complete role-compatible block may be scheduled.
20. **Environmental validity limits.** Freeze frequency, thermal, interrupt, context-switch, migration, residency, clock, and other disturbance thresholds from treatment-blind pilot distributions.
21. **Performance counters.** Select exact events/encodings, domains, privilege, grouping/multiplexing policy, address attribution, and local/remote interpretation. Missing counters reduce diagnostic coverage only.
22. **Wall-clock stand budget.** Authorize platform-hours separately for calibration, pilot, common Stage A blocks, permitted replacements, counter groups, Stage B, and Stage C. Optional stages are narrowed before mandatory confirmation.

## Optional extension decisions

23. **Stage B eligibility.** Tagged-pointer NBLFQ requires compatible address/tag assumptions. If these fail, Stage B is omitted; another algorithm is not silently substituted.
24. **Stage C protocols.** Mutable ownership, burstiness, interference, page/data placement, equivalent memory-order variants, SMT, and overload/drop/retry/backpressure need separate versioned protocols.

## Submission only

25. **Authorship and affiliations.** No supported identity or affiliation is present; PDF author metadata remains empty.
26. **Venue and production format.** Template, page limit, anonymity, accessibility, artifact policy, and camera-ready metadata remain unspecified.
27. **Literature limitations.** The Augur full article remains inaccessible; only verified metadata and the publisher abstract support its narrow claim. The focused search is not exhaustive beyond its recorded databases, languages, document types, or 2026-08-16 cutoff.
28. **Platform population wording.** With fewer than three independently sampled platforms, platform is fixed and every eventual empirical conclusion must be platform-conditioned.

## Resolved structural decisions in this handoff

- The common Stage A pool has immutable `H3_TRAIN`, `H3_VALIDATION`, and `H1H2_SUPPLEMENTAL` roles; role-specific seed subspaces coexist in one namespace, and `Rtotal=max(R12,Rtrain+Rval)` remains coherent.
- H3 training opens first, the six selections and checksum/signature are frozen, validation is formally unsealed and evaluated, and only then may H1/H2 access all complete blocks. Earlier access is a leakage failure.
- Warm-up uses a dedicated namespace and identical treatments, followed by drain, barrier, deterministic logical reset, start barrier, and controlled warm-start measurement without remapping or broad payload retouching.
- Event records contain an immutable index, one aligned 64-bit payload, and padding. The consumer loads index/payload, applies one fixed private checksum update, and records completion afterward.
- Producer clock waiting, consumer empty polling, and release/acquire termination are operationally fixed; package specialization may not add hot-path dispatch or treatment branches.
- Ordered producer and consumer observations are primary. They are joined after the run by run identity and accepted ordinal; the repeated record index validates the join but is not identity.
- Correctly reconciled full outcomes and genuine `N_eff<200000` are retained and never replacement triggers. They independently block zero-loss or effective-tail estimability.
- A measurement failure makes the original block incomplete. Replacement, when pre-authorized, is a new complete 180-cell block with a new ID, seed subspace, and randomization.
- Service-rate and `d2` calibration contracts are exact but deliberately contain no fabricated platform values.
- Every logical raw row carries `run_id` and the complete invocation/linearization/response timestamp set; physical storage is a separately frozen implementation record.
- Lifecycle and join statuses record early/partial failure without fabricated artifacts, while a valid completed Stage A run requires raw, join, provenance, counts, and integrity evidence.
- H1/H2 sizing is separate, H3 sizing uses the complete 270/540 pre-selection sets, and the matrix-level zero-loss probability rule accounts prospectively for all planned exposure.

Empirical Results, Discussion, a result-bearing final Conclusion, fitted effects, and recommendations remain deferred.
