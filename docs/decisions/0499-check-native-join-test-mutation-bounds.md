# D499 — Check the native join fixture's corruption offset

The new strict Release build rejected unchecked `bad[offset]` in the malformed
record cases with `-Werror=array-bounds`. Preserve the compiler flags, warnings,
golden bytes, mutation offsets and native implementation. Use `bad.at(offset)`
so fixture bounds are checked before injecting the same malformed byte.
The intended producer fixture has128 bytes and the five offsets are0..120.
An invalid fixture now fails explicitly instead of permitting an unchecked write.
No production queue, joiner, observation, codec or measurement code changes.

Compile the repaired test with the exact native Release compile flags captured
from the clean build, against its actual native join library. It passes all26
checks. Compile the same test and actual join implementation with ASan/UBSan;
all26 checks pass without findings. LeakSanitizer remains disabled under the
managed boundary, as required by the repository's sanitizer policy.
The original compiler failure and exact old/new source delta are retained.

This verifies the repaired test independently before updating the clean native
checkout. It supplies no clean native release, physical qualification or execution
authority. Repeat the original native target after the recorded source update.
The separate standalone pre-S180 formal checker also cannot classify combined
pilot/formal roots correctly; D320 already defines the applicable S180 audit
which retains all42 original formal roots and adds20 pilot roots under both
disassemblers and all original mutants. Do not edit that historical classifier
or omit its required formal coverage from the current scoped release.

[Verification](../evidence/stage18/NATIVE-JOIN-TEST-D499-20261202-01/REPORT.md).
