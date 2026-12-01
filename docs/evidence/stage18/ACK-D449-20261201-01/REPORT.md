# D449 — Release-backed native checkpoint acknowledgement

A separate v2 parent and native factory implement acknowledgement after actual
encoded retention, original release and committed workspace credit. The unchanged
v1 request is received and authenticated while originals exist. The response
binds transaction, Store scope, admission digest, checkpoint/root/deadline and
independently reconciled outcome. The parent requires the actual live completion
and identical pinned worker, and checks again immediately before atomic send.
The D448 operation must exit first. Saved JSON cannot acknowledge a checkpoint.

All85 native tests pass normally and under ASan/UBSan, including the63 existing
cases and22 new cases. Eight actual C++/Python v2 cases pass normally and with
Python debug allocation plus the sanitized native peer. All eight existing v1
cross-language cases pass. Formatting, immutable protocol, schema fixtures and
canonical checks pass, including491 implementation schemas. Targeted static
analysis covers the changed native channel and its two test sources.
Its two test diagnostics (unchecked optional access and an unnecessary string
copy) were corrected; the final run has no user-code diagnostics. Both fixed
compile-time peer variants are checked. Normal/debug v2 integration times are
130.49s/152.51s; these are PC software checks, not a campaign runtime estimate.

The full software path validates original raw data and controls, archives eight
objects, completes both independent reconstruction sweeps, observes real process
aliases, releases seven temporary originals, exits the bounded operation and
sends the v2 ACK. The native peer returns the correct release artifact identity.
FULL remains retained and stops; genuinely UNRESOLVED remains distinct. Negative
cases withhold ACK for saved JSON, active operation context, separately pinned
same PID, wrong admission, changed durable receipt or changed original deadline.
Native rejects cross-version responses and incomplete/mutated bindings without
fallback, ordinal advancement or retry. Actual outgoing ACKs pass the strict v2
wire validator before send and the independent C++ parser after receipt.

Initial sandbox runs failed because kernel socket inspection (`getsockopt`)
returns EPERM there; the required local IPC checks pass through authorized
unrestricted execution. The first unrestricted integration suite also exposed
three incorrect test assertions that attempted to use a live handle after its
native peer exited. The live guard correctly rejected them. Corrected assertions
compare previously saved receipt facts and explicitly verify post-exit handle
invalidation. Both initial failure logs are retained; no production guard was
weakened to make these assertions pass.

All data and deletions in the tests belong to constructed temporary PC fixtures.
Native peers perform no research capture. One read-only direct SSH check succeeds:
boot4c08cd05-b362-49dd-b37f-629e9c7ad79a,5,967,325,122,560 available bytes,
and no running service matching the research names. No stand data or hardware
was changed; no operational window, source generation or experiment started.

Stage17 remains complete. Stage18 remains unlaunched and BLOCKED. D442 removes
the independent-reviewer gate. This component grants no production admission or
final custody/exit claim. Next: select the fixed encoded channel in the full
native controller, implement the durable writer-closing sink and exact admission
issuer, archive-backed final controls/family/exit, and complete stand source/layout,
resource/runtime/clock/Q15/control/masked-access and clean release/readiness.
Provide the measured whole-campaign estimate before experimental launch.
