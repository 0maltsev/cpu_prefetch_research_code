# D450 — Fixed encoded native composition and durable cold output

Add a separate `create_encoded`/`run_encoded_native_pilot_session` entry to D439's
existing fixed composition. Its prospectively supplied Store and admission hashes
select D449's strict v2 receiver before context preparation, hardware or workers.
Reject malformed bindings before any resource acquisition. Keep the existing
local-retention factory and v1 protocol unchanged, with no wire negotiation or
fallback. Share context creation and the existing scientific controller.

Use ledger version2 for this composition only. Record its requested encoded
custody hashes and exact ACK schema, explicitly retaining
`admission_authenticated=false`: strings passed to a native library do not verify
the production supervisor's admission. Attempts and per-capture records keep
their existing versions and record the actual returned release receipt identity.
All original windows, deadlines, sources, warmup/measurement/recovery, numerical
rules and FULL/primary-gate stop behavior remain unchanged. The ledger remains
before-exit publication, never an externally observed process-exit assertion.

Provide a separate cold disk sink for the fixed caller. It duplicates a readable
private directory FD and requires an empty namespace; it never adopts a prior
prefix. Bind PID/thread, directory identity and original monotonic deadline.
Reject invalid names, reentry, exhausted cumulative logical byte/file budgets,
and insufficient observed filesystem free blocks/inodes/reserve before creation.
These publication totals are throughput bounds, not retained workspace credits;
the actual archive/workspace policy remains the parent Store's responsibility.

Create each output exclusively without following symlinks. Complete positive
short writes, set0400, fsync the file, close its writer and fsync the directory
before returning its payload hash/size binding. Recheck the original deadline
after durability. Hold no original-file FD or mapping across return/checkpoint.
The original path/inode/hash still requires independent parent validation; this
publication binding is not archive readback or final custody.

On publication failure retain any written original/prefix and close its writer;
directory fsync on the failure path is best effort, not a durability claim. Latch
failure and permit no later publication or retry on that owner. Close errors are
never retried. Foreign PID/thread calls reject without mutating the real owner's
latch. The caller must separately supervise blocking system calls and bind the
original pathname to the pinned directory. No raw-copy deletion is supplied.

Verification uses real kernel IPC, sealed source transfer, mappings and cold
disk writes. Worker returns, hardware placement and recovery are test-linked
software observations; the test peer scripts custody receipts. D449 separately
verifies actual Python archive/release to native ACK. Neither proof substitutes
for the missing fixed production supervisor/admission issuer or archive-backed
final controls/family/exit. No test-only runtime selector is added to production,
and no experiment, source bank or operational window is started by this change.

Software verification has two explicit profiles. `full` runs27 controller cases,
including both legacy and encoded1440-slot matrices. `encoded-sanitizer` runs26,
omitting only the unchanged legacy full-matrix repetition; it retains the entire
encoded matrix, every new case and the existing failure cases. Both require the
exact expected case count and named matrix/disk checks, and report their actual
coverage. CMake selects the latter only for ADDRESS_UNDEFINED builds. D439's
single full sanitizer matrix previously took434.7s; duplicating that work would
exceed the driver's600s child budget. A superseded local two-matrix sanitizer job
was explicitly stopped before timeout. This changes software verification only,
never the scientific matrix, experiment windows, stop rules or measurements.
