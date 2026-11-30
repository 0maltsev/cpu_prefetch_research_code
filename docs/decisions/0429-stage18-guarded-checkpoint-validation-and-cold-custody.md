# D429 — Guarded original checkpoint validation and cold byte custody

Date: 2026-11-30. Engineering implementation under accepted D402/D406.
No scientific amendment, native execution, launch or working-copy release.

Derive D424's final native result and original control identity from the saved
D428 checkpoint. Do not accept caller overrides of those fields. Parse bounded,
hash-bound checkpoint bytes with the existing streaming reader; require the full
prospective declaration/ordinal, complete unambiguous callback receipt set and
native completion before this validation path. Failed/uncertain checkpoints remain
retained and cannot issue a handoff. A returned COMPLETE flag alone is insufficient.

Pin seven distinct private singly-linked original files under one canonical root.
Keep file/directory identity, mode/link/time/size and pathname guards through
validation, optional frame creation, archive writes, reopen and final candidate
checks. Reject source-bank/sealed-pair/candidate aliases, symlink ancestors, changed
namespaces and expired guard use. Scratch and store namespaces stay outside the
original/source namespaces. Use one explicit pair/reader/analysis/store deadline.
Input limits bound checkpoint/metadata work and bytes, not whole-process RSS.

Add a private optional D424 receipt comparison immediately after original control
parsing and before any raw join candidate write. Match all six checkpoint receipts
against that control's four independent raw streams, node and control identity.
Existing callers retain their behavior. Extract D425's existing frame arithmetic
into a private helper so the new path creates the same frame inside the same D424
original/candidate guards, without another full raw validation. Capture-host family
and boot binding remain explicitly caller-authenticated; never use the analysis
machine's boot identity. All global physical/scientific/admission flags stay false.

For explicit v4 cold custody, publish seven native originals plus the canonical
checkpoint-validation record using the unchanged append-only store. Reconstruct
both joined streams as dependency-pinned recipes from the four primary archives.
Keep original BE source-bank data externally retained; add no duplicate LE schedules
or alternative generator/codec. Close and reopen the store, then consume all eight
archives and two joined recipes through native, independent-reference and complete
Python-reference readbacks (30 full byte/hash checks). Retain originals and joined
candidates. FULL and unresolved outcomes are archived with their separate gates;
no gate is relaxed and no automatic rerun, top-up or retry is introduced.

Any failure withholds the handoff and leaves partial candidates, originals and
store transactions in place. A late candidate failure can occur after all byte
commits; those commits are retained and cannot substitute for successful exit.
Returned custody metadata is not itself durably published. It explicitly requires
an owned worker completion/successful exit record and grants no storage-release,
checkpoint-deadline, operational, scientific or collection authority. Durable byte
readback is distinct from producer provenance, physical observations and readiness.

Software verification uses the existing tiny-rate source-owner fixture and
constructed native residency/hardware/cleanup transcripts. It calls no native
capture envelope or stand command. Actual codec/filesystem reads, fsync commits,
reopen checks, source/raw reconciliation and numerical/frame code are exercised.
All three decoding paths must match. Run targeted failure tests normally and under
Python debug allocation, plus D424/D425 and existing v4 custody compatibility and
protocol/schema checks. No new native source is changed or newly sanitizer-qualified.

Next qualify a durable controller completion/receipt handoff, restricted analysis
access, the actual D427 transition/context backend and exact whole resource/time
budgets, then independent review and release/readiness admission. The seven-day
operational window remains unstarted. Stage17, fixed matrices/windows/gates and
all immutable scientific versions stay unchanged.

[Evidence](../evidence/stage18/CHECKPOINT-D429-20261130-01/REPORT.md).
