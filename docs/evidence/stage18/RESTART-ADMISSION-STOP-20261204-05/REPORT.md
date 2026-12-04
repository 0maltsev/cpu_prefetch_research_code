# Runtime05 passed prerequisites, then stopped at execution admission

Checked4December2026 at11:04–11:06 Moscow. Runtime05 stopped at00:55:57
Moscow after36m56s of service runtime, invocation
`d8465fe54c6a4849be305ce384a5e048`, main exit1. Main/control PIDs are0;
service and recovery cgroups are absent. No fix or restart was performed by
this status check. The previous40–60h completion estimate is inactive.

## Progress retained

| Step | Result |
| --- | --- |
| Independent replay of72 unchanged sources | PASS; workers reaped normally |
| Near0/1 clock, approved D518 policy | PASS; original strict policy also PASS |
| Far0/8 clock, approved D518 policy | PASS; original strict policy FAIL retained |
| Q15 read/write qualification | Q15_RW_VERIFIED; helper exit0, no failure |
| Exact execution admission | STOPPED on software AttributeError |
| Experimental collection | 0/360; native directory empty |

Near interval widths are133–143ns. Far widths are203–340ns, within D518's
500ns limit; its forward/reverse midpoint ranges are24.5/2.5ns, within100ns.
Far still fails the original strict200ns/±100ns interval criteria. This is the
approved exploratory result, not retrospective acceptance of the old method.

## Exact software failure

The deployed `stage18_demo_service_admission_v1.py` at line292 reads
`store.scope['binding_scope']` inside `Admitted.admit_execution`, called by
the service immediately after successful Q15. The live Store does not yet have
that attribute, producing **`AttributeError: 'Store' object has no attribute
'scope'`**. No execution-admission record or start grant is published.

Read-only inspection shows the inherited Store constructor initializes its
closed ownership state without `.scope`; opening the Store through its
`__enter__` lifecycle loads and verifies `scope.json` before assigning `.scope`.
The admission caller accesses the field before that lifecycle has run. The
service composition tests double the admission callback, leaving this real
Store/admission boundary uncovered despite the prior passing software checks.

The next repair must establish and verify the actual Store lifecycle at
admission, with a regression using the real Store boundary before another
campaign. No production code, policy, source realization, timing gate or
scientific observation was changed during this status check.

## Restoration and custody

The root normal-restoration capsule reports no errors: hardware values0 verified
on CPUs0/1/8; isolation, controller affinity and maintenance restored; compaction
restored to1. Direct observations show an empty compaction lease and root
isolated CPU set. Both clock helpers and the Q15 helper were reaped normally,
with no descendants, wait timeouts or cleanup overruns. The success observer is
inactive. Systemd currently exposes no detailed ExecStopPost process status;
no stronger operational-exit claim is inferred from that missing field.

All216 source/dependency files and failed qualification/admission evidence remain
on the stand. Only bounded control records and metadata are retained here; no
scientific raw data was transferred or deleted. `stopped-status.json` contains
the exact observations and traceback; `read_status.py` is its read-only
extractor. Stage17 remains historically complete; Stage18 is stopped/incomplete.
