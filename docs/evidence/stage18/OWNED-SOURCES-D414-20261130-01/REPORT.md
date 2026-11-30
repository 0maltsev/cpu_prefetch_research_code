# D414 — Live source ownership and native pair loading

The Stage18 source path now verifies the complete D413 bank, owns one immutable
warmup/measurement pair at a time, and loads its exact original bytes into owned
native vectors. All **144 pairs / 288 source slots** pass the complete synthetic
pipeline. **40 normal regression tests** and **nine ASan/UBSan tests** pass.
No research source generation, stand action, capture plan or measurement starts.

## Implemented boundary

The [before record](before.json) binds the missing runtime ownership bridge to
`037b4e1`. The new [Python owner](../../../../tools/stage18_pilot_owned_sources_v1.py)
anchors all 864 original stamps before actual D413 verification and checks them
again afterward. Reports cannot construct an owner; process/thread, observed boot
ID and fixed lifetime bind the live handle. It reserves the active pair before
I/O and refuses nested pairs. Capture-ordinal selection uses verified D411 source
membership, preserving both phases and all eight blocks/18 contexts.

Each pair is copied from exact originals into distinct read-only fully sealed
memfds. Only that pair is retained. All 144 pairs must fit the explicit payload
and vector limits before verification begins. The component checks the actual
FD limit against its pin/control allowances and the caller's requested reserve.
Fixed memory/kernel/control/process costs are excluded; this is not RSS or whole
resource admission. The owner lifetime fits the prospective ceiling and starts
no experimental operational window. [Decision and exact accounting](../../../decisions/0414-stage18-owned-source-pairs-native-loading.md).

The [native API](../../../../include/cpu_prefetch/runner/stage18_pilot_sources.hpp)
and [loader](../../../../src/runner/stage18_pilot_sources.cpp) check both descriptors,
extents, seals, windows, source/reserved aliases and aggregate memory bounds before
vector allocation. The unchanged generic BE loader checks every original byte,
hash, ordering and interval membership. Returning a shared owned value avoids
another full-vector copy through `Result::success`; owned values survive closing
borrowed descriptors and copying result handles.

The [dedicated CLI](../../../../tools/stage18_pilot_sources_main.cpp) reads only
bounded metadata and inherited FDs. It reserves metadata/executable/standard-stream
identities, bounds nesting and emits no deadline arrays. The live parent pins
the executable/input, bounds both pipes, validates request/provenance/report
bindings and confirms borrowed offsets before/after the child. Native loading
does not independently replay generation; only its live D413 parent supplies
that provenance. CLI vectors disappear on child exit; the reusable C++ value
is an owned-vector seam, not a prepared capture plan.

Cleanup runs on expiry, original changes and caller exceptions. It closes only
matching registered identities, leaves unrelated replacement FDs untouched,
checks surviving parent aliases and poisons an owner after incomplete release.
Inspection children terminate/reap before pair release. Arbitrary caller-created
children require separate whole-process supervision and are not covered by this
component's memory/release scope.

## Fresh verification

- [Normal regression](regression.log): 40 tests pass in **205.40s**, including all
  Stage18 suites and legacy S180 plan/provenance/owned-source tests. The new
  [integration suite](../../../../tests/test_stage18_pilot_owned_sources_v1.py)
  passes **14 cases** in **63.32s** in that run; it loads all 144 pairs and exercises
  scope/identity/boot/thread/deadline restrictions, budgets, descriptor limits,
  caller errors, partial pins, source mutations, replacement/dup aliases, sealed
  release, bad images/reports/metadata, offsets, timeout/output-bound termination
  and rejection of serialized ownership claims.
- [Eight native cases](native-tests.log) cover all 18 windows × eight blocks,
  golden BE values, descriptor-independent shared ownership, empty originals,
  validation of both descriptors before the first read, exact 72-byte versus
  71-byte vector budget, aliases, access/seals, hashes/extents and expired clocks.
  [Source](../../../../tests/stage18_pilot_sources_test.cpp).
- [ASan/UBSan](sanitizer-tests.log): all nine tests pass in **70.20s**, including
  all 14 integration cases and the eight native cases. LeakSanitizer is explicitly
  disabled at the repository's managed ptrace boundary; ASan/UBSan halt on errors.
  [Build](sanitizer-build.log).
- [Strict targeted clang-tidy](static-analysis.log) passes for all three new C++
  translation units; suppressed diagnostics are from non-user code. [Normal
  build](build.log), [native-test build](build-tests.log) and
  [format/protocol/schema-fixture/canonical checks](repository-checks-final.log) pass,
  including **459 implementation schemas**. Both
  [native input](../../../../config/schemas/stage18-source-pair-native-input-v1.schema.json)
  and [output](../../../../config/schemas/stage18-loaded-source-pair-v1.schema.json)
  validate in all 144 integration cases.
- GoogleTest label-list escaping was corrected after registry inspection. The
  [registered native run](registered-native-tests.log) preserves all four labels
  and the 60-second per-case bound; C++ source behavior is unchanged.

The initial [Python harness failure](python-tests.log) recomputed a child deadline
after freezing a slightly earlier pair deadline. The corrected caller reuses
`pair.deadline_ns`; limits are unchanged. [The 11-case corrected run](python-tests-frozen-deadline.log)
passes. Independent review found an FD handoff gap after a successful pin but
failed identity capture. The fix closes the unpublished transfer; fault injection
after either first or second pin verifies closure of every new descriptor. The
[13-case reviewed run](python-tests-reviewed.log) passes; final regression adds
the strict CLI refusal case. [Review](review.json). All diagnostic evidence remains.

## Reproduction and retained scope

[Reproduction](reproduce_owned_sources.py) passes actual D413 verification, live
ownership, sealing and native loading for all 144 pairs. Its
[compact proof](source-proof.json) records 288 loaded originals, 112 fixture events,
all pair descriptors released and the original parent FD count restored. The
semantic decoded digest is
`fbb6bea0a59754cd784015650fb8ffbbd25368f08da29297ebbcbe93f92f0f33`.
The [actual image bindings](native-images.json) identify development binaries only.

Positive byte tests explicitly substitute **tiny-rate SOFTWARE expectations**.
D411 replay, accepted generator, filesystem/seals and native decoding remain real.
No approved-rate research bytes are generated or claimed verified. These local
times and counts are software verification, not research data or campaign ETA.
Temporary source banks are deleted automatically; only compact reports/manifests
remain on the PC.

Build targets are `cpu_prefetch_stage18_pilot_sources_tool` and
`cpu_prefetch_stage18_pilot_sources_tests` in the recorded pre-provisioned
`dev-gcc16` / `asan-ubsan-gcc` directories. Reproduce with
`python3 -B docs/evidence/stage18/OWNED-SOURCES-D414-20261130-01/reproduce_owned_sources.py --native build/stage17-s180-native/dev-gcc16/cpu_prefetch_stage18_pilot_sources_tool`.
[Source bindings](source-bindings.json) preserve 18 scientific, generator, S180
and D411–D413 references from `037b4e1`; [the manifest](evidence-manifest.json)
binds this implementation and packet.

The global [document check](document-check.log) still has 17 pre-existing missing
links in eight unchanged historical documents; [the baseline comparison](document-baseline-check.log)
checks updated Markdown separately. Stage17 remains complete under its retained
scoped result. Stage18 still needs exact-count native layouts/capture integration,
remaining analysis, whole resource/time budgets, review/access, clean release
and readiness. No operational window, qualification, pilot or confirmatory
measurement is authorized or started by this checkpoint.
