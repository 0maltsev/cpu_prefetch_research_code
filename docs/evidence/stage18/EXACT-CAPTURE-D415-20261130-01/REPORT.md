# D415 — Exact-count layouts and owned capture definitions

The separate Stage18 adapter now binds exact original source counts to all
**1,440 capture layouts / 48 shared contexts**, and prepares native capture
definitions that own their metadata and decoded source vectors. **46 normal
regression checks and seven ASan/UBSan checks pass**, including 13 integration
cases and five native cases. No stand command or research measurement occurred.

## Contract and implementation

The [before record](before.json) identifies the missing bridge at `d0f67ab`.
[D415](../../../decisions/0415-stage18-exact-count-owned-capture-definitions.md)
records this engineering decision under the unchanged D402/D406 approval.

The [Python adapter](../../../../tools/stage18_pilot_exact_v1.py) accepts a live
D414 owner, replays the full D412 request and overlays all 288 exact bindings.
The [native family parser](../../../../src/runner/stage18_pilot_layout.cpp)
validates the complete original ceiling request before applying exact counts.
Explicit policies either preserve requested capacities or set attempts and both
raw capacities to `max(1,N)` within the original bounds. Source counts stay `N`;
windows, polls, drains, pairing, whole plots and all settings remain unchanged.
Empty measurement sources retain their ten rows with explicit incompatibility
and no layout; an empty warmup stays empty, with one unused capacity slot.

The [capture API](../../../../include/cpu_prefetch/runner/stage18_pilot_capture.hpp)
owns prestate/path metadata and loads sealed originals internally through D414.
Shared ownership avoids copying whole decoded vectors through a result. Binding
a caller-owned shared arena checks its complete saved context, placement and
layout, including for ring packages. The bound handle retains metadata/vectors;
the arena must outlive it. Plan access revalidates the context. The component
does not map arenas or start workers.

The [dedicated CLI](../../../../tools/stage18_pilot_exact_main.cpp) computes a
whole family or prepares the ten templates sharing one live source pair,
sequentially releasing each. Its templates have no shared arena and disappear
when the inspection child exits. Positive shared-arena binding is tested through
the C++ API with synthetic placement operations. Neither path admits execution.
Generation provenance belongs to the live D413/D414 parent, not the native report.

## Fresh evidence

- [Normal regression](regression-reviewed.log): **46/46**, 326.42 seconds,
  including all Stage18 checks and the selected legacy S180 checks. The new
  [integration suite](../../../../tests/test_stage18_pilot_exact_v1.py) has
  **13 cases**: both capacity policies, complete matrix/schema checks, ten-template
  near/far pairs, empty phases, catalog corruption, unchanged ceiling guards,
  ownership restrictions, invalid reports, expiry and child cleanup.
- [ASan/UBSan](sanitizer-tests.log): **7/7**, 461.83 seconds, covering the same
  13 integration cases, five native capture cases and the existing layout-bounds
  suite. LeakSanitizer is disabled under the managed ptrace boundary; both
  sanitizers halt on errors. [Build](sanitizer-build.log).
- [Native cases](../../../../tests/stage18_pilot_capture_test.cpp) cover all
  five packages, metadata/vector lifetime after original storage and descriptor
  release, full shared-context matching, source substitutions/reserved aliases,
  and rejection of inline/live sources, empty measurement or conflicting placement.
- [Targeted clang-tidy](static-analysis.log) passes all four affected translation
  units; its 173 suppressed warnings are in non-user code. The final
  [normal build](build-reviewed.log) and
  [format/protocol/schema-fixture/canonical checks](repository-checks.log) pass,
  including **463 implementation schemas**. The four new strict schemas are
  exercised against actual family and template input/output.
- [Legacy replay](legacy-layout-replay.json) reproduces D412's exact canonical
  ceiling-report digest
  `d2f134f483c95c56c54a3f3a8d3ed748cecf95c4a4addb0ed73e37068e5587fe`.
  Its native parser is intentionally extended; the old public entry retains
  its strict schema/basis. [Compatibility record](compatibility.json).

[Independent review](review.json) found missing output-region accounting, a
final owner/deadline recheck, timeout normalization and a positive shared-context
size guard. All four are repaired and covered by mutation/lifecycle regressions;
the reviewer reports no remaining findings within scope. Initial diagnostic
logs are retained: [test compilation](native-test-build.log) failed on explicit
`string_view` to `string` fixture construction and was
[corrected](native-test-build-fixed.log); the first
[Python fixture](python-tests.log) used a non-reduced rate and was corrected to
`1/(5*10^11)` events per logical picosecond. No scientific input was changed.
The intermediate [nine-case run](python-tests-reduced-rate.log) passed before
the final review regressions were added.

## Reproduction and limits

[Reproduction](reproduce_exact.py) creates tiny, disjoint software originals using
the unchanged accepted generator. Only expected-rate mapping is substituted:
**two events per second**, not the approved research rates. Actual original
verification, ownership, sealing, native loading, complete layouts and templates
remain exercised. Temporary source banks are removed on context exit.

The [compact proof](exact-proof.json) records **18,974 original fixture events**,
all 1,440 compatible layouts, 48 contexts and ten source-bound templates. Fixture
logical raw capacities are 1,399,848,960 bytes when preserved versus 88,913,600
bytes when tightened. These are synthetic logical-byte comparisons, not a stand
memory budget or a campaign ETA. Image hashes bind development binaries only;
[image records](native-images.json) grant no clean production release status.

[Preserved bindings](source-bindings.json) verify the approved selector/method
and 24 unchanged scientific or earlier implementation files against `d0f67ab`.
Stage17 evidence and implementation remain unchanged. The global
[document check](document-check.log) still reports 17 pre-existing missing links
in eight historical documents; their unchanged bytes and all modified/new
document links are checked in [the scoped result](document-scope.json).
[Verification arguments](verification.json) and the
[manifest](evidence-manifest.json) bind these results;
`python3 -B docs/evidence/stage18/EXACT-CAPTURE-D415-20261130-01/verify_packet.py`
checks the packet without generating sources or contacting the stand.

Next implement full-run/global-horizon analysis and covariance/LOO sizing, then
integrate actual shared arenas, complete controller/process supervision and
resource/runtime qualification. Approved-rate original sources, complete storage
and time budgets, independent review/access, a clean production release and
readiness remain pending. The fixed-window/recovery floor is still 26h41m20s,
not an all-in ETA. No operational window or collection has begun.
