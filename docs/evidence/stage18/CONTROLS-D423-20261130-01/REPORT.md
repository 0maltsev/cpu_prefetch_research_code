# D423 — Original control-evidence validation

The offline Stage18 adapter now validates recorded mapping, residency, hardware,
environment and cleanup evidence against a live D414 source pair and the complete
D411 capture declaration. All six affected registered suites pass; the new suite's
18 cases also pass under Python development mode and the debug allocator.
Stage18 remains unlaunched. No stand command, research measurement or new
operational window occurred. This is software verification using constructed
observations and an explicitly substituted six-event/second source bank.

## What changed

[The adapter](../../../../tools/stage18_pilot_controls_v1.py) reads a distinct
Stage18 control format through the unchanged D398 disk-backed reader. It checks
original file size/hash/EOF, identity and namespace, snapshots bounded metadata,
and keeps page arrays in their live scratch store. All 108 arrays for 54 ordered
queries are fully consumed and rechecked through final validation. Input, scratch,
array, metadata, record-count and deadline limits are explicit; these are not a
claim about whole-process RSS. Failed originals remain retained and only private
reader scratch is removed.

The full prospective declaration, exact source counts and last due arrival bind
the two native windows. Both terminal owner clocks must follow the last arrival;
consumer completion need not follow a producer clock sampled later. The adapter
checks nine region extents, original private/shared mapping observations, six
CPUID/MSR/thread/TLS groups, six environment/page-policy groups, DURING/alive-worker
observations and checkpoint ordering. Shared cleanup is bound to the exact block,
context and arena/node namespaces. Full uint64 MSR values retain unrelated bits.

Native uint32 CPU indices must fit declared affinity scratch before inherited
validation can shift by an index. Worker/controller placement and stack extents
must agree. Node IDs below 64 follow the supported x86-64 LP64 mapping mask; this
does not establish actual topology. The explicit complete hardware CPU set and
D415 layout selection remain caller-authenticated inputs. The receipt hashes those
inputs and explicitly keeps native layout binding and hardware qualification false.

The unchanged generic nine-region validator is reused through a private adapter
view. Its S180 schema alias never replaces the Stage18 input identity or original
hash. S180's fixed-duration parser remains unchanged; this path supports the
approved 5–200 second windows. No raw reconciliation, deterministic arena replay,
scientific validity, artifact release or capture advancement is granted here.

## Fresh verification

| Check | Result |
| --- | --- |
| Registered input, lifecycle, new controls, D398 reader and two legacy S180 suites | 6/6 pass, 187.18 seconds |
| Registered controls suite with `PYTHONMALLOC=debug PYTHONDEVMODE=1` | All 18 cases pass, 90.11 seconds |
| Format, protocol/schema fixtures and canonical checks | Pass; 54 protocol artifacts, 12 authoritative hashes, 476 implementation schemas |
| Actual receipt schema validation | Three software reports and one failure receipt pass; 46 invalid mutations rejected |
| Independent read-only review | Four material findings repaired; none unresolved |
| Preserved inputs/implementations | 92 files bound to base revision `5cba527` |

The changes are Python plus schema/test registration; no C++ behavior changed and
no new native sanitizer result is claimed. Before implementation the new import
failed as expected. Initial eight-case and expanded twelve-case checks passed.
Review then reproduced seven failing subcases across three test methods: unsafe
CPU bounds, inconsistent placement and completion before the last source arrival.
All three regression methods pass after repair. A separate real scratch-mutation
case initially failed; it now passes with cleanup-context and consumer-causality
regressions. No enormous affinity allocation was executed to reproduce the CPU
issue. An initial debug CTest selection ran before reconfiguration and found no
tests (exit 8); its log is retained, and the corrected registered run passed.

[The reproduced software receipts](controls-proof.json) cover H0, H1 and the
200-second window. [Their driver](reproduce_controls.py) constructs control
observations, substitutes tiny source rates and removes temporary fixtures. It
does not reproduce research hardware measurements. FULL control metadata remains
valid evidence without passing a separate zero-loss gate; no rerun is authorized.

The repository link check still reports 17 missing historical targets in eight
unchanged documents. All six changed Markdown documents pass scoped link checks;
the historical files are hash-bound, not edited. See [document scope](document-scope.json).

## Remaining work

Compose this evidence with D422 original raw/publication/arena validation under a
single source/layout/control identity and qualified native publisher. Establish
whole-family shared lifetimes, original artifact custody, MSR restoration and
60-second plot recovery. Finish the bounded controller/custody path, restricted
analysis access, complete storage/memory/runtime budgets and release/readiness
admission before collection. Requested and recorded hardware states remain
distinct from physical qualification. All 15 admission/authority flags remain
false in the new receipt. Stage17 and approved scientific sources are unchanged.

The approved eight-block pilot still requires 1,440 captures. Its fixed windows
and recovery alone total 26h41m20s; this is a lower bound, not an all-in ETA. The
seven-day operational cap has not started.

[Decision](../../../decisions/0423-stage18-original-control-evidence.md),
[verification record](verification.json), [review](review.json),
[preserved source bindings](source-bindings.json),
[file manifest](evidence-manifest.json). Check the packet offline with
`python3 -B docs/evidence/stage18/CONTROLS-D423-20261130-01/verify_packet.py`.
