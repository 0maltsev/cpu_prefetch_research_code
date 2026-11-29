# D399: exact-source Stage18 raw-capacity candidate and publication ledger

Status: ACCEPTED ENGINEERING PREPARATION under the owner's continuation.
This prepares a separately boxed Stage18 allocation candidate. No Stage17
plan/validator, scientific method, offered rate, source generation, timing
window, count, readiness record or production resource profile is changed.
Native exact-layout/source-payload verification and admission remain required.

D397 used twice-expected capacities as an explicitly conditional engineering
scenario. D398 qualified a disk-backed offline reader; it did not qualify the
native writer, JSON value tree or native process budget. Inspecting the actual
source path finds that S180 records exact source counts after generation but
keeps its twice-expected raw capacities and producer attempt bounds.

For a once-only schedule with an authenticated exact count `n`, the producer
retains one row per offered event, including FULL. The consumer retains at
most one row per accepted event, including successful consumption during drain;
accepted events cannot exceed offered events. Empty polls are not primary
rows. Thus both raw capacities may cover the offered count without filtering
losses, latency outcomes or drain observations. Never use accepted counts,
measurement-only completed counts or an effective-count estimate as capacity.

The native generic service deliberately requires each raw capacity to cover
its producer attempt bound. Keep that invariant. A Stage18 candidate sets
both capacities and the execution attempt bound to `max(1,n)` after exact
source verification; the positive1 handles native service requirements for
an empty warmup without inventing an offered event. Empty measurement remains
rejected. The original source-generation ceiling remains unchanged. Preserve
source identity/hash, original offered count, source horizon, schedule, consumer
poll/drain limits, queue capacity, geometry, seeds and all other inputs. A
mismatch/overflow/budget failure stops preparation without source clipping,
regeneration or a new observation. This is no scientific stopping-rule change:
all original scheduled demands must still be attempted exactly once and
normally drained under the unchanged successful-completion gates.

[The helper](../../tools/stage18_native_memory_v1.py) rejects prospective
count-ceiling input, absent/malformed source bindings and counts exceeding the
original attempt bound or capacities. Its distinct candidate schema cannot
serve as an execution plan. The helper authenticates no source payload and
claims no admission. Callers must authenticate originals, recalculate exact
native layouts/monitoring/metadata bounds and pass the full versioned Stage18
resource/access/readiness/authority path before use. Historical source plans
and their original capacities remain unchanged.

The same module provides explicit capture/publication liveness accounting.
Replace the capture's two shared mappings by all six live family contexts,
then add declared retained native source vectors. Account for a primary copy
at a time during synchronous raw publication, or the control heap model during
subsequent JSON publication. Compare those peaks; do not automatically sum
the mutually exclusive raw-copy and control-tree costs. Explicit external
caps and sealed source pages are separate charges. Unknown sink retention or
control costs stay unknown. All output labels retain the distinction between
logical bytes, symbolic allocation models, requested caps and verified limits;
whole-memory upper bounds and resource certification remain unresolved.

The old symbolic control model has historical type-width/allocator assumptions.
Reusing it does not establish an actual C++ ABI, allocator/RSS certificate or a
new Stage18 writer bound. Filesystem page cache, real process/cgroup/locking
limits, publication/source staging and the complete operational process tree
must still be budgeted and verified separately. No native cap is raised here.

Verification: six Python cases; actual mapped software runtime completion with
exact capacities across all five packages and a failed measurement; a cold
100-million-event prospective layout without represented source allocation;
all24 native cases normally and under ASan/UBSan; nine Stage18 registered
suites. The initial native guard rejection is retained and was resolved in
the candidate/test inputs, without relaxing production code. Read-only full
hash verification of18 retained controls binds the real layout/count inputs.
The [evidence and resource ledger](../evidence/stage18/MEMORY-D399-20261130-01/REPORT.md)
record results, assumptions and next prerequisites. No scientific collection
or qualification/retry occurs.
