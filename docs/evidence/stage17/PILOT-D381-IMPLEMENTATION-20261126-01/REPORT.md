# D381 admission cost repair: verified implementation

The shared metadata deadline remains 120 seconds. All 180 settings and scientific
methods are unchanged. Pure repeated metadata bounds now reuse exactly equal
consumed inputs within one bounded call; every capture is still checked against
its actual native layout. Every metadata result for all 180 captures is tested
against uncached evaluation, with later changed monitors/capacities and cross-call
freshness tested separately.

Live environment guards authenticate the original canonical plan bytes before
decoding instead of encoding the entire plan repeatedly. Compaction guards still
check exact on-disk owner bytes, same-process ownership, the lease, supervision
and actual control state; a typed fast encoder must exactly reproduce the
original JCS bytes. Tuple/non-string-key aliases and boolean/float changes are
rejected. Changed plans, sources, hardware, custody, windows, failed and closed
owners remain blocking.

Actual stand software comparisons used the unchanged original plan and image,
without hardware writes, qualification, payload reads or capture:

| Operation | Original | Repaired | Equality |
| --- | ---: | ---: | --- |
| Full resource arithmetic | 22.657 s | 5.605 s | Exact envelope/process/timing equality |
| Owner-record encoding | 0.362 s | 0.090 s | Exact original bytes |
| Plan identity check | 0.780 s | 0.0085 s | Exact SHA256 |

These are software-overhead checks, not empirical performance measurements or a
proof that future hardware gates will pass. The full actual native layouts,
resource/platform checks and signed admission still precede capture.

All 25 affected CTest suites passed in 208.47 seconds in an isolated root/PID
namespace with a matching session/procfs view. This covers launcher and cleanup,
clock/Q15, qualification export, platform, signed plan/resource/journal/authority,
source ownership, all four retained-history reservations, execution, restoration
and exit. Format, protocol, schema-fixture and canonical checks passed using the
recorded pre-provisioned dependency prefix. The C++ images, generator, helpers,
codec and existing native sanitizer/codegen evidence remain unchanged; the actual
stand preflight must authenticate them again before launch.

Initial diagnostics are retained transparently: unprivileged fixtures failed
required root ownership checks; the normal sandbox denied socket credentials;
host fakeroot could not inspect root procfs namespace; an initial isolated PID
namespace lacked a matching process-group session. The final root/PID/session
namespace resolves those test-environment limitations without changing production
checks. Protocol/format first lacked their pinned dependency/library paths;
the offline provisioned prefix resolved both. The affected suite also caught the
stale Q15 fixed evidence-root constant and stale source-author test locator.
D382 records the necessary prospective directory alignment. All final checks pass;
no scientific or operational attempt was consumed during these software checks.

The owner instruction authorizes exactly one new D381 invocation, separate service8
and root s180-d381-1. D380's completed source/clocks/Q15/plan proofs and restoration,
all earlier empty unadmitted reservations and original 36 schedules/108 files are
hash-bound and preserved. No source regeneration, historical relabeling, automatic
retry or Stage18 authority is introduced. Stand preflight, the start and its live
phase are recorded separately when performed. Stage17 remains incomplete.

[Final tests](d381-final-isolated-ctest.log),
[contract checks](d381-contract-checks-final.log),
[actual arithmetic/owner equality](d381-compare-cold.json),
[actual plan identity equality](d381-compare-plan-bytes.json).
