# D430 — Owned custody-readback worker and durable parent handoff

Date: 2026-11-30. Engineering implementation under accepted D402/D406.
No scientific amendment, native capture, operational-window start or release.

D429 returns byte-custody metadata while requiring an independently owned worker
completion and successful exit. Add one explicit Linux custody-readback child for
already committed D429 stores, plus a durable parent acknowledgment. This child
reads existing bytes only; it does not execute D428, inherit a source-owner API,
repeat D424 analysis, generate source schedules or operate hardware. Its successful
exit is distinct from a native capture worker's exit and the controller's exit.

Require the caller's complete declaration/ordinal/run/prospective/checkpoint/
validation/source-bank binding, explicit v4 codec and finite store, metadata,
CPU, address-space, reserve and monotonic deadline limits. Verify the complete
D429 report and committed reference metadata before forking. Require a sole-threaded
main parent, default waitable SIGCHLD and a fresh private namespace outside the
protected original/source/store roots. Commit a nonce-bearing scope with pinned
parent PID, original directory identity and requested resources. No runtime backend
selection or generic job execution is introduced.

Own exactly the PID returned by fork. Contain every child exception, including
those before the worker handler, with unconditional process exit at the fork
boundary; never unwind into inherited parent cleanup. The child establishes its
own session, parent-death SIGKILL, explicit CPU affinity and AS/CPU/FSIZE/CORE limits.
A READY/release pipe gate lets the parent independently check actual process/session,
CPU and resource-limit readbacks before the child opens the original store.

The child consumes eight archives and two joined recipes through both existing
native and independent-reference backends, including complete EOF/size/hash checks.
Before larger reads, parse bounded original checkpoint/validation metadata and
bind full unambiguous D428 completion, the source bank, prospective run, all seven
original memberships and both phase counts/joined identities. Retain the original
FAIL or UNRESOLVED gate. D429's existing complete Python-reference qualification
stays recorded, without running a fourth analysis or another source generator.

Publish scope, worker receipt and parent completion as canonical immutable singly
linked owner files; fsync file and directory and reread the exact bytes. Enforce
metadata quota and active available-space reserve before each publication. The
worker receipt retains the complete D429 metadata and twenty checked identities;
it cannot attest its own exit. The parent requires the matching bounded DONE frame,
transport EOF, actual owned-child waitpid status0 and durable receipt verification.
Reopen and guard all committed references through parent-completion publication.
Partial writes and every failed exit withhold live success and remain retained.
Kill/reap only the actual owned child; never consume a supplied PID or retry.

A separate read-only inspector verifies the original directory identity and the
three pinned records and hash/resource/binding chains. It reports recorded handoff
consistency only, never live exit observation. Complete-looking files can remain
after publication failures. Neither files nor schemas can reconstruct successful
parent/controller exit or native worker execution. All native/physical, scientific,
release, operational, complete-memory and whole-runtime authorities stay false.
The at-most-seven-day per-operation deadline does not create/reset a campaign window.

Verification uses separately constructed tiny-rate SOFTWARE captures, including
FULL, with actual codecs, filesystem commits, pipes, fork, affinity/resource limits,
waitpid and fault injection. Native/hardware observations and source-rate expectations
remain constructed/substituted; these are not research measurements. Test child-entry
exceptions, malformed/false frames, nonzero exit after receipt, quota/reserve and
deadline faults, archive mutations, metadata conflicts and inspection tampering.
Run focused normal/Python-debug tests and existing D429/pool compatibility. No native
source changes or new native sanitizer qualification are claimed.

Next: restricted analysis access, the real D427 transition/context backend and
full capture/controller integration, complete resource/runtime budgets and independent
release/readiness admission. Stage17 and immutable science remain unchanged;
Stage18 remains unlaunched and readiness BLOCKED.

[Evidence](../evidence/stage18/HANDOFF-D430-20261130-01/REPORT.md).
