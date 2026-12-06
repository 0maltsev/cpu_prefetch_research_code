# D432 — Owned shared contexts around the native worker

The new owner binds all1440 exact capture definitions and48 persistent shared
contexts, checking30 uses per context and an explicit records-plus-queues mapping
budget before any OS mapping. It prepares each mapping pair once, binds an original
source-owned capture inside its lifetime, then calls the fixed D428 worker without
exporting the borrowed shared view or capture handle. Existing APIs stay unchanged.

The owner holds itself alive across synchronous worker/publication callbacks. A
callback cannot unmap data by dropping the caller's last handle, requesting release
or dispatching another worker. Rejected lifetime operations make the route terminal;
the original worker result remains retained even when a successful handoff is
withheld. Wrong ordinals, foreign-family handles, incomplete/checkpoint-failed or
uncertain results and exceptions block later dispatch without retry or top-up.

Preparation stops at its first failure and retains partial evidence. Necessary
cleanup visits all constructed contexts after calls finish, even after an earlier
cleanup error. Preparation and release observations remain separately recorded,
including unknown/failure values. Cleanup is cached: neither repeated release nor
destruction retries a failed unmap. The first destructor cleanup remains necessary
when an owner is abandoned outside a call. External calls must be serialized.

**All13 new cases pass normally and under ASan/UBSan.** Five unchanged D415 binding
cases and the ten-case D428 worker check also pass in both modes:28 individual
distinct native cases, plus cross-language checkpoint/join verification, across17
registered checks per mode. The final focused13-case CTest runs
take15.16s normally and76.38s under sanitizers. These are development test durations,
not campaign estimates. Changed-TU static analysis, formatting and protocol/schema/
fixture/canonical checks pass, including483 implementation schemas. Exact commands,
environments, images and acceptance mapping are in [verification](verification.json).

The first build exposed new type/signature mistakes and an attempted copy of the
repository's move-only Result wrapper. They were corrected before execution;
retaining an original Result now reconstructs the returned value/errors while
preserving terminal failure if construction throws. The first static scan found
nine test-code findings: parameter copying, integer multiplication widths and
optional assertion flow. Those were corrected; neither affected production source
reported a static finding. All failed build/static evidence remains retained. The first
compatibility selection ran only the worker round-trip wrapper; the separate full
ten-case native worker selection then passed in both modes. Initial progress
reporting had overstated that wrapper count; final totals use the explicit runs.

```sh
python3 -B docs/evidence/stage18/CONTEXTS-D432-20261130-01/verify_packet.py
```

Proof kind is **REAL_SHARED_MAPPINGS_AND_SEALED_TWO_EVENT_SOURCES_WITH_SCRIPTED_WORKERS**.
The complete software matrix exercises1440 owned source/binding/worker calls and
exactly30 uses of each context, without remapping. The16-plot proof field describes
the declared grouping; this test does not perform hardware plot transitions.
Anonymous mappings, protection/unmap, memfd seals, BE hashes and source loading
execute normally. NUMA/affinity/locking observations and successful worker results
are constructed. The separate real D428 call uses only a link-wrapped failed native
envelope; it writes and retains an actual checkpoint before shared cleanup. No
physical capture, accepted arrival generation, MSR operation or stand command occurs.

Normal/sanitizer image hashes bind these development checks; they qualify no clean
stand release. The default Linux instantiation compiles; its physical placement,
locking/residency and full successful native capture remain unqualified. ASan/UBSan
check the owner algorithm with test memory operations and existing worker paths;
LeakSanitizer remains disabled at the managed ptrace boundary, with halt-on-error
settings retained. No new TSan qualification is claimed.

The mapping ceiling excludes source vectors, heap metadata, native private memory
and whole-process RSS. Records have no family timestamps, custody, role/access or
exit authority. FULL and effective-count gates remain in D427/D424/D425; the owner
does not analyze outcomes, select candidates or issue scientific qualification.
The synchronous native-envelope source joins its stacks/runtimes before return;
that contract is separate from physical cleanup and independent successful exit.
All shared contexts are conservatively retained for the family; exact stand
memory/time admission must account for that complete lifetime.

Stage17 evidence, immutable scientific versions, original mapped-data, source,
worker and hardware implementations remain unchanged. Tests remove only their own
temporary metadata/mappings/source descriptors; no research evidence is transferred
or deleted. The six changed documents have no missing local links; the global
check retains17 preexisting missing links in eight unchanged historical documents.

**Stage17 stays complete; Stage18 stays unlaunched and readiness BLOCKED.** Next:
approved recovery and hardware/context lifetime observations in the complete
D427/D428/D429/D430 route, restricted access, measured full resources/time and
independent release/readiness admission. Recovery/application relative ordering
is not chosen here.26h41m20s remains a fixed-window/recovery floor, not an all-in
estimate; the seven-day operational window remains unstarted.

[Engineering decision](../../../decisions/0432-stage18-owned-shared-context-worker-route.md).
