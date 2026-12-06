# D496 — Cumulative qualification deadlines and bounded child cleanup

Clock-near and clock-far now accept separate original cumulative cutoffs while
the later shared qualification deadline remains available to Q15. A late capture,
cleanup or durable publication stops the family; it cannot start the next pair
or mint a live completion. The original qualification counts, limits, scientific
method and four-day Window remain unchanged. Stage17 remains complete.

Review found a related P2: the historical supervisor's deadline parameter does
not terminate its fail-stop wait loops. The demo now uses D490's bounded
held-leader cleanup for both clock and Q15 helpers. It captures the actual leader
identity immediately after spawn and clips cleanup to the original cutoff.
Unconfirmed cleanup retains the original lease/process/pidfd and fails the
platform. A new transport rejects before acquiring that held lock. It cannot
claim restored hardware or release uncertain ownership; independent supervised
StopPost recovery remains mandatory. Historical supervisor v2/v3 and D490 bytes
are unchanged.

Fresh final verification uses the frozen final four-file source state:

- All28 clock cases pass normally and with Python debug allocation.
- All38 signed SOFTWARE Q15 session cases pass in both modes. Their clock
  setup uses the new cumulative API, testing the shared-deadline seam throughout.
- All17 unchanged D490 child-ownership cases pass.
- Protocol/schema fixture/canonical/format checks pass, including513 schemas.

New cases cover incomplete/reversed cutoffs, captured timeout, cleanup/result
publication crossing a cutoff, late final completion and a completed clock proof
remaining usable after the earlier clock-stage cutoff. Clock and Q15 uncertainty
cases assert live lease/pidfd retention, no false cleanup/restoration, preserved
first failure and immediate rejection of another transport. Test-only teardown
then kills/reaps the known SOFTWARE children. No automatic retry API is added.

These are local managed-Linux software checks with actual sealed test ELFs,
signatures, pidfds and child cleanup. Privileged systemd/cgroup/MSR/sysctl facts
are explicit doubles. No research clock samples, source bank, physical
qualification or measurements were collected. No C++ measurement behavior
changed and no new native sanitizer or qualified production release is claimed.
No additional stand deployment or control change occurred in this step; D495's
actual protected parent and idle/restored stand observations remain retained.

The remaining launch work is the fixed qualified service assembly, authenticated
original-seven/namespace/source and execution admission, complete measured
time/resources, and exact clean-release/stand qualification. The assembler must
freeze effective clock/Q15 ends within both the original cumulative Window and
the unchanged1800-second combined method cap. Report the full measured ETA
before starting the operational Window or generating the scientific bank.
