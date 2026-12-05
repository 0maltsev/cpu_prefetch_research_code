# D529 — Q15 clock-path preparation

Runtime11 stopped before collection with one H0 regular-stream minor fault;
no execution admission or capture occurred. Its72 source replays and selected
CLOCKv3 pairs passed; normal root restoration is verified. Runtime11 did not
sample a fault address. The same9fc6e444 runner passed Q15 in runtime10; no
physical fault attribution for runtime11 is claimed.

A hardware-free SOFTWARE diagnostic links the actual clean9fc6e444 Q15 runtime
and traversal archive. Placement/residency and PMU observations are scripted;
Linux fault snapshots, CPU and RAW clocks are real. Its ioctl calls use invalid
fd-1 and it opens no PMU event, binds no CPU/NUMA and changes no MSR. Eight fresh
stand processes each show regular minor2/major0 and pointer minor0/major0.
All-fault perf traces locate the regular faults inside the first RAW-clock call:
libc clock_gettime text, then a vDSO read from vvar. A separate clock-only check
that prepares the shared clock path first reports no RAW-clock fault.

[D529](../../../decisions/0529-stage18-q15-clock-path-preparation-and-twelfth-attempt.md)
adds one checked, discarded RAW-clock read after the existing counter reset and
before the first fault snapshot. Setup failure closes exactly once and fails.
The original two recorded times, two fault snapshots, CPU observations, single
prime/counted traversal and one event lifecycle remain. Counted clock, enable and
disable faults still contribute and independently deny qualification. No fault
subtraction, threshold change, counter correction, extra probe or retry occurs.
D528's540s parent checkpoint accounting and original native deadlines remain.

The old-source10-case fault-window regression has six intended failures and four
passes. Final27 native tests pass normal, ASan/UBSan and TSan (81 executions),
without final findings, failures or disabled cases. The added end-clock error
case verifies one enable/disable/read/close and no repeat. Distinct scripted
setup/begin/end times prove the discarded observation is not recorded as begin.
The frozen source is a466e07cadcb6d97fff33632ff6d464d3aef08db. A second SOFTWARE
diagnostic linked against its clean Release libraries reports zero minor/major
faults in both probes for all eight fresh stand processes. Recorded traces show
the preparation read before both original bracketing observations. These checks
are SOFTWARE evidence, not live qualification or empirical research results.
See diagnostic/verification-v2.json and software/ for exact evidence.

Integrated Python checks pass140 normal and140 dev/debug-allocation cases.
Protocol validation passes three immutable snapshots,54 artifacts,12 authoritative
hashes and528 implementation schemas; fixture/canonical checks pass. Runtime12
adds nine runtime11 history capsules plus reservation to96 prior epochs (106),
keeps its existing empty native directory and absent controller/exit/final,
and leaves seven Store transaction directories empty. All previous helpers and
failed raw bindings remain. Namespace12 uses authority13/source permission12;
profile5 keeps runner/worker/legacy/clock revisions distinct. The independent
publication worker e203ea50, clock helper5f7b1e85 and eleven aaac33b7 components
remain unchanged. The clean GCC16.1.1 Release passes27 Q15 tests, all16 strict/actual generated-code reports, including the extra exact-ELF Q15 audit under both disassemblers. Runner SHA256 is `d09268d1db1a3a7a5e9655b952e5b7ac8efe82fd0d49dc8a2fe7580cad84e78e` (6161504 bytes); its fixture SHA256 is `b0557d5ffd3db56c621188f45a30a12483ac5310ba6e82b4fb03173f8b096cdc` (637480 bytes). Clean source is verified before and after the complete qualification. No runtime12 Window has started.

Exact stand SOFTWARE checks, protected admission, actual no-Window check, arming
and complete calendar estimate precede one requested RUN. Retain all180 settings,
two blocks/360 captures, original72 source bytes with independent replay,5s/1s
windows, original rates, CLOCKv3 with strict verdicts retained, zero-loss/integrity/
custody gates,5TB quota/reserves, finite323120s service budget inside96h, and the
9 December21:00UTC target. First failure stops/restores; no automatic retry,
low-count extension, failed-data deletion or Stage17 rerun. Raw stays on the stand.
Stage17 is historically complete; Stage18 remains incomplete.
