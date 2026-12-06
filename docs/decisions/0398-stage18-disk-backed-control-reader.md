# D398: disk-backed Stage18 control-reader candidate

Status: ACCEPTED ENGINEERING WORK under the owner's continuation. This qualifies
an offline software candidate only, not a scientific schema, native writer,
production resource profile, changed horizon/count or execution authority.
The immutable protocol and all Stage17 validators/limits remain unchanged.

[D397](0397-stage18-control-array-resource-bounds.md) proves that the old
control representation can exceed the legacy256MiB packed-memory limit for
seven conditional contexts, and the canonical-extent limit for five. Preserve
every address and signed node-status integer, including errors and anomalous
values. The reader must not infer uniform arrays, regenerate their values or
replace actual observations with requested hardware state.

Add a separate [Stage18 reader](../../tools/stage18_control_reader_v1.py).
Callers must supply the exact original byte count/SHA256 and immutable limits
for input extent, scratch payload, number of page arrays, maximum drain-row
extent and absolute monotonic deadline. No production defaults are provided.
Originals remain authoritative; scratch never replaces archive custody.
No parsed document is yielded before full original EOF, size and hash match.
The binary input belongs to the caller and is never closed by this adapter.
Archive identity, physical hash/epochs and complete scientific validation
remain the integrating caller's responsibility.

Store all page integers as fixed little-endian64-bit values in one private,
unlinked temporary file, using64KiB logical numeric staging blocks. Python allocation overhead is
not included in that logical block length and still needs a process budget.
Return repeatable file-backed vectors, not per-observation Python integer
collections. Iterators use independent positional reads, verify scratch stamps
and content hashes at EOF, and expire with the parsing context. All iterator
values are provisional until complete iteration. This is cold analysis work,
never part of a measurement loop. It permits no new observations or missing
array values. Scratch writes fail before crossing the logical payload quota.

Drain rows share the same scratch quota as page arrays. Their compact JSON
records each obey an explicit row-byte cap and can be read repeatedly. Nested
drain spools or page arrays inside drain records are unsupported and fail
closed, as the old drain serializer also cannot encode packed page arrays.
Other metadata keeps the old bounded grammar: no floats/nonfinite numbers,
duplicate/nonstring keys, trailing data, malformed integer tokens or invalid
UTF-8; finite token/text/node/depth limits. Signed/unsigned page domains remain
int64/uint64. Negative node statuses are retained, not treated as valid NUMA
placement. Parsing is not scientific validation.

The scratch quota covers **logical payload**, not filesystem allocation-block
slack, directory metadata, full process RSS or whole-capture memory. Actual
allocated bytes are reported independently. Every future admitted resource
profile must also budget those costs, writer/DOM/serialization, source generation,
archive decode and other mappings. Context exit closes scratch on success or
Python exceptions; originals are neither released nor modified. No interrupted
publication/recovery or scientific-retry authority is introduced.

Verification compares complete synthetic trees with independent standard JSON
and the unchanged legacy parser, including boundary integers, repeated and
interleaved reads, all quotas, hash/extent/deadline rejection, malformed inputs,
real scratch corruption and cleanup. A finite stand software proof must read
the largest authenticated retained control, compare every field/value against
standard JSON, then cross both old256MiB boundaries using synthetic streams.
No scientific runs are performed. Exact source bindings, resource caps, observed
costs and limitations are recorded in the
[evidence packet](../evidence/stage18/CONTROL-D398-20261130-01/REPORT.md).

Native writer compatibility, actual future layouts, whole-resource profiles,
empirical-validator/access admission and the prospective pilot design remain
unqualified. This reader alone cannot clear Stage18 readiness.

Result: the finite stand proof PASSED in211.214s. The85,886,343-byte largest
control matches all fields/values against standard JSON; both synthetic
256MiB boundaries pass. Nine local cases and ten registered checks pass.
This changes no native writer or empirical/production admission status.
