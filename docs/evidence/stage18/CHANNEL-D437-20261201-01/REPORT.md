# D437 — Owned local-retention checkpoint transport

Implemented a separate Stage18 native/parent channel, guarded local-retention
publication and typed continuation feedback. The original Stage17/formal/S180
contracts remain unchanged. See [D437](../../../decisions/0437-stage18-owned-live-retention-checkpoint-channel.md).

The fixed canonical8KiB protocol binds the session, exact declaration/request,
program scope, source bank, original seven-day window, ordinal, phase run IDs,
prospective capture and original checkpoint. The parent verifies actual kernel
sender credentials and the pinned worker, checks the checkpoint against the
frozen declaration and requires quiescence only after its checkpoint packet.
It accepts an ACK source only as a live owned retention result from the correct
root, source process/thread and deadline. Malformed, stale, reordered, ancillary-
bearing or authority-bearing packets stop without retry. Valid FULL and primary
FAIL data return before the channel stops; numerical UNRESOLVED is retained.

The retention component pins and fsyncs seven originals and their directory,
durably publishes guarded analysis and a separate immutable receipt, and retains
all failure prefixes. Its owner holds the directory lease and verifies original
bytes, metadata, source/replay lifetime and original deadline until close. A
batched snapshot avoids rehashing all raw data separately for each property;
the fixed parent takes that snapshot and rechecks before ACK. Historical receipt
files cannot construct the live owner. Closing it only closes/unlocks handles.

Local fsync evidence supplies **no** storage-policy exception, independent backup,
encoded-data release/deletion permission, final D429/D430 validity/custody,
shared-context cleanup, process exit, scientific qualification or execution
authority. A globally admitted workflow must satisfy its actual per-capture
storage requirements as well. This prototype does not launch a native session
or transfer source descriptors. Synchronous checks do not preempt blocking fsync;
the actual supervisor/watchdog remains required.

Verification is fresh against the integrated source:

- **62 native socket cases** pass normally and under ASan/UBSan.
- **19 retention cases** pass normally and with Python development/debug allocation.
- **8 real C++/Python IPC cases** pass in both Python modes, using constructed
  original captures. They check owned fsync ACKs, FULL/UNRESOLVED separation,
  rejected plain/corrupted receipts, invalid scope/deadline/authority, descriptor
  rejection/leak checks, busy-worker waiting and repeated pending requests.
- Formatting, changed-translation-unit static analysis, protocol/schema/canonical
  checks, syntax/whitespace and packet integrity pass. The schema census is484.

Code review found a mismatch between the native artifact schema label and the
Python receipt. Both now use `cpu-prefetch-stage18-live-retention/1`; the peer
exposes its actual binding metadata and the positive cross-language cases compare
the schema, role and media type to the receipt JSON on disk. Initial native static
analysis also identified the owned-copy parameters and swappable readiness
arguments; explicit moves and a named request structure resolved those checks.
No check was disabled. The local socket tests ran outside the managed
`getsockopt`/SO_PEERCRED restriction, using actual Linux sockets and PID handles.
All hardware/native observations remain constructed; no capture loop ran.

A read-only SSH observation confirms `cpu-prefetch-v5` is reachable through the
default route, with no active research services and about5.97TB root-filesystem
space free. It is an observation, not resource admission or a measured ETA. No
stand control, qualification, source generation or collection was performed.

Stage17 remains complete; Stage18 is unlaunched and readiness BLOCKED. The next
work is source-descriptor transfer and the full native session/dispatcher, bounded
encoded-data retention and final family/custody/exit evidence, followed by reviewer
access/review, actual stand source/native/clock/Q15/resource/runtime qualification
and exact clean release/admission. The measured total estimate still precedes
launch. No operational window was started or reset, and completed Stage17 data
remains unchanged. [Commands, image bindings and scope](verification.json).
