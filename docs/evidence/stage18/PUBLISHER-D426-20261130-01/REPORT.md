# D426 — Native cold capture publisher: software verification

The separate Stage18 publisher now emits four independent raw streams, original
node order and a Stage18 control document from a D415 source-bound capture. It
checks prospective identities, source values, layout/shared ownership, metadata
work and output budgets, and returned artifact hashes. An owned prospective-row
snapshot survives sink callbacks. Partial originals remain retained on failure.
S180's publication function and all scientific inputs remain unchanged.

Eight focused native cases cover all ten paired package/hardware bindings,
the 200-second window, eighth-block ordinal1349, failed/unknown observations,
inconsistent source/layout/identity, quotas/deadlines and failed/false sinks.
The full affected selection passes **17/17 normally and 17/17 under ASan/UBSan**.
The registered cross-language check also passes in both builds: actual emitted
bytes match accepted deterministic arena/node replay, independent raw decoding,
phase checksums and both reconstructed joins. See [verification](verification.json),
[native proof](native-proof.json) and the reproducible test command below.

```sh
python3 -B tests/test_stage18_native_publication_v1.py --native \
  build/stage17-s180-native/dev-gcc16/cpu_prefetch_stage18_pilot_publication_tests
python3 -B docs/evidence/stage18/PUBLISHER-D426-20261130-01/verify_packet.py
```

The first build found a local shadowing warning; initial targeted static analysis
found optional-access diagnostics, unnecessary moves and widening arithmetic.
Those were repaired, and the intentional owned metadata copy is documented with
a narrow lint suppression and an observable mutation test. Final targeted static
analysis covers four affected translation units. Format/protocol/schema/canonical
checks pass. Historical documentation has 17 missing links in eight unchanged
files; the six changed documents have no broken local links. The packet records
that baseline without editing historical evidence.

These are software checks on this PC. Tiny sealed source fixtures and simulated
NUMA/lock/affinity observations are explicit. Only R0 exercises the software raw
runtime; other package cases test bindings with absent phase observations. No
native capture envelope, hardware/MSR operation, stand command, research source
generation or operational window was executed. Emitted timing/address/thread
details vary between invocations: reproduction means the checks pass, not that
all artifact hashes repeat. The proof binds the exact tested native image.

Six originals exclude two redundant S180 schedule copies; the authoritative
original source bank must remain retained and authenticated externally. The API
does not establish durable archive/frame custody, full D424 control acceptance,
physical residency, scientific validity or native release qualification. Input
work/output bounds are not whole-process RSS or interruptible I/O guarantees;
encoded-control rejection occurs after serialization and can leave five originals.
The test checker removes only its temporary synthetic output after checking it.

**Stage17 remains complete; Stage18 remains unlaunched and readiness BLOCKED.**
Next is bounded native family restoration/recovery and archive/frame custody
integration, followed by complete resource/time budgets, restricted access,
review and exact-release/readiness admission. The 26h41m20s fixed-window/recovery
floor is not an all-in estimate. No measurement count, scientific gate, retry
policy, storage release or authority changes here.

[Engineering decision](../../../decisions/0426-stage18-native-cold-capture-publication.md).
