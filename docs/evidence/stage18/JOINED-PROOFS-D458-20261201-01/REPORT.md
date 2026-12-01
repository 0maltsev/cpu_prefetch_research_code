# D458 — Owned joined-file proofs through pending retention

The full live-analysis chain repeatedly hashes the same complete joined file at
internal handoffs. Bind the actual native fsync/full-readback result to an owned
one-capture guard, the exact file object/descriptor/full physical epoch, complete
raw audit and original deadline. Handoffs compare these live facts. Historical
JSON, an unrelated file, changed audit, epoch drift or a new deadline cannot
provide a proof. Python/default and native calls outside this guard retain their
original full-file handoff checks.

Every successful guarded capture still performs a second complete byte/hash
readback of both joined files after pending archive retention and before original
readers retire. Neither original-source/raw/metadata checks nor either archive
reconstruction sweep is removed. Guard failure latches even if caught; reentry
poisons the original scope. Require the actual backend, owner PID/main thread,
single-threaded process, two distinct candidates and monotonic unexpired clock.
Retire all proofs on exit. No file is deleted and no ACK/authority is created.
If final hashing and position restoration both fail, retain the hash error and
attach the cleanup error. Numerical reports and scientific choices are unchanged.

Ten focused cases pass normally/Python debug, covering actual native witnesses,
read-free repeated internal handoffs, complete final reads, missing/extra phases,
mutation, audit/identity/deadline/clock drift, ownership, caught reentry and combined
read/cleanup failure. Holding the test epoch projection constant still exposes
changed bytes to the mandatory final hash. Nine full native-retention cases pass
normally/Python debug, including corruption after durable archive verification;
all14 legacy retention cases and the existing native adapter check pass. Three
fresh full-path checks per mode cover the final cleanup repair.495 schemas,
formatting, protocol integrity, fixtures and canonical checks pass. No C ABI or
measured-worker code changes; debug allocation covers the Python boundary.

No new source, experiment or measured campaign ETA results. Stage17 remains
complete and Stage18 unlaunched/BLOCKED. Continue with bounded streamed source
preparation, complete archive/runtime/resources, fixed supervision/exact admission,
physical/access qualification and the clean release. Keep all1440 captures,
prospective horizons and the original seven-day cap.
