# Clean repaired native candidate passes generated-code and actual stand checks

Clean revision55f40650521ebe4e11378781437fccfcb3a29251 produces the optimized
6152256-byte worker, SHA256
ce27513bf1c623c63d807f3dedc9bad2d854b9e58819fd4c1e12507a9e6024f1.
Its runtime identity reports source_dirty=false. The existing full pinned
GCC16.1.1/compiler/runtime prefix and filtered pinned-binutils library path were
used; configure/build fetched no dependencies. The original frozen34247ce
source/build/image and historical evidence remain unchanged.

All eight original strict generated-code gates pass: queue, workload, timing,
storage, runner relax, runner combined, Q15 runtime and discovery. The separate
S180/formal audit also passes under both GNU and LLVM22, checking all20 actual
pilot and42 formal workers plus48 rejected machine mutants. Its six retained
report-binding tests pass. [Complete build/gate output](release-codegen.log).

Compared with34247ce, the only change under include/src and runner_main is
the cold `stage17_s180_input.cpp` parser. No measurement kernel source changes.
[Exact native-source difference](native-source-diff.patch).
The earlier repair proof preserves42 normal and42 ASan/UBSan native cases,
117 affected Python cases, static analysis and contract checks.

The candidate and exact build/codegen evidence were installed at a separate
protected software-only path `/opt/cpu-prefetch-s180-native-55f4065-1`.
On the actual stand, the original42141-byte bank metadata hashes to
ac2e67a71a68c58522875ba8d8b6ec2e69c10f0946f72e1c3256e095cd145859.
All108 retained file identities/epochs remain unchanged. The existing source
realization metadata checks and the repaired native successfully produce all180
read-only candidate layouts from the36 original counts/IDs/hashes.
[Actual stand result](stand-candidate-check.json).

This is software compatibility, not independent source provenance or hardware
qualification. No schedule payload was read for this check, no source was
regenerated, no hardware was written, no qualification/capture ran, and the
original failed operator still has MainPID0/NRestarts0. The live controller has
not been rebound to the repaired candidate or restarted. Continuation requires
an explicit finite retained-bank owner/window decision and its implementation.
Stage17 remains incomplete; Stage18 execution is unauthorized.

Verified redundant PC candidate transport/staging copies were deleted after
actual stand verification. The source, clean native build and all reports remain.
No research data was deleted. [Cleanup receipt](verified-pc-cleanup.json),
[verification summary](verification-summary.json).
