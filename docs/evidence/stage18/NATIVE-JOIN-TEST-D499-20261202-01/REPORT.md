# D499 — Release verification fixture repair

The native join malformed-record test now checks the mutation offset with
`at()` before changing the same byte. Its producer fixture is128 bytes and
the five offsets remain0,8,40,112,120. No production code, expected bytes or
negative coverage changes. The initial strict compiler diagnostic is retained.

The exact captured Release flags (`-O3 -DNDEBUG` and all original warning/error
flags) compile the repaired test against the actual clean native join library.
All26 checks pass. The same test plus actual join implementation pass all26
checks with ASan/UBSan and no findings. LeakSanitizer is disabled under the
managed ptrace boundary. `runs.json` records commands, source hash,
exit statuses and log hashes; `original-test.cpp` preserves the old source.

This is a test-only fix, independently verified before the clean checkout is
updated. The original CMake native test target must pass after that update.
No scientific source generation, clock sampling, physical qualification,
Window or experiment occurred. Stage17 remains complete.

Other current release checks include the D320 S180 audit of all20 pilot and42
preserved formal workers. The old standalone formal target predates pilot roots;
its duplicate-identity failure must remain disclosed and cannot be relabeled as
a passing old-scope gate. Current qualification must consume the separately
scoped S180 report and its complete42-root formal coverage. Fixed service
assembly, complete measured admission and exact stand qualification still
precede Stage18 collection.
