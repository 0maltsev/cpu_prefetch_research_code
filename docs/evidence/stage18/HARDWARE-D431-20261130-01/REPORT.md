# D431 — Fixed Stage18 hardware transition/restoration adapter

The new native library binds the1440 immutable exact definitions, declaration and
request hashes, complete original prestate and accepted CPU set. It follows all16
frozen hardware plots through the unchanged fixed Linux MSR backend. Creation is
cold. Entry observes CPU identity before device access, verifies the full baseline,
and preserves all non-treatment bits. H0 performs no writes; H1 applies the existing
mask. A fresh control per plot prevents cumulative readback vectors from being
mistaken for that plot's observations.

Every entered plot retains its successful application prefix. Restoration handles
all possibly touched CPUs in reverse order, then reads every original CPU through
the independent read-only path. Errors preserve actual values or explicit unknowns;
final successful reads cannot override an earlier restoration failure. First
restoration attempts are cached, including failures: repeated calls/destruction
add no MSR retry. Destruction of an active plot attempts its first necessary
restoration. Any failed entry/order/restore blocks the next plot permanently.

The adapter supplies no dispatcher, CLI, source generation, workload capture,
recovery sleep/order, scientific gate, original-window reset or authority. A caller
must authenticate release, readiness, access and the original operational window
before entering hardware. Per-plot records are in-memory observations, without
clock stamps, durable custody or native/controller exit proof. The library is
single-threaded and synchronous device I/O remains outside independent watchdog
qualification. This component is ready for backend integration, not stand admission.

The first build exposed the repository Result type's copy-based success API; a
move-only return was replaced with a shared handle to a noncopyable control and
stable owned state. Initial18-case normal tests passed. Static analysis requested
explicit optional guards and explicit unknown-value retention in the reader catch;
both are repaired, with no remaining project findings. The first sanitizer wrapper
hit its90-second harness bound without a sanitizer diagnostic. The new software-
test limits are240seconds inside the wrapper/300seconds in CTest, and timeout
handling now preserves partial subprocess output. No experiment limit changes.

Review also found that the underlying generic hardware plan permits partially
disabled baseline values. Stage18's existing D425 H0 contract requires all treatment
mask bits zero. The [focused regression](h0-gap-reproduction.log) reproduces the
adapter's wrong acceptance before the guard, with no hardware I/O. The adapter now
rejects that baseline before entry. The final suite has19 cases; its accepted
normal and ASan/UBSan results, image/request identities and compatibility counts
are recorded in [verification](verification.json). **All19 adapter cases pass in
both modes**, together with the17 controller and five platform cases. Formatting,
483 implementation schemas, fixtures/canonicalization and changed-TU static checks
pass. The final adapter CTest invocations take24.65s normally and136.32s under
ASan/UBSan; these software-test durations are not an experiment ETA.

Tests exercise all16 fixed plots, complete nonzero high-bit baselines, all1440
metadata definitions, cross-capture mismatch, invalid CPU order, unknown/mismatched
CPUID, baseline drift, duplicate entry, partial and ambiguous writes at each CPU,
apply/restore/independent read errors, close failure, terminal prefixes and cleanup.
Five unchanged platform-control tests and17 D427 controller tests also run normally
and under ASan/UBSan. The initial combined selector included a nonexistent legacy
q15 prefix; the actual five Q15WholePlotControl tests are recorded in separate
successful runs. No omitted test is counted from the incorrect selector. The six changed documents
have no missing local links; the global document check retains17 preexisting
missing links in eight unchanged historical documents.

```sh
python3 -B docs/evidence/stage18/HARDWARE-D431-20261130-01/verify_packet.py
```

Proof kind is **FIXED_LINUX_HARDWARE_ADAPTER_WITH_LINK_WRAPPED_CPUID_AND_MSR_IO**.
The real adapter, registered model/CPU mapping, whole-plot control and fixed Linux
open/read/write/close logic execute against linked SOFTWARE syscall/CPUID responses.
No physical MSR device is opened or stand command executed. Sources are metadata-
only dummy hashes/two-event counts, without original payloads or accepted source
generation. These checks are software correctness evidence; they establish no
physical hardware state, empirical observations, scientific sufficiency or all-in
runtime/memory qualification. LeakSanitizer stays disabled at the managed ptrace
boundary; address/undefined sanitizers halt on errors. No new TSan claim is made.

Original platform/MSR implementations, Stage17 evidence, approved design and immutable
scientific snapshots stay unchanged. Failed build/review/timeout/regression records
are retained. Tests remove their own temporary metadata only. No research evidence
is transferred/deleted and the seven-day operational window remains unstarted.

**Stage17 stays complete; Stage18 stays unlaunched and readiness BLOCKED.** Next:
shared-context and approved recovery integration with D427/D428 and D429/D430
custody, restricted access, measured complete resource/time budgets and independent
release/readiness admission.26h41m20s remains a fixed-window/recovery floor, not an
all-in estimate.

[Engineering decision](../../../decisions/0431-stage18-fixed-native-whole-plot-hardware-adapter.md).
