# D422 — Bounded arena and original node replay

The separate Stage18 replay now binds one shared context's deterministic event
order, physical-index payloads and node permutation to native publication metadata
and original node/raw bytes. **All18 focused cases pass normally and under Python debug allocation; all four
registered regression suites pass.** No native collection, operational window or research
measurement started; physical mappings, immutability and custody remain unqualified.

## Implemented boundary

The [before record](before.json) and [expected missing-entry test](before-tests.log)
identify the absent integration at `41170bd`.
[D422](../../../decisions/0422-stage18-bounded-arena-node-replay.md) records the
engineering choices. The [new module](../../../../tools/stage18_pilot_arena_v1.py)
replays D411 and derives the block seed and namespaces from the exact shared context.
All48 bindings are covered; a context serves30 package/hardware/load settings.
Neither load, package nor hardware state enters arena/node derivation.

The owned reusable replay uses the accepted key/domain/Philox/rejection stream,
Fisher-Yates permutation, physical-record payload ordinal and canonical LP-BE64
content/order/cyclic-delta hashes. Zero padding is hashed in chunks. Native capacity
must be a power of two; line/page values remain explicitly declared. Packed event
order/payload and C+1 node permutation plus a uint32 histogram have a peak **logical
packed payload of32C+12 bytes**. Record-count, logical record-work bytes, packed
payload, finite lifetime and original deadline are explicit before allocation.
Interpreter/allocator/buffer overhead and nested analysis copies are excluded;
this is not RSS or whole-campaign admission. No automatic48-context cache exists.
The object is reusable within its original creator/lifetime and latches failures
on metadata/type/lifetime/packed-byte mutation.

Cyclic node statistics include wraparound, C+1 lines, logical pages, shortest period,
signed modal ties and inclusive one-percent tests. A failed node preparation gate
stays retained and blocks a success receipt before writes; it never reseeds.
The original `NODEORDER-U64LE-v1` file must have exactly C+1 words for every package,
match the complete replay, hash and EOF, and retain its original identity.
Canonical arena hashes and original node-file SHA use their distinct byte domains.

The adapter checks native arena hashes/layout and recorded shared context/identity/
lifetime flags plus **declared** records/queues address bounds. `node_bytes` is an
address, not a size. Those checks do not qualify actual mapping identity, readonly
protection, page placement or physical arena immutability. Prospective geometry
selection remains explicitly the caller's responsibility. D421 receives the owned
replayed arrays internally, preventing unrelated caller order/payload inputs.
Its [small FD extension](../../../../tools/stage18_pilot_publication_v1.py) anchors
nested reads to the retained outer root; old defaults and schemas remain intact.

All five original artifacts and source identities are reserved against outputs
before any inner write. Original FDs and namespace guards survive outer receipt
validation. Replay/owner/population checks finish before final joined hashes,
namespace/path checks and all seven original/output epochs; deadline is checked
last. Failure retains originals and private partial candidates. FULL and genuine
low/undefined effective counts retain their separate gates and authorize no retry.

## Fresh software evidence

- [Initial nine cases](initial-tests.log):9/9,59.755s. The
  [expanded pre-review suite](expanded-tests.log):16/16,78.315s. These are retained
  baselines, not final verification.
- [Final normal](normal-final.log), [Python debug allocation](python-debug-final.log)
  and exact commands/exits/counts are recorded in [verification metadata](verification.json).
  Normal regression passes4/4 in235.35s, covering D411, D421, D422 and unchanged
  S180 complete-capture validation. The18-case debug suite passes in114.49s.
  [18 cases](../../../../tests/test_stage18_pilot_arena_v1.py) cover three established
  native golden hashes, complete4096-record accepted-reference arrays/hashes/node
  summary, all48 context bindings/30 shared cells, limits/types/deadlines/rejection,
  original node words/hash/EOF/roles, declared addresses/pattern/lifetime, owned-array
  mutation, failed small-node patterns, both FULL phases,200seconds, wrong root FDs
  and mutation during schema or final replay-integrity work.
- The above-S180-ceiling **binding** test uses native-compatible2^21 records;
  no full2^21 replay, RSS or runtime claim is made. The frozen S180 wrappers/caps
  remain unchanged. No C++ production source/native boundary changed; Python
  development mode/debug allocation is the relevant check, not a new ASan result.
- [Repository checks](repository-checks.log) pass formatting, protocol integrity,
  schema/canonical fixtures,54 protocol artifacts,12 authoritative hashes and
  **475 implementation schemas**. The
  [strict output schema](../../../../config/schemas/stage18-pilot-arena-v1.schema.json)
  embeds existing phase contracts and distinguishes success/failure.
  [Schema checks](schema-check.json) validate the actual software reports and reject
  all82 authority/phase-order mutants.

[Review](review.json) records two P2 defects: missing native power-of-two capacity
validation and file guards preceding final replay-integrity work. The
[pre-fix reproduction](review-before.log) runs two cases and exposes three expected
failures, including both original-node and output mutation. The
[repaired reproduction](review-after.log) passes both. Final independent read-only
source review reports no remaining material findings.

[Reproduction](reproduce_arena.py) emits three [software reports](arena-proof.json)
from candidate seeded replays, explicitly substituted6events/s SOFTWARE source
expectations and constructed native metadata. The ordinary/FULL/200-second cases
retain their FAIL/UNRESOLVED measurement gates. No approved-rate research source,
physical performance result or empirical qualification is claimed. Temporary
source/raw/node/joined fixtures are cleaned; only reports persist on this PC.

[84 preserved byte bindings](source-bindings.json) include accepted science,
Stage17, original RNG/replay, native record/node construction and tests, D419/D420,
and D421 tests/schema. The deliberate D421 FD extension is separately recorded.
[Scoped links](document-scope.json) distinguish new documents from the
[global check's](document-check.log)17 pre-existing missing links in eight unchanged
historical files. The [manifest](evidence-manifest.json) binds this packet. Run
`python3 -B docs/evidence/stage18/ARENA-D422-20261130-01/verify_packet.py`
to verify it offline without generating observations or contacting the stand.

## Remaining work

Integrate all54 residency observations, hardware, private/shared cleanup and
recovery/restoration with actual native mapping/control evidence. Native artifact
custody and a Stage18-qualified publisher remain unqualified. Then complete the
bounded controller/custody path, whole memory/storage/analysis/runtime budgets,
restricted access, independent scientific review and release/readiness before
separate execution authority. Stage17 stays complete and is not rerun. The fixed
window/recovery floor remains26h41m20s, not a total ETA; the prospective seven-day
operational cap has not started.
