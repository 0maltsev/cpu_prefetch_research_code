# D413 — Stage18 original-source provenance software

The separate verifier now covers all **288 supplied source slots across eight
blocks**. It authenticates D411, preserves the approved rates/windows/ancestry,
and checks supplied originals against complete accepted-generator replay. It
creates no research sources, live source owner, native input or execution ticket.

Final verification: **PASS**. All 14 focused cases pass in 38.193 seconds; all
31 Stage18 and legacy-source CTest suites pass in 155.09 seconds.

## Implementation and acceptance

[Before](before.json), D411/D412 supplied declarations and ceiling layouts only;
the historical S180 provenance entry was fixed to 36 sources and its old blueprint.
The new [Stage18 verifier](../../../../tools/stage18_pilot_sources_v1.py) reuses
the unchanged per-source Philox/Decimal80 and filesystem primitives through a
separate complete-bank contract. [Engineering decision](../../../decisions/0413-stage18-original-source-provenance.md).

All expectations come from complete approved D411 replay. Generator duration
uses D411 `duration_ticks`, preserving the absolute source origin/endpoints.
Rates are reduced exact events/picosecond; block master seeds, phase-specific
seed/parent/namespace IDs and WARMUP/PILOT roles remain distinct. Original binary
format stays big-endian `SCHEDULE-ABS-U64BE-v1`.

Before opening originals, the verifier snapshots controls and checks all 288
coordinates/count ceilings, unique identities/paths, exact `8N` binary extents,
576 metadata extents and separate aggregate binary/metadata budgets. Per-source
verification checks original hashes/self hashes, semantics/ancestry/rate,
complete original and decoded hashes, and the first excluded terminal draw.
Rehashed truncation still fails. Empty warmup and measurement sources remain
retained, without implying native or statistical acceptance.

A local reader bounds JSON nesting before the inherited parser, which rejects
duplicate keys and floats. File identity/mode, symlink/inode alias checks and final
whole-bank readback remain mandatory. Derivation IDs are globally distinct and
bounded to 256 UTF8 bytes before replay. Only then, after a final deadline check,
does the detached result bind exact counts/hashes under the
[strict schema](../../../../config/schemas/stage18-pilot-source-provenance-v1.schema.json).

The report explicitly distinguishes replaying the generator from writing new
artifacts. It is **point-in-time evidence**, not ongoing source ownership.
Native source preparation, exact-count layouts, namespace freshness, randomization
and seed-role provenance, hardware, complete resources/time and execution remain
unqualified. No S180 implementation or approved scientific bytes change.

## Fresh software verification

- [Focused tests](focused-tests-reviewed.log): 14 cases pass. The initial
  [12-case pass](focused-tests.log) predates the final alias/ID regressions.
  [Tests](../../../../tests/test_stage18_pilot_sources_v1.py) cover all 288 slots,
  exact actual D411 expectation projection, all eight seeds/18 windows, approved
  rate rejection, zero-count preservation, preflight refusal before original I/O,
  byte budgets, rehashed corruption/truncation, role/rate/seed/endpoint/hash changes,
  cross-block substitution, hard links, duplicate derivation IDs, deep/duplicate/
  float JSON, expired deadlines, symlinks and final source-change readback.
- [Broader regression](regression.log) includes all Stage18 suites and the legacy
  S180 native-plan, original-source and owned-source suites.
- [Format/protocol/schema-fixture/canonical checks](repository-checks.log) pass,
  including all **457** implementation schemas. The new result validates against
  its strict schema. Production changes are Python plus schema/test registration;
  native code and memory/concurrency behavior are unchanged, so there is no new
  native sanitizer target in this slice.
- [Independent review](review.json) found that inherited metadata allowed an ID
  longer than the new output contract. The local byte guard fixes it; tests cover
  ASCII 256/257 and UTF8 256/258 bytes. An
  [in-memory mutation](reproduce_review_mutant.py) removes only that guard;
  [both oversized-ID refusals fail as expected](review-mutant.log), demonstrating
  that the regression detects the reviewed defect. Production code is never
  modified by that diagnostic. Final source review finds no further material gap.

The mutation transcript is retained exactly, including unittest's progress-line
trailing space. Its one `.gitattributes` exception leaves source whitespace checks
and all other evidence rules unchanged.

## Scope of the fixtures

Positive byte tests use **explicitly substituted tiny-rate expectations**, with
disjoint SOFTWARE identities. D411 replay, the accepted generator, byte/hash
checks and filesystem operations remain real. Separate unpatched tests verify
all approved expectations and reject the tiny-rate bank through the public path.
No approved-rate research bank is generated or claimed verified.

The [reproduction script](reproduce_sources.py) produces a
[compact fixture proof](source-proof.json): 288 originals contain 112 events /
896 binary bytes and 800,731 metadata bytes. Empty counts remain in 135 warmup
and 97 measurement sources. The path-independent semantic bank digest is
`10aad045daf068b8d9735265cd249901b6c9b70798e72f6c5d0ab6301dcbc23a`.
These values characterize the software fixture only, not research observations
or a prospective campaign budget. Temporary banks are deleted automatically;
only this report, manifests and compact proof remain on the PC.

Use the pre-provisioned runtime/toolchain from the existing native build directory.
The focused command is `python3 -B tests/test_stage18_pilot_sources_v1.py`; the
registered CTest is `analysis.stage18_pilot_sources_v1`. The regression selects
all `analysis.stage18*` plus `runner.s180_plan_prepare_v1`,
`runner.s180_source_provenance_v1` and `runner.s180_verified_sources_v1`.
Run `python3 -B docs/evidence/stage18/SOURCES-D413-20261130-01/reproduce_sources.py`
to reproduce the compact software proof.

[Source bindings](source-bindings.json) preserve 15 approved-method, generator,
legacy and D411/D412 references unchanged from `eb60b8b`.
[The manifest](evidence-manifest.json) binds the packet and changed sources.
The global [document check](document-check.log) retains its 17 pre-existing
missing links in eight unchanged historical files; the
[baseline comparison](document-baseline-check.log) separately checks updated links.

Next: same-process source ownership/sealing and exact-count native integration,
then whole-resource/operational budgets and remaining full-run analysis. Stage17
stays complete under its retained scoped result. Stage18 readiness remains
blocked; no source author, stand command, clock/Q15 qualification, operational
window, pilot or confirmatory measurement starts here.
