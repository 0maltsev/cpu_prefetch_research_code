# D434 — Raw context and worker boundary observations

D432 now records the existing MONOTONIC_RAW clock status/value around entered
context preparation, worker API calls and cleanup. Preparation/cleanup success
stays separate from ordered timing. A failed preparation-begin read prevents mapping;
a failed end read preserves actual mapping observations but stops dispatch. Cold
factory construction/destruction of unentered contexts adds no clock/mapping I/O.

Worker intervals identify the requested ordinal and whether dispatch occurred.
The last actual worker result has its own optional ordinal, so a failed next-begin
read cannot relabel earlier evidence. Failed worker-end timing withholds handoff
while preserving the actual native/checkpoint result. Successful-but-regressing
samples retain their original status and timestamp; an observed high-water value
checks order without clamping/replacing the samples. Clock failure is sticky.

Necessary cleanup always runs, including after failed cleanup timestamps, and visits
all contexts. Mapping cleanup results remain separate from timing status. Repeated
release/destruction uses cached samples and results; it never resamples or retries
failed cleanup. These observations remain in memory until the admitted controller
retains them through its normal custody path; no durability/exit claim is issued.

**All19 focused cases pass normally and under ASan/UBSan**, including six new
clock-fault cases. The final focused CTest runs take18.74s and79.87s respectively;
these are development-check times, not an experiment ETA. The full1440-slot scripted
matrix verifies3072 cold raw reads:192 preparation/cleanup reads and2880 worker
boundary reads. It retains all48 contexts and30 uses per context. Five D415 binding
cases, all ten native D428 cases and the cross-language checkpoint/join check pass
in both modes:34 distinct native cases plus the cross-language check, across17
registered checks per mode. Exact commands/images/scope are in
[verification](verification.json).

The first two build attempts rejected a dangling-else macro pattern in one new
GoogleTest assertion; explicit braces repaired it before test execution. Static
analysis then required an explicit retained-result presence check after the clock
helper call. The added guard fails closed on missing facts. Final changed-TU static,
format/protocol/schema-fixture/canonical checks pass, including483 implementation
schemas. All failed build/static records remain retained; none was a research run.

```sh
python3 -B docs/evidence/stage18/CLOCKS-D434-20261201-01/verify_packet.py
```

Proof kind remains **REAL_SHARED_MAPPINGS_AND_SEALED_TWO_EVENT_SOURCES_WITH_SCRIPTED_WORKERS**.
Anonymous mappings, protection/unmap, memfd seals, BE hashes and source loading are
real software operations. Memory placement/locking and successful workers remain
constructed. Test-only clock_gettime link wrapping delegates ordinary reads and
injects failed/malformed/overflowing/regressing reads for fault cases. The actual
D428 failed-checkpoint path still uses only a link-wrapped failed native envelope.
No physical capture, accepted source generation, MSR operation, stand command or
operational-window start occurs. Sanitizers check the owner algorithm with test
memory operations and existing worker paths; LeakSanitizer remains disabled under
the managed ptrace boundary. No new TSan qualification is claimed.

These timestamps bracket cold operations. A mapping is created inside preparation
and released inside cleanup; the conservative usable interval is preparation end
through cleanup begin, subject to ownership/physical checks. The worker bracket
includes preflight, private preparation, publication and checkpoint work. It is not
a latency sample or replacement for the original warmup/measurement/drain windows.
Read/order success does not qualify the accepted clock suite, physical lifetime,
whole runtime/memory or successful process exit. Operational MONOTONIC and raw
observation clocks remain distinct. The mapping-byte ceiling still excludes heap,
source vectors, private native resources and full RSS.

The context owner/header and its test/driver/CMake wrapper are deliberately extended;
original clock primitives, measurement loops, native worker, mapping, accepted
scientific selectors and Stage17 evidence stay unchanged and hash-bound. D433's
proposal/document/amendment bindings are unchanged: **no A/B profile is selected**.
This work does not implement a recovery order or treat “continue” as profile approval.
Tests remove their own temporary metadata, mappings and source descriptors only;
no research raw data is transferred/deleted. Changed local-document links are checked;
17 historical missing links in eight unchanged documents remain outside this change.

Stage17 is complete. Stage18 remains unlaunched and readiness BLOCKED. Next integrate
these observations into durable family/controller records. Native recovery/application
integration still needs an explicit D433 profile selection. Restricted analysis
access, full measured resource/time budgets, physical/native/source qualification
and exact release/readiness admission remain required.26h41m20s is still a fixed-
window/recovery floor, not a measured total ETA.

[Engineering decision](../../../decisions/0434-stage18-raw-context-and-worker-boundaries.md).
