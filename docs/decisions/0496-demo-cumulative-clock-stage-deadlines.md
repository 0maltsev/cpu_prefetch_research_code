# D496 — Preserve cumulative clock cutoffs and the later Q15 deadline

Keep the accepted scientific clock method, counts, limits, ordered near/far
qualification, same-process Q15-R/W and the original four-day campaign Window.
No source, clock sampling, physical qualification or measurement is authorized
by this change. Stage17 remains complete.

D493 has separate cumulative clock-near, clock-far and Q15 stage cutoffs. The
clock owner also carries the shared qualification deadline consumed by Q15.
Passing only the far cutoff as that shared deadline would discard the Q15
allowance; passing only the Q15 cutoff would omit individual clock-stage checks.

The launch assembler must also retain the existing1800-second combined method
cap. Freeze its effective deadline once at qualification entry, bounded by both
the original campaign's cumulative Q15 cutoff and that method cap. Earlier
preparation finishing ahead of its allowance must not produce an excessively
distant qualification deadline. Freeze the two effective pair cutoffs within
those same original limits; never roll any of these ends forward on retry.

Accept both explicit original absolute near/far cutoffs or neither, preserving
the existing API. When supplied, require integer ordered cutoffs after the
original cleanup reserve and strictly before the shared qualification deadline.
Reject incomplete/reversed inputs before creating a clock evidence namespace
or spawning a helper. Retain the common deadline in the existing strict proof
and pair grammar so Q15 continues against the same original clock owner.

Freeze both cutoffs in the durable attempt before either endpoint. Limit each
capture by its original pair cutoff minus the existing cleanup reserve and the
unchanged per-pair duration limit. Clip mandatory child cleanup to that original
cutoff, and check original cutoffs after cleanup, raw/result publication and
final completion publication. Never restart a cutoff from the current time or
start far after near overruns. Preserve first-failure restoration and no retry.

Bind the original cutoff tuple into the live clock-owner seal and verify the
attempt/completion and endpoint finish/capture times against it when producing
the shared proof. The retired clock-stage deadlines do not expire the completed
clock evidence needed by Q15. Its later shared deadline and the live guarded
platform still govern Q15. Published strict proof/pair schema versions and
scientific count/quality criteria remain unchanged.

Review found that passing a deadline into the historical supervisor does not
bound its return: its leader/descendant loops deliberately keep waiting after
expiry. Do not modify those accepted historical v2/v3 files. Reuse D490's
bounded held-leader peek and cleanup for both demo clocks and Q15. Capture the
original leader identity immediately after spawn and before later registration.
Clip cleanup to the original pair/Q15 end, and preserve the first failure if
cleanup or console/pidfd closure also fails.

If quiescence cannot be proved, retain strong references to the original
subreaper lease, process, leader identity and pidfd. Do not close that lease or
claim worker exit/restoration. Latch the guarded platform failed and reject a
new qualification transport before it can block acquiring the held lock. There
is no quarantine-release/retry API. The supervised service's independent
StopPost recovery remains responsible for actual exit and exact restoration.
Successful confirmed cleanup releases the same original lease normally.
Software uncertainty tests explicitly retire their known test children only
after asserting the production quarantine; their teardown is not a retry path.

The software clock tests exercise real sealed test ELFs, pidfds and child
cleanup; privileged hardware/platform facts remain doubles. Q15 compatibility
fixtures now use the cumulative API for their actual signed SOFTWARE R/W
sessions. No C++ measurement behavior changes and no physical qualification or
new native sanitizer credit is claimed.

[Verification](../evidence/stage18/DEMO-DEADLINES-D496-20261202-01/REPORT.md).
