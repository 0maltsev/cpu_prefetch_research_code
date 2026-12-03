# Approved demo clock policy implemented; clean native component verified

D519 records the owner's explicit acceptance of D518 and request for one
runtime05 attempt. This is a prospective exploratory method change, not a
demonstrated repair of the physical far-clock uncertainty. Neither D517
transport candidate is adopted. The production exchange header remains
SHA25639dcce3a9b8ced9ecba94d01b4c4b0cebca82ea24c610965b5cce79c830b9d08.

## Explicit policy and retained strict outcomes

The named CLOCK-QUAL-LMRV2-DEMO-ONLY option accepts interval width<=500000ps,
containment within[-250000,+250000]ps and doubled-midpoint range<=200000ps.
All original counts, per-core limits, reader, sampling, transport and pacing
remain. The original strict overloads and raw-v1 bytes remain the default.
Both policies evaluate the same captured observations after sampling.

Only the exact CLI suffix `--output PATH --clock-policy CLOCK-QUAL-LMRV2-DEMO-ONLY`
selects new raw-v2 output. It includes numeric thresholds, original counts,
actual directional intervals/spans/ranges and both strict and selected outcomes.
The Python validator independently recomputes widths, midpoints, ranges,
count/span/causality gates and both verdicts. Duplicate keys, floats/nonfinite
numbers, noncanonical bytes, wrong policies and forged outcomes reject. Genuine
well-formed failed observations remain representable without qualification.

Runtime05 has its own namespaces, source reservation/5, Q15 authorization/6,
profile/plan/2 and clock receipts/proof/2. All old schema files remain readable.
Protected profile, config, plan, helper invocation and live proof bind the same
policy. Execution/finalization metadata/2 retains actual uncertainty, strict
failures and the outcome-informed policy disclosure. No continuous250ns latency
error guarantee, numerical correction or confirmatory/deployment claim is made.

## Native verification and clean Release

Clean native source: `8cf26350b295f586ce94576b288a1cf131609770`.
The detached checkout is clean before and after the Release build; generated
metadata matches this revision, GCC16.1.1 and Release. The helper is544752bytes,
SHA256143a06baa1b5c1243a5bcc83ae42c9cbc2df28ac1953a53d010c4e47f5ae5270.
Its separate SOFTWARE clock endpoint is30400bytes,
SHA256abff3fbe81c91f7b77ee8c3651d2b3466a016dc386384544a4ddcf9aadc7acab.
Thirteen other production images retain their qualified aaac33b7 bytes.

- Native30 pair and19 timing cases pass normally, with ASan/UBSan and with
  TSan, without findings. Main independently reruns all49 in each mode and
  verifies stable source hashes. A separate12-condition fixture matrix passes
  normally and with ASan/UBSan. LeakSanitizer is disabled under the documented
  managed ptrace boundary.
- Cases cover exact inclusive limits and one-picosecond rejection, unchanged
  strict defaults, invalid policy/CLI rejection before hardware, unchanged
  count/span/causal gates, dual views without resampling, unchanged raw-v1
  golden bytes, failed raw retention and bounded extreme-value serialization.
- Clean Release49/49 cases and software-only self-test pass. Strict GNU2.47
  and LLVM22.1.6 timing checks pass11 operations, six source mutants and three
  machine mutants. All35 release-packet artifact hashes verify.

Initial software codegen setup failures are retained: testing-OFF conflicts
with existing package targets, and an old private libm conflicts with the host
Python. Enabling existing testing targets and using only the provisioned
toolchain library directory fixes the verifier environment; no CMake or stand
configuration change is made. The endpoint's initial unordered JSON is corrected
to match actual production canonical output before sealing the native commit.
Code/config whitespace checks pass. Hash-bound raw build records preserve their
original trailing whitespace/blank final lines, so whole-packet whitespace
checking reports those four evidence locations; they are not reformatted.

## Python integration and remaining stand gates

Local normal/debug checks pass core92, clock33, Q15 40 and finalization12 cases.
Execution18 passes in debug; three normal exit-race regressions pass after
test-only acceptance of the kernel's FileNotFoundError when an intentionally
exiting SOFTWARE peer disappears. Cleanup/prefix/restoration assertions remain.
Initial failed logs remain retained. Main independently checks policy,
namespace, plan, admission and service cases; protocol-check passes all three
snapshots and519 implementation schemas.

Some local process compositions use explicit interpreter/procfs fixture mappings;
they do not establish actual stand identity. The stand check therefore runs
33 commands: full core/clock/Q15/policy/family suites plus focused changed
execution/final-report cases in normal/debug, protocol, helper self-test and
actual private-loader resolution. Full local execution/finalization regressions
are retained without repeating every unchanged case on the stand.

Root software checks, protected installation, actual no-Window admission and
a disclosed complete ETA still precede the requested once-only launch. Fresh
near/far clock qualification, Q15 and exact execution admission precede
experimental collection. No hardware qualification, new Window or experiment is
claimed by this packet. The180-setting/360-capture matrix, original source bytes,
96h cap and first-failure stopping remain. Stage17 is not rerun.
