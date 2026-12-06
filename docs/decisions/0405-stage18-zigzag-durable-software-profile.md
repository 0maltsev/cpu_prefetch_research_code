# D405: explicit version-2 durable zigzag archive software profile

Status: ACCEPTED ENGINEERING WORK under the owner's archive optimization,
existing-storage and Stage18 continuation instructions. D402 remains proposed.
No measurement, scientific source generation, namespace consumption, historical
data migration/deletion, custody exception or working-copy release is authorized.

D404 establishes a complete retained-byte mapping proof and a conditional base
storage fit. It does not establish a durable provider or full lifecycle time.
Implement a separate explicit version-2 envelope using that verified mapping.

## Format and custody contract

Keep `stage18_cold_archive_v1.py` unchanged. Version2 uses distinct `CP18AR02`
magic, `CP18END2` footer, schema `/2` and a versioned zigzag/byte-plane profile.
Its write/read loops are deliberately separate from the historical format;
share only unchanged identity, bounds, compression, predictor/reference and
size-accounting helpers. There is no automatic format detection or fallback.
Different versions, levels, image/code bindings or canonical identities must
fail rather than being silently substituted. Empty/opaque/partial failed data
retain their explicit identities and fallback reasons; no fields are repaired.

The profile binds the existing sealed clock-predictor image, separate sealed
zigzag image, zstd1.5.7 and exact source implementation closure. Primary data
use clock residuals, column/moddelta, unsigned zigzag, byte planes and zstd.
The native inverse and independent Python inverse reconstruct the complete
composed operations, not merely the new mapping. Framing, origin metadata,
canonical frame hashes, full source/physical hashes and EOF checks are mandatory.
Any yielded prefix is provisional until full verification completes.

The existing software Store explicitly accepts exactly the original Codec or
the new v2 Codec; arbitrary subclasses remain rejected. Preserve all existing
scope, no-release/no-run flags, dependency/identity checks, quota reservations,
independent double readbacks before commit, fsync ordering, append-only
publication, exclusive ownership and interrupted-transaction retention.
The default old constructor/profile and old archives are not changed/adopted.

## Verification and finite stand study

Apply all existing custody, corruption, missing-dependency, quota, alias,
interruption, fsync, independent-inverse and reopening cases to the new provider.
Add explicit version/profile refusal, both workers/partial blocks, sealed image
binding failures, independent zigzag corruption, an interrupted primary stream
after a fully transformed frame and rejection of an unregistered subclass.
Retain original-format golden/profile tests separately. Run all Stage18 suites,
protocol/schema/canonical/format checks and relevant existing native ASan/UBSan
cases. Native source/measurement code is unchanged; no new concurrency or
measured-loop codegen/TSan qualification is inferred or needed for this slice.

After local correctness, use the same complete retained capture0 as D392:
four original primary archives and both independently retained joined identities.
Use a new private stand-only software store on the existing filesystem, capped
at4GiB allocated quota,16GiB free reserve,2GiB per object and256 entries.
Read/verify every original physical/canonical source and file epoch, publish
four complete new archives after both complete inverses, publish two joined
recipes after both reconstructions, close/reopen, reconstruct both joined
identities with both backends, and verify complete hashes/unchanged custody
charge and no pending intent. Retain the new qualification store/evidence;
delete/release no historical or failed data. Transfer only reports/code/manifests.

Predeclared estimate8–12minutes,1200s wall cap,1080/1140 CPU seconds,1GiB
address space and process-only requested/verified CPU2 affinity. Research
services must be inactive and remain so. The study must stop incomplete on
failure/cap; it grants no scientific retry/replacement authority.

Record primary publication, joined publication and reopened-read elapsed times.
Instrument codec write and active generator-next read times by backend/stage;
exclude suspended yield intervals from read timers. Write times include original
source conversion; timings are nested and must not be naively summed. Joined
stage totals include dependency decodes and reconstruction. These diagnostics
are bounded software measurements, not a controlled performance comparison,
future entropy bound or whole research-campaign ETA.

After that complete proof passes, a separate fresh-process check may load the
same exact source/images/profile, replay all six committed references and fully
read the smallest published primary archive with both backends. It must verify
the existing scope, canonical/physical identity and unchanged store charge;
it writes no data. Estimate20–60seconds,180s wall cap,150/160 CPU seconds,
1GiB address space and process-only CPU2 affinity. Report this as fresh-process
metadata replay plus one full object, not a repeat of all joined readbacks or
a power-loss/hardware durability test. No retry follows a failure.

## Outcome and remaining boundary

[Evidence](../evidence/stage18/DURABLE-D405-20261130-01/REPORT.md) records actual
results and costs. A passing retained-capture proof qualifies only this software
slice. Prospective Stage18 native/source/memory contracts, whole-capture and
whole-family limits, full operational/analysis costs, custody/access admission,
scientific decisions and execution authority remain separate. Stage17 stays
complete and is never rerun by this work. A conditional storage fit does not
establish scientific adequacy or permission to collect.
