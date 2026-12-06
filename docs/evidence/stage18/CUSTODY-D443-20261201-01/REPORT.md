# D443 append-only pilot byte custody

Stage17 remains complete. Stage18 has not started. D441's pilot storage policy
is approved and D442 removes the independent-reviewer gate. This packet verifies
software byte custody only; production continuation, actual stand qualification,
complete runtime/resources and clean release/readiness admission remain pending.

The new private store binds one exact seven-field session scope, D441/D442,
finite quotas and sealed codec images. It publishes immutable CP18AR03 objects
and an initially unverified manifest durably. Two complete post-publication
sweeps reconstruct every original and both joined streams. Primary hashing and
joining share each decoded stream, once per primary per sweep. The reference
joiner is separately implemented against the canonical Python definition, with
its own sealed image and ABI. Repeating record indices never replace accepted
ordinals as identity. Empty and all-FULL inputs still exhaust both archive
footers. FULL and partial failures remain retained without a validity claim.

Only a fresh, same-owner live transaction can acquire a verified-byte handle.
Reopened records cannot create one. Complete boundary inventory/epoch checks
replace per-block store scans; active streams retain complete physical and
canonical byte/hash/EOF checks. Original BE schedule dependencies stay pinned
on the same actual device, with file and parent fsync plus epoch checks. Their
scientific provenance is explicitly unverified by this byte-only layer.

Software review found two gaps before commit: cached scope mutation could change
a publication binding under the old digest, and archive accounting omitted
cumulative external source retention. Scope bytes are now sealed and checked
against disk; unique external sources count toward archive bytes/files, including
recovery. Frozen working-original charges accumulate separately under512GiB.
Missing working paths never grant space credit; qualified release-ledger credits
remain unimplemented. This store census does not replace whole-pilot admission.

Fresh integrated evidence: 37 native checks normally and under ASan/UBSan;
16 three-way Python join cases and40 real filesystem/codec custody cases normally
and with Python debug allocation. Actual emitted scope, intent, manifest and
verification records pass the strict schema, including authority-flip and extra
field rejection. Formatting, targeted clang-tidy, protocol/schema fixtures and
canonical checks pass, covering487 implementation schemas. All51 unchanged v4 custody and19 local-retention cases also pass. Changed
document links pass; the global checker retains17 preexisting failures in
unchanged historical documents. The five failing pre-fix regression outcomes
and repaired normal/debug logs are retained alongside these results.

All inputs here are constructed software fixtures. The inherited test codec's
implementation labels are deliberately software-only; these are neither clean
release image bindings nor timing/resource evidence for the stand. The fixture
paths in retained JSON refer to retired temporary directories. The replay script
requires explicit library paths and a fresh output directory. Packet verification
checks metadata and hashes offline; it does not rerun custody or launch anything.

This slice implements no unlink, raw release, checkpoint ACK, original-derived
family validity, physical qualification or native process-exit assertion. The
next production handoff must finish admitted release and its durable ledger
before ACK and the next recovery/measurement. Existing D437/D439 local retention
cannot simply be closed early or relabeled as encoded custody. No measurement,
operational window, historical conversion, stand command or data release occurred.
