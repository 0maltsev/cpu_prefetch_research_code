# D398 disk-backed control-reader software qualification

**PASSED on the stand in211.214 seconds (3m31s).** The separate Stage18 reader
preserves every value/metadata field in the largest retained control and passes
two synthetic checks beyond the old256MiB limits. No scientific observation,
native qualification, historical-data modification or raw transfer occurs.
The unchanged Stage17 reader keeps its original limits and5s/1s method.

| Input | Canonical bytes | Page values checked | Logical scratch payload | Observed reader/comparison time |
| --- | --- | --- | --- | --- |
| Largest retained control |85,886,343 |All108 arrays plus all other fields |73,345,056B |40.387s |
| Synthetic uint64 addresses |268,435,481 |12,782,641 |102,261,128B |52.038s |
| Synthetic zero statuses |67,108,883 |33,554,433 |268,435,464B |116.254s |

The address input exceeds the old canonical-extent limit; the status input's
packed payload alone exceeds the old packed-memory limit. These are software
boundary fixtures, not new research data or accepted native control schemas.
Every synthetic value is checked, with source size/SHA and complete scratch
iterator hashes. No array regeneration or assumption of uniform real statuses
is introduced. Negative/mixed node errors and uint64/int64 boundaries are
independently covered by local tests.

## Source and resource evidence

The [full proof](stand-proof.json), [summary](summary.json),
[source bindings](source-bindings.json), [selection](source-selection.json),
[bounded body](probe-body.py), [hash-bound launcher](probe-launcher.py) and
[progress](stand-progress.log) retain the actual result. The
[local reproducer](verify_proof.py) independently repeats largest-control
selection over all180 control entries, checks source hashes/limits, calculates
synthetic extents and verifies the unchanged Stage17/scientific source files.
Original family/plan/publication/validation bindings and original archive
physical/canonical hashes/epochs all match. Standard JSON independently parses
the original control; recursive comparison visits10,149,477 tree nodes and
checks every array element and metadata field, with exact scalar types.
Originals stay authoritative and unchanged on the stand.

The process requests/verifies only its own CPU2 affinity, with600s wall,
540/550 CPU seconds,1GiB address space and at most512MiB logical scratch-payload
quota. Peak process RSS is454,672,384B, **including the complete standard-JSON
reference used for comparison**. This is not isolated reader RSS or a bound
for future native captures. Input hashing, reference construction and cleanup
are included in the total; case times cover reader/full comparison, with
synthetic expected-source hashing preceding them. These observations are
single software-qualification costs, not CPU-prefetch performance claims or a
scientific campaign ETA. The previously communicated estimate was3–6minutes,
with a ten-minute cap.

One private unlinked temporary file holds page words and any drain rows. Quota
checks count logical payload before writing; filesystem allocation is reported
separately. Actual allocated bytes were73,351,168 /102,268,928 /268,443,648B,
respectively. Block slack and filesystem metadata must be added to any future
admitted working-space budget. All three contexts close their files and remove
their temporary directories. Scratch is not durable custody; no original
working copy/archive is released. Only reports and code return to the PC.
The [final stand snapshot](post-proof-stand-state.json) shows original operator
and exit units inactive/successful, zero restarts.

## Implementation and verification

[Reader implementation](../../../../tools/stage18_control_reader_v1.py) and
[engineering decision](../../../decisions/0398-stage18-disk-backed-control-reader.md)
use an explicit immutable caller profile for input bytes, scratch payload,
page-array count, drain-row bytes and monotonic deadline. The adapter yields
nothing until complete original EOF/size/SHA verification. It does not close
the caller's binary stream. Other metadata has finite token/text/node/depth
limits; malformed grammar, duplicates, floats/nonfinite numbers, trailing data
and invalid UTF-8 fail. Scientific schema and archive admission remain external.

File-backed vectors preserve exact signed/unsigned words with64KiB logical staging
and repeatable positional reads, including interleaved iteration. Full
iteration verifies content hashes and file stamps; values remain provisional
until iterator EOF. Vectors expire at context exit. Drain records share the
same quota and obey a separate record-byte limit. Nested drain spools or page
arrays inside drain records fail closed; they are outside the supported
serializer shape, as with the old packed-page drain serializer.

All nine [Python development-mode cases](python-development-checks.log) pass,
covering independent standard/legacy-parser equivalence, nonuniform/error
values, numeric boundaries, repeated/interleaved reads, empty/null values,
input/hash/deadline/type errors, shared quotas, malformed evidence, real scratch
corruption including a content-hash-only fault, stream ownership and cleanup.
All ten [registered checks](ctest.log) pass: eight Stage18 suites plus legacy
discovery and full-capture validation. The
[final reader regression](reader-final-regression.log) also includes the last
content-hash fault assertion. [Format/protocol/schema/canonical checks](repository-checks.log)
pass. Only Python cold-reader code/test registration changes; native images
and measured worker/scientific code remain unchanged. Existing native
sanitizer evidence retains its original scope; no new native sanitizer claim
is made for this Python-only change.

The [initial regression command](ctest-initial-environment.log) passed nine
checks but could not import the old S180 capture validator because its launch
environment omitted `tools` from `PYTHONPATH`. The existing validator source
was unchanged; correcting the environment made its
[targeted regression](legacy-capture-regression.log) and the final ten-check
command pass. The [initial missing-module check](missing-reader.log) predates
the new reader. Neither software check failure caused a scientific retry.

## Remaining work

This qualifies one reader component on retained/synthetic bytes. It does not
qualify the native control writer/JSON value tree, larger actual mappings,
whole-capture memory, production profile, complete empirical validator or
custody/access admission. In particular, merely swapping a reader cannot
clear the old64GiB native cap or establish future whole-control bounds.

Next, budget/qualify the native writer and prospective whole-capture layout,
then complete the finite horizon/stability/repeated-block covariance design
and measured whole-pilot estimate. Durations, numerical conventions and
scientific counts remain unset in the unchanged planning profile. Stage17
stays complete; Stage18 collection has not started.
[Stage18 preparation plan](../../../STAGE18_PREPARATION_PLAN.md).

Changed/new Markdown links pass. [Global](document-check.log) and
[baseline](document-baseline-check.log) checks retain17 historical link errors
in eight unchanged files. [Evidence manifest](evidence-manifest.json) records
this packet, the new reader/tests and unchanged scientific-source bindings.
