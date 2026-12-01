# D471 — Separate accepted demo archive custody and bounded release-store type

Implement the accepted corrected D464/D466 demo storage policy under its own
cpu-prefetch-stage18-demo-store/1 scope. Bind the exact demo custody and governance
files, the original four-day window and 360-capture bound. Existing full Store1/2
retain their scope identities, accepted policy/governance, seven-day window and
1,440-capture bound. Neither reader may adopt the other's scope. The original
seven-day free binding helper stays strict for existing callers.

Reuse the established immutable byte formats, durable publication, complete native
and independent reference reconstruction, archive hash/epoch guards, dependency
pins, append-only records and conditional release mechanics. Class-level closed
profile constants select only the accepted window/policy/count. Release consumers
accept the exact existing Store2 or exact DemoStore; arbitrary subclasses remain
rejected. Retention uses its actual owned store's strict binding validator. No
parsed metadata, reopening, accounting or new class supplies a release/admission
handle. The production release issuer and four-day authenticated IPC remain
separate blocking work, so this change cannot start or acknowledge a capture.

All storage limits remain: maximum 5 TB archive quota, 512 GiB unreleased workspace,
and separately admitted scratch/reserves. Working-copy credit still requires
complete durable archive verification, original guards retired and the existing
qualified exact-release procedure with alias/hash checks and durable intent,
completion or uncertainty. This implements the already approved stand-only raw
policy; it does not add an independent raw backup or change its accepted risk.

Nine cases pass normally and with Python debug/memory checks using real native
codec and independent reference reconstruction on tiny SOFTWARE bytes. They cover
exact policy/governance, four-day bounds, complete byte publication/reconstruction,
reopening, cross-scope rejection, ordinal 359/360, original deadline preservation,
closed type checks, policy tampering, quota and no root adoption. Five existing
integration entries pass: Store1, guarded encoded retention, actual conditional
release, final archived capture and real encoded-checkpoint IPC. Formatting and
502 schemas pass. There are no new C++/codec changes in this slice. The first copied
schema still carried full-profile policy hashes and exposed only release branches;
the strict demo schema was corrected before the final nine-case success.

No research data, stand archive or hardware changed. These fixtures qualify bytes
and software mechanics only. Four-day source/checkpoint IPC, composed native entry/
journal and fixed supervisor remain pending, followed by a complete measured ETA
and exact clean-release/physical admission before launch. The data target remains
before 10 December 2026 Europe/Moscow; the full matrix stays saved and deferred.
