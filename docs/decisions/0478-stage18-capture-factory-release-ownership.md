# D478 — Capture-definition ownership for the optimized release build

The first clean-checkout GCC 16.1.1 Release (`-O3 -DNDEBUG`, warnings as errors)
build reproduces an array-bounds diagnostic when the capture-definition factory
passes a raw new definition directly into shared_ptr and Result::success. The
reported 24-byte allocation belongs to a shared_ptr control block; the diagnostic
then attributes destruction of the much larger State to that allocation. Debug
and ASan/UBSan checks alone had not exposed this optimized-build blocker.

Hold the newly constructed definition in unique_ptr until constructing its const
shared_ptr owner. Preserve the private State, validated metadata, spans, layouts,
source identities, profiles and allocation-failure cleanup. This makes the cold
ownership transition explicit and resolves the reproduced optimized diagnostic.
No warning is disabled, build flag relaxed, hot-loop operation added or experiment
setting changed. This is an engineering ownership/build fix, not a scientific
amendment or a claim about an upstream compiler defect.

The full optimized production worker build now succeeds with the original strict
flags. All five existing capture/source/lifetime cases pass normally and with
ASan/UBSan; targeted clang-tidy/format/whitespace checks pass. No measurements or
stand commands run in this slice. The optimized reproduction checkout contains
the test patch, so this build proves compilation only. Its earlier configure-time
source_dirty=false metadata is stale after patching and supplies no clean-release
credit. Re-check actual Git cleanliness, configure and rebuild the committed fix
before using it for production-worker pre-start tests or later release admission.

Next complete the owned sealed pre-start process boundary and fixed outer stand
supervision/admission, then measured whole-programme time and exact release/physical
qualification. All actual measurement/execution/source authority remains false.
Stage17 is complete and stays untouched; the accepted 360-capture demo and four-day
ceiling remain unchanged, targeting data before 10 December 2026 Europe/Moscow.
