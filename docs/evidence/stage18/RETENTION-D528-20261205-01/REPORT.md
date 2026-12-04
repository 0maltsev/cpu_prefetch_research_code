# D528 checkpoint-budget composition repair

Runtime10 passes source replay72/72, selected near/far clocks, fresh Q15,
execution admission and actual start grant. Its first5s/1s capture completes and
publishes six originals. The first checkpoint then fails the parent retention
bound, before ACK/archive. All759MB of failed original evidence remain on the
stand; no raw payload was transferred to this PC.

The native deadline is anchored at the source deadline plus the already-admitted
worker/checkpoint/feedback allowances. Parent construction omitted the source
allowance from its maximum remaining interval. At the retained post-failure
restoration start, source time still had1,858,235,424ns remaining; feedback had
521,858,235,424ns remaining, above the old520s cap. The request arrived before
that timestamp. Both deadline clocks are CLOCK_MONOTONIC. This demonstrates the
20s omission without inventing a receive timestamp or attributing it to a clock
correction. [D528](../../../decisions/0528-stage18-checkpoint-budget-composition-and-eleventh-attempt.md)
records the exact engineering decision and one requested successor.

The production change adds existing source_loading_ns to the same parent sum:
540s for20/100/400/20. All admitted numerical budgets and the actual native/
parent absolute deadlines remain. No clock correction, clamping, deadline reset,
extra time allowance, measurement, retry or acceptance-rule relaxation is added.
The generic receiver and all14 production image bytes stay unchanged. Active
namespace11, authority12 and source permission11 get fresh ownership; profile5
and plan3 retain their fields and method.

The independent service regression fails on old code with520!=540. Final service
22 and actual socket/Store/archive/release/ACK cases4 pass normal/debug:52 scoped
executions. The positive uses explicit SOFTWARE30/10/10/10 allowances under the
existing fixture90s bound, completes early, archives eight objects, retires the
workspace, releases originals and acknowledges the same original absolute end.
The three negatives reject a request beyond the composed bound, beyond the caller
wait deadline and after scope expiry; each preserves all seven fixture originals,
keeps ordinal0 and sends no ACK. No durations are slept as measurements. The
first two negative-test attempts correctly hit an earlier owned-release gate;
those fixture mistakes and their corrected tests remain recorded. No production
change was made to obtain the negative results.

Additional namespace/config47 and admission/history63 cases pass normal/debug:
220 executions. Total focused Python272. Protocol validation passes3 immutable
snapshots,54 artifacts,12 authoritative hashes and527 implementation schemas.
Frozen handoff hashes and commands/logs are retained here. The original source
and old schemas/candidates remain unchanged; candidate11 changes only identity
and measured-budget evidence binding, with all numerical/method inputs preserved.

An existing unchanged SOFTWARE native IPC peer is built from the already-clean
9fc6e444 Release checkout to support the actual wire/ACK test. It is248208 bytes,
SHA256`41a0d6cd416808b86231dc2b06fb0270a19305bf8d6167031fdaedf2e841837a`.
Source clean state, generated metadata and unchanged production runner bytes are
verified before/after. It has no capture/hardware authority and is not one of the
14 production images. All staged runner/worker/clock and three prior SOFTWARE
fixtures match their original9fc6e444/e203ea50/5f7b1e85 manifests. No production
native rebuild or repeated native sanitizer/codegen audit is required for the
Python-only composition change; existing exact-byte qualification is retained.

The history gate adds19 runtime10 metadata capsules, source reservation and six
published raw bindings to the previous70 epochs:96 total. Admission streams exact
size/hash verification of all758,324,765 raw bytes once, then guards their file
epochs. All old qualifiers remain historical/closed. The native inventory is
four metadata plus six originals, no final ledger; final exists empty and exit
contains only its cold preparation, not completed final custody. Earlier local
assumption that these directories were absent was corrected against actual
read-only inventory before qualification. Nothing was deleted or adopted as an
accepted capture. Unknown/mutated files, transactions, changed grants/cleanup or
new final outputs reject admission.

Exact stand SOFTWARE43 checks, protected install, actual no-Window admission,
arming and complete calendar ETA precede one prospective runtime11. Keep all
180 settings/two blocks/360 captures, original72 runtime04 sources with fresh
independent replay,5s warmup/1s measurement, original rates, CLOCKv3 plus original
strict verdicts, zero counted Q15 faults, correctness/loss/control/custody gates,
5TB stand-only archive quota/reserves,321920s Window/323120s finite service inside
96h and9 December21:00UTC target. Stop/restore on first failure; no automatic
retry, top-up, source redraw, low-count repetition or Stage17 rerun. No runtime11
Window has started at the preparation stage recorded by this packet.
