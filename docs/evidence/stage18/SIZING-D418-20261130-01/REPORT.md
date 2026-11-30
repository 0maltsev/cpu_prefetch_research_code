# D418 — Full/LOO pilot-bootstrap sizing

The separate Stage18 calculator now implements all **36 fixed calculations**:
four comparison families across FULL8 and eight LOO7 subsets, with **20,000
complete-block bootstrap replicates** each. **19 affected checks, 15 accepted-core
regression tests and 14 ASan/UBSan checks pass**. The new integration suite has
11 cases; native tests have 13 cases. No research run or source generation starts,
and no empirical covariance qualification or final repetition count is issued.

## Implemented method

The [before record](before.json) identifies the absent pilot-sizing entry at
`6f7071b`. [D418](../../../decisions/0418-stage18-full-loo-bootstrap-sizing.md)
records the engineering decisions. The
[Python parent](../../../../tools/stage18_pilot_sizing_v1.py) binds every one of
the original 1,440 D416 numerical reports, replays D411 and recomputes candidate
summaries. It maps declared factor identities into the explicit native cell order;
it neither authenticates raw data nor promotes copied traces into empirical blocks.

The [native engine](../../../../src/analysis/stage18_pilot_sizing.cpp) reuses
unchanged H1/H2 contrasts and registered H3 comparison lists. It preserves four
separate families of **7/20/270/540**, all 36 approved keys and the existing Philox
counter/rejection algorithm. Every replicate selects complete blocks once for the
whole vector. Sample-covariance diagonal errors use B-1; common replicate vectors
preserve dependence for max-T without constructing a dense off-diagonal matrix.
H1/H2 have separate two-sided criticals, training has none, and validation uses the
complete preselection one-sided540 family. No H3 candidate is selected.

Count search checks the original forward standard-error/half-width criterion,
including the previous integer, with floors20/20/12/8. The conservative maxima
use all nine subsets; each H1/H2 requirement keeps its30 go/no-go limit and H3
inherits no30 ceiling. The factor5/4 sensitivity comparison is exact for the
computed binary64 scales, using significands/exponents rather than a rounded ratio.
Metrics serialize as IEEE754 bit strings. Logarithms, means and bootstrap metrics
retain the accepted binary64 convention; they are not arbitrary-precision logs.

Exactly constant input columns retain zero standard errors without an epsilon
or accumulation-roundoff sufficiency claim. All requested draws remain evaluated.
Required zero errors or unstable full/LOO scales prevent common-pool counts.
Zero/empty quantiles retain all 36 unresolved rows with zero evaluated replicates;
the engine cannot replace a missing observation with a positive logarithm.

The [cold CLI](../../../../tools/stage18_pilot_sizing_main.cpp) locks the complete
matrix, keys, widths and B=20000 under bounded metadata/nesting/output and an
original monotonic deadline. It cannot dispatch measurement workers. The parent
uses the unchanged pinned-image/sealed-input subprocess boundary and independently
checks dimensions, finite metrics, minimal counts, sensitivity, maxima and totals.
Means, bootstrap estimates and treatment effects stay internal. All raw validity,
access, final-count and execution authorities remain false.

## Fresh verification

- [Affected regression](normal-final.log): **19/19**, **225.68 seconds**, including
  all 13 new native cases, the 11-case integration suite and D416/D417/D410/D411/
  D346 checks. [Exact command/environment/exit](normal-final-result.json).
- [Accepted analysis regression](accepted-analysis-regression.log): **15/15**,
  **54.11 seconds**, including the existing complete H1/H2 coefficient and
  end-to-end synthetic analysis checks. This is separate from the 19-check run;
  neither count claims an unexecuted test. The initial
  [empty selection](accepted-analysis-selection-initial.log) used the wrong old
  test prefix; the corrected run uses the actual registry and `--no-tests=error`.
- [ASan/UBSan](sanitizer-final.log): **14/14**, **236.85 seconds**, including all
  13 native cases and the same full 11-case integration suite using the sanitizer
  image. [Command/environment/exit](sanitizer-final-result.json).
  LeakSanitizer is explicitly disabled at the managed ptrace boundary; both
  sanitizers halt on errors. [Final test build](sanitizer-test-build-final.log).
- [Native tests](../../../../tests/stage18_pilot_sizing_test.cpp) compare sample
  variances/critical ranks to an independent numerical oracle and the unchanged
  accepted max-T helper; check full20,000 replicates, constant/tiny variation,
  all H3 pairs, invariance, bounds/deadlines, count minimality and key derivation.
- [Integration tests](../../../../tests/test_stage18_pilot_sizing_v1.py) retain all
  36 subsets, compare FULL8/LOO7 selected-index hashes against the independent
  Python Philox generator for all20,000 replicates, exercise zero/empty outcomes,
  fixed-contract mutants, missing/stale inputs, count/metric/authority corruption,
  timeout normalization, expiry and approval requirements.
- [Strict clang-tidy](static-analysis-final.log) passes three affected translation
  units; 147 suppressed diagnostics are in non-user code. [Repository checks](repository-checks.log)
  pass formatting, protocol integrity, schema fixtures and canonical fixtures,
  including **470 implementation schemas**. The strict
  [input](../../../../config/schemas/stage18-pilot-sizing-input-v1.schema.json) and
  [output](../../../../config/schemas/stage18-pilot-sizing-output-v1.schema.json)
  schemas are exercised against actual native documents. [Registry](test-registry.json)
  checks all labels and 180/900-second native/integration software-test limits.

[Independent review](review.json) found two metadata-consistency defects. The
[reproduction](review-before.log) shows a forged primary gate being accepted
despite all 1,440 bound reports failing it. The parent now recomputes the complete
summary and uses immutable candidate bytes. It also rejects unexplained unresolved
counts where a representable solution exists. Both repairs have targeted regressions;
the reviewer reports no remaining material findings. Initial compiler/static logs
remain retained: test-only GoogleTest branches needed braces; static checks led to
explicit optional guards, test parameter grouping and a const-reference metadata
API. The [initial nine integration cases](python-tests.log) passed before these
additional review and cross-language regressions.

## Reproduction, limits and next work

[Reproduction](reproduce_sizing.py) creates explicitly synthetic integer-scaled
latency reports and emits the [software proof](sizing-proof.json). Its bound
positive example evaluates all 36 calculations and returns numerical floor counts
20/20/12/8, total20/3,600 captures. **These are fixture outputs, not selected
research counts.** The original primary-count population gate remains FAIL and
every empirical/freeze/execution flag remains false. Direct native constant and
empty-input mutants demonstrate retained unresolved outcomes; those mutants claim
no parent provenance. The positive semantic digest is
`fb022d8c00011270ba704c37b1a63a35518b31568616c2234caaa0989d6e9fd0`.

[Image bindings](native-images.json) identify development binaries only. The
maximum single bootstrap-matrix payload is **86,400,000 bytes**; it excludes all
other allocations and is not RSS or resource admission. [54 preserved bindings](source-bindings.json)
check science, original analysis/RNG/contrast code, earlier Stage18 components and
Stage17 against `6f7071b`. Historical raw evidence remains untouched.

The global [document check](document-check.log) retains 17 pre-existing missing
links in eight unchanged historical files; [scoped checking](document-scope.json)
covers every new/changed document link. [Verification metadata](verification.json)
and the [manifest](evidence-manifest.json) bind these results. Run
`python3 -B docs/evidence/stage18/SIZING-D418-20261130-01/verify_packet.py`
to check the packet without generating observations or contacting the stand.

Next integrate the completed numerical path with actual raw/cohort validation and
the bounded Stage18 execution/custody controller, then qualify full process memory,
storage, analysis and restoration costs. Independent treatment-blind review/access,
new-stage custody, exact budgets, release/readiness and separate execution authority
remain mandatory before collection. Stage17 is not rerun. Stage18 remains unlaunched;
the fixed-window/recovery floor is still26h41m20s and is not a total ETA.
