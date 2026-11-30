# D430 — Owned custody worker and durable parent acknowledgment

The new fixed custody-readback worker checks an already committed D429 store,
then the parent durably records its verified receipt and successful owned-child
exit. The child reads eight archives and two joined recipes through both existing
native and independent-reference backends: **20 complete EOF/size/hash checks**.
Original checkpoint/validation metadata binds the declaration, prospective run,
source bank, complete callback/native-return facts, seven originals and both joins.
The parent independently reads actual session, CPU affinity and resource limits
before releasing the worker, then reopens the store and guards its references
through completion publication. No source-owner handle crosses this worker seam.

Scope, worker receipt and parent completion are immutable canonical files with
file/directory fsync and verified hashes. A bounded read-only inspector verifies
that original directory and stored chain; it always leaves live exit observation
false. A worker cannot attest its own exit. This is custody-child completion only:
native capture worker exit and parent/controller exit remain unverified. Complete-
looking files after a failed final publication cannot substitute for live success.

**All19 focused cases pass in both normal and Python debug allocation** (43.025s
and49.720s inside the test runner). Both existing compatibility suites pass:13 D429
checkpoint cases and12 owned-pool cases. Five authority/exit schema mutants reject
per allocator. Format, protocol, schema-fixture and canonical checks pass, including
483 implementation schemas. Exact commands, environments and acceptance mapping
are in [verification](verification.json); hashes are in the packet manifest.

The retained initial attempts are development evidence, not research runs. The
first positive test requested1MiB of metadata against an accidental64KiB archive-
header limit and rejected before fork; a separate4MiB helper ceiling repaired that
boundary. Initial16-case and17-case checks then ran. Python debug allocation found
nine committed records during a failed mutation test that expected ten. That test
had tried writing an immutable archive before entering the worker handler; its
PermissionError escaped the fork branch into inherited parent test cleanup. The
child could continue the parent's test code and remove the shared temporary fixture.
The initial normal result is therefore not accepted as final ownership evidence.

The fork branch now unconditionally exits the child even if setup/worker entry
raises or returns. Fault mutation explicitly changes permissions, alters bytes,
and restores immutable mode. A separate injected entry exception proves that all
ten commit filenames and bytes survive; the actual child is reaped and no worker
receipt is published. Both final19-case runs pass without child cleanup escape.
The earlier debug failure log remains retained. Production Store and old pool
implementations are unchanged. Metadata validation also explicitly refuses an
incomplete original checkpoint, even when its schema permits retained partial data.

Additional faults cover false READY/resource readbacks, wrong/duplicate/truncated
transport, nonzero exit after durable receipt, expired deadline, active free-space
reserve loss, byte mutation before/after child completion and offline-file tampering.
Only the actual owned PID is killed/reaped; an unrelated child remains waitable.
A correctly reconciled FULL fixture retains FAIL; the small positive fixture stays
UNRESOLVED. No retries, top-ups, release or deletion are added to the helper.

```sh
python3 -B docs/evidence/stage18/HANDOFF-D430-20261130-01/verify_packet.py
```

Proof kind is **CONSTRUCTED_CAPTURE_WITH_REAL_OWNED_CUSTODY_WORKERS_AND_DURABLE_RECORDS**.
Two separately constructed SOFTWARE captures use existing tiny-rate source-fixture
expectations; this is neither statistical replication nor approved-rate source
qualification. Native/hardware observations remain constructed. Fork, waitpid,
affinity/resource readbacks, codecs, archive EOF reads, pipe protocol, hashes,
filesystem commits and fsync execute normally. D429 already checks all three
readback paths; this child performs the two specified existing codec paths only.
No native source changed; Python debug allocation adds a managed-memory check,
with no new native ASan/TSan qualification claim. Tests remove only their own
temporary fixtures after checks; no research evidence is transferred or deleted.

Per-operation limits, namespace guards and durable bytes do not establish original
producer trust, restricted analysis access, whole-process RSS, full campaign time,
physical restoration, native capture execution or scientific sufficiency. All
native/physical, release, operational, scientific and complete-runtime authorities
stay false. The seven-day operational window remains unstarted.

**Stage17 stays complete; Stage18 stays unlaunched and readiness BLOCKED.** Next:
restricted analysis access, the real D427 transition/context backend and full
capture/controller integration, complete resource/runtime budgets and independent
release/readiness admission.26h41m20s remains a fixed-window/recovery floor, not an
all-in estimate. Stage17 evidence and immutable scientific versions stay unchanged.

[Engineering decision](../../../decisions/0430-stage18-owned-custody-worker-and-durable-handoff.md).
