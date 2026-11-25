# D378: stopped at plan admission; qualification passed; restoration verified

The single approved service6 invocation stopped26November2026 at00:15:42Moscow,
zero restarts and0/180 pilot captures. Source verification passed00:05:24,
both clocks passed00:11:30, native Q15-R/W passed00:12:23 (W restored, neither
result quarantined), and all10 dynamic qualification envelopes were published
and verified at00:14:00. These successful original reports remain retained.

Plan admission then failed at `_PlanOwner._facts` with
`S180 plan admission: qualified native runtime differs` before admission/journal/
collection. Fresh authenticated evidence establishes a role/profile contract
mismatch. The qualification producer reports its legacy Q15 carrier:
`STAGE17_FIXED_ACTION_WORKER` / `STAGE17-FIXED-ACTION-WORKER-v4`.
The pilot admission consumer requires:
`STAGE17_S180_NATIVE_WORKER` / `STAGE17-S180-NATIVE-WORKER-v1`.
Both bind exactly the same qualified image:6152256bytes, SHA256
ce27513bf1c623c63d807f3dedc9bad2d854b9e58819fd4c1e12507a9e6024f1,
source55f40650521ebe4e11378781437fccfcb3a29251. The two differing fields are
confirmed directly; no binary drift is shown by this comparison.

Source: qualification_evidence_v1 `_VerifiedEvidence.proof`/index copies the
completed Q15 runtime binding; plan_admission_v1 line125 compares that complete
carrier to the S180 pilot identity. The next software issue is an explicit,
strictly tested bridge between those contracts, preserving original qualification
identity and exact image identity. No production fix or gate bypass was made
in this status check. Before a later run, exercise the remaining admission/
resource/authorization contract using retained native metadata as software
fixtures; historical reports cannot reconstruct live owners or execution authority.

Cleanup is verified: original stop-post exited0; original restoration receipts
have no errors. Fresh00:47:19Moscow independent controls match the pre-hardware
witness (CPU0/1/8 MSR0x1a4 all0, CPU root/maintenance state, no isolated CPUs,
compaction1 and empty unlocked original lease). Operator/recovery cgroups and
recovery unit file are absent; MainPID/ControlPID/NRestarts all0. The reserved
FAMILY304e93292a56c275ec8bb3850337fc37d904a99fb742dca72702e44f09f1cf31
is protected, empty and unadmitted, with original ledger tip79871 preserved.

No retry, new experiment, deadline reset or production change occurred. All
completed calibration/source/clock/Q15 evidence and failed raw/metadata stay on
stand. Only bounded reports came here. The earlier08:25–10:25 finish estimate
no longer applies. Stage17 incomplete; Stage18 execution remains deferred.

[Exact failure/trace](failed-poll.json), [qualification/binding/restoration proof](failure-restoration.json),
[stop-post and inventory](failure-inventory.json), [empty reserved family](failed-reservation.json),
[summary](summary.json).
