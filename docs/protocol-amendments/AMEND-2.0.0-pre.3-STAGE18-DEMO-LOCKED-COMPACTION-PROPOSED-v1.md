# Proposed Stage18 demo locked-page compaction amendment v1

Status: PROPOSED — no owner selection or authority is recorded here.

D482 proposes extending D286/D333 only to the accepted D463/D464 version2
360-capture exploratory demo. Request compact_unevictable_allowed=0 under the
existing exclusive lease, with independent actual prestate and phase/boundary
readbacks. Require verified supervised stop-post recovery, owned-worker quiescence,
exact original-value restoration and durable restoration evidence before clearing
the lease. Preserve every page-location/NUMA/fault/control/correctness/custody and
measurement-loss gate; any failure stops without retry, top-up or extension.

Keep all180 settings in each of two blocks, fixed5s/1s warmup/measurement,
60s recovery A, existing descriptive rates/pairing/estimators, stand-only lossless
custody and all quotas/reserves. All qualification, sources, collection, analysis,
restoration and exit count in the same four-day cap; report the complete measured
ETA before start. Actual low/undefined effective counts remain informational.

Stage17 is complete and untouched; the full QHCB8 campaign remains deferred.
No source generation, qualification, measurement, window start/reset, storage
release or historical-data change follows from this proposal. Its selected
implementation and exact qualified admission are separate later requirements.

The exact choices and rationale are in
[D482](../decisions/0482-demo-locked-compaction-extension-proposal.md).
