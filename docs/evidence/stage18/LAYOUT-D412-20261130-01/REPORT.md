# D412 — Cold Stage18 native layout adapter

The separate adapter computes all **1,440 prospective capture layouts and 48
shared-context layouts** from the complete replayed D411 declaration and explicit
requested geometry/controls. It retains all eight blocks, 180 cells per block,
288 paired source slots and all 18 approved windows. No schedule bytes, mappings,
hardware observations, stand commands or research measurements are involved.

Final verification status: **PASS**. All 28 normal regression suites pass in
116.93 seconds. Both new ASan/UBSan suites pass in 444.85 seconds, including
14 integration cases and three direct API checks.

## Scope and actual behavior

The [before record](before.json) identifies the missing native adapter at clean
checkpoint `2aa2171`. The [Python boundary](../../../../tools/stage18_pilot_layout_v1.py)
replays D411 and projects metadata into the new
[strict request schema](../../../../config/schemas/stage18-pilot-native-layout-request-v1.schema.json).
The [native library](../../../../src/runner/stage18_pilot_layout.cpp) checks the
matrix, windows, source pairing, requested ownership and capacities, then calls
the unchanged generic `prospective_native_pilot_layout` with unbound views.
The [dedicated CLI](../../../../tools/stage18_pilot_layout_main.cpp) reads bounded
metadata and exposes no measurement-runner dispatch.

All geometry and page sizes are requested. CPU-model and `declared_prestate`
values are hypothetical metadata required by the generic envelope's pure H0/H1
validation; they are not stand observations. A ceiling is projected internally
into the generic sizing count without manufacturing an actual source count.
Attempts, raw capacities, stacks, polling/draining bounds and monitoring inputs
are explicit. Actual sources, namespace freshness, randomization provenance and
scientific admission remain unverified. [D412 engineering decision](../../../decisions/0412-stage18-cold-native-layout-adapter.md).

The native output includes its canonical request digest. The wrapper requires
exact report, context, capture and layout shapes, exact unsigned numeric fields,
literal false authority flags and consistent region accounting before issuing
software proof. The [actual normal/sanitizer image bindings](native-images.json)
record development images only. The result binds the canonical D411 declaration, actual request
and pinned executable. A development image is not a qualified production release.

Metadata budgets run before canonical encoding, account for aggregate UTF8 bytes,
keys, punctuation and conservative control-character escaping, and reject floats.
The native CLI checks nesting before entering the generic recursive parser.
Both pipe streams have finite bounds, one absolute deadline applies throughout,
and timeout/overflow paths kill and reap the owned child and close its pipes.

## Verification and retained diagnostics

- [Normal reviewed build](normal-build-reviewed.log) and
  [ASan/UBSan reviewed build](sanitizer-build-reviewed.log) complete successfully.
  The initial [compile diagnostic](normal-build.log) concerned typed identifiers
  having no default constructor; the final implementation constructs both phases
  explicitly. [Initial successful build](normal-build-accepted.log).
- [Focused Python/native cases](../../../../tests/test_stage18_pilot_layout_v1.py)
  exercise all packages/blocks/windows, independent wire row widths, shared/private
  accounting, per-block ceilings and origins, a billion-row sizing request,
  27 malformed native projections, D411 replay, image/deadline/pipe bounds,
  missing/malformed layout evidence and pre-encoding byte limits. The preliminary
  12-case version [passed](normal-tests.log) before the two review repairs.
- [Direct native API checks](../../../../tests/stage18_pilot_layout_test.cpp)
  reject oversized aggregate strings, expanded control escaping and excessive
  nesting before canonicalization. Final normal and sanitizer results are in
  [the regression log](regression-reviewed.log) and
  [sanitizer log](sanitizer-tests.log); full focused output is retained for
  [normal](focused-normal-output.log) and [sanitizer](focused-sanitizer-output.log) runs. LeakSanitizer is explicitly disabled at
  the repository's managed ptrace boundary; ASan and UBSan halt on errors.
- [Independent source review](review.json) identified insufficient report-shape
  validation and post-encoding byte checks. Both are corrected and covered by
  regressions; final source inspection found no further material defect.
- [Targeted strict clang-tidy](targeted-static-reviewed.log) passes for all three
  new C++ translation units. The [initial diagnostic](targeted-static.log)
  identified multiplication width in a CLI bound; it is corrected. Suppressed
  diagnostics belong to non-user code. [Format/protocol/schema-fixture/canonical
  checks](repository-checks.log) pass, including all 456 implementation schemas.

Exact initial diagnostic transcripts are retained; `.gitattributes` permits their
two specific trailing-space cases without weakening source whitespace checks.

The global [document checker](document-check.log) still reports 17 existing missing
links in eight byte-identical historical documents. [Baseline comparison](document-baseline-check.log)
binds those documents to `2aa2171`. Updated/new Markdown links are checked separately.
No historical links or evidence were rewritten to hide those failures.

## Reproduction and limits

[Reproduction script](reproduce_layout.py) regenerates the synthetic declaration,
performs the real pinned native call and emits [a compact proof](layout-proof.json).
For the recorded normal binary, the request is 4,206,669 bytes; its SHA256 is
`fd76c0cc94479ca444f4b21d773600ae03d09b98752f8aa81be192c644764087`.
The canonical declaration digest agrees with D411:
`a36f6e8b3d8e96530ff6e13ebb86ce890882f3ddb7e793ff864ecf8cad9c1c4d`.
All fixture geometry, capacities and MSR values are synthetic, not stand facts.
Reported synthetic mapping sizes are not a prospective resource budget or RSS
measurement. Shared storage is reported once per context; the nine-region
capture totals must not be summed as though their shared references were private.

Use the recorded pre-provisioned toolchain and Python prefix. The normal build
directory is `build/stage17-s180-native/dev-gcc16`; sanitizer builds use
`build/stage17-s180-native/asan-ubsan-gcc`. Build targets are
`cpu_prefetch_stage18_pilot_layout_tool` and
`cpu_prefetch_stage18_pilot_layout_tests`. The normal regression selects
`^(analysis.stage18|runner.s180_plan_prepare_v1)`; sanitizer checks select
`^analysis.stage18_pilot_layout`. Reproduce the proof with:

```sh
python3 -B docs/evidence/stage18/LAYOUT-D412-20261130-01/reproduce_layout.py \
  --native build/stage17-s180-native/dev-gcc16/cpu_prefetch_stage18_pilot_layout_tool
```

[Source bindings](source-bindings.json) retain 21 exact approved/scientific and
historical S180 references. The [manifest](evidence-manifest.json) binds this
packet and the final implementation. No historical raw data was copied to this
PC; temporary synthetic metadata is removed by the tests.

Stage17 remains complete under its retained scoped descriptive result. Stage18's
next work is actual-source/resource integration and full-run/global-horizon
analysis, followed by repeated-block covariance/LOO sizing and measured complete
budgets. Source generation, clean-release qualification, independent review,
access/readiness and empirical pilot qualification are separate gates. The fixed
windows/recovery floor remains 26h41m20s, not an all-in ETA. No operational window,
qualification run, pilot or confirmatory experiment starts in this checkpoint.
