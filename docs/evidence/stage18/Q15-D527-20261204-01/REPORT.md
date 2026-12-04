# D527 Q15 setup-boundary repair and verification

Runtime09 stopped in H0 Q15 with one regular-stream minor fault, before any
collection. Source replay72/72 and both selected CLOCKv3 pairs had passed;
root restoration passed. The exact physical page responsible for that one
fault is unknown. Its evidence is retained under the original runtime09.

The demonstrated implementation defect is separate and reproducible: fault
snapshots started before counter creation/reset. The frozen D055 decision
bundle explicitly requires conservative snapshots around enable/traversal/
disable. [D527](../../../decisions/0527-stage18-q15-counter-setup-boundary-and-tenth-attempt.md)
records the conformance repair: move the same single open/reset before the
first fault/time/CPU observation; preserve enable/traversal/disable, second
observations and read/close. An observation failure after setup now closes
the descriptor exactly once. No added prime/pass/event, retry, correction,
count change, allocation in traversal or fault-gate relaxation is introduced.
The diagnostic time boundary follows the specified counted bracket and is
not an empirical acceptance criterion. No claim is made that the precise
runtime09 faulting page has been identified or that another run must pass.

Six deterministic injected-backend regressions execute against the old source:
five fail as intended for extra setup faults/order and changed setup lifetime;
the unchanged counted-fault rejection test passes. Final22-case target passes
normal/ASan-UBSan/TSan:66 executions, zero final findings/skips. It verifies
setup-fault exclusion, positive minor/major enable/disable fault rejection,
pre-count observation error cleanup, exact one-event lifecycle and all three
residency observations. The initial ASan finding in the new test fixture's
trace lifetime is retained; declaration-order correction required no production
change, and all three modes pass afterward. These are SOFTWARE checks with
fake backends, no real PMU/NUMA/MSR/qualification or scientific measurements.

Native source is sealed as9fc6e444ac38d9b8c2d7bbf1996956269dd51f84. The clean
GCC16.1.1 Release passes22 native tests, all15 required generated-code reports
and one additional actual-runner Q15 audit. The6,161,400-byte runner SHA256 is
`c8e8e077ea182bee82dafbc84cf0a27d7e324e684a446c115cb879dfc7e6101a`.
The590,848-byte Q15 SOFTWARE fixture SHA256 is
`da99f0ef029318d2bf1474c35d4f73605327afe09b06a910c0b144b00b675162`.
The additional whole-ELF audit initially parsed past a C symbol into following
C++ template functions. Its rejection remains. Restricting disassembly to exact
ELF symbol extents makes the unchanged original positive/mutant rules pass under
both disassemblers. No production code or acceptance rule was changed for this
reader ambiguity. The first extent-reader call also lacked the LLVM toolchain
library path; the documented provisioned path fixes that tool launch. The
separate reader/commands, initial rejection and final bounded report remain.
Clean native source is verified before and after qualification. The production
publication worker remains its independently qualified e203ea50 bytes;
clock helper remains5f7b1e85; eleven other components remain aaac33b7.
Profile5 and execution-admission5 separately bind runner/worker/native/clock
lineages; Q15 uses the new runner, collection uses the existing worker.

The runtime10 namespace/config and admission/history suites pass242 focused
normal/debug Python cases. Protocol validation passes3 immutable snapshots,
54 artifacts,12 authoritative hashes and526 implementation schemas. Candidate10
changes only identity and budget evidence binding from09; all numeric budgets,
settings, method and rates remain. The new history gate adds nine exact09
capsules and reservation to the existing60 epochs:70 total. It retains09's
empty native directory, absent controller/admission/final, empty Store
transactions, failed Q15 and verified restoration, without adopting closed owners.

A single requested runtime10 remains prospective. Exact SOFTWARE41 stand
checks, protected installation, actual no-Window admission, arming and complete
calendar ETA precede one RUN. Keep all180 settings/two blocks/360 captures,
original72 runtime04 sources with fresh independent replay,5s warmup/1s
measurement, approved clocks and original strict verdicts, all correctness/loss/
control/custody gates,5TB stand-only archive quota/reserves,323120s finite
service allocation inside96h,9 December21:00UTC target and first-failure stopping.
No automatic retry, top-up, source redraw or Stage17 rerun. No runtime10 Window
has started at the preparation stage recorded by this packet.
