# D515 — Use the qualified private libraries for clock and Q15 helpers

The package authenticates private libstdc++/libgcc bytes, but the clock and Q15
subprocesses clear their environment without supplying that private loader path.
An actual clock-image ldd under the same cleared environment resolves system
libraries. Their SHA256 values differ:

| Library | System SHA256 | Qualified private SHA256 |
| --- | --- | --- |
| libstdc++.so.6 | 5bb0d21308f123b6ad46c6f35b42cedfcb8d6d439a53aa3dae04d880aaffdde3 | 19abaf8321dce401e2c75927d6669c237f229a168562b41ed8ecb6491adc3f3e |
| libgcc_s.so.1 | 9d339ecb409578d6a5d587e6c537a8f9589b8a13fefba30d167433a4b5758bee | 945e0aa93ba855cfe457a5e24110e67d87b324d1505d35b94aa30669a82e7512 |

This is a demonstrated provenance mismatch, not proof it caused the timing tail.
Construct each helper's closed environment using the private runtime next to
its independently qualified native bin directory. Require canonical protected
paths and regular protected runtime libraries. Do not inherit an arbitrary
caller LD_LIBRARY_PATH or fall back on missing/foreign private paths.
The fixed package's authenticated manifest binds the actual library bytes.

Apply the same helper to clock and Q15 launches and test propagation/rejection
at their actual process boundary. Keep image identity, input, counts, limits,
signing, custody and first-failure behavior unchanged. Native queue/worker
images remain their separately qualified unchanged aaac33b7 bytes; the clock
successor receives its own clean build identity. Fresh launch preparation must
verify the complete private package and actual helper loader resolution.
No past system-library result is retroactively relabeled private-runtime proof.
