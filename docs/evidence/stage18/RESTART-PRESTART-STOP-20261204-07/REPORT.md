# Runtime07 stopped before native waiting entry

Checked 4 December 2026 at 18:43–18:44 Moscow. Runtime07 stopped at 17:35:26
Moscow after about 37 minutes, invocation `e8a4814b2cf8492cb02ec1e11511d34a`.
Main/control PIDs are 0, exit status is 1, Restart=no, and service/recovery
cgroups are absent. No repair, restart or new measurements occurred in this
status check. The previous 40–60-hour completion estimate is inactive.

| Plan step | Result |
| --- | --- |
| Independent replay of all 72 original sources | PASS; workers reaped normally |
| Near 0/1 clock, approved D522 policy | PASS; original strict per-core FAIL retained |
| Far 0/8 clock, approved D522 policy | PASS; original strict cross-core FAIL retained |
| Q15 read/write qualification | Q15_RW_VERIFIED; no failure |
| Exact execution admission | Signed admission published |
| Native worker waiting/start boundary | STOPPED before waiting entry/start grant |
| Collection, archives and analysis | 0/360 captures; no Store transactions |

## Exact configuration contradiction

The worker exits with `Stage18 complete native sink budget differs` before
publishing its waiting entry. The source-pinned operator plan allocates
3,500,000,000,000 bytes for native output and 3,500,000,032,768 bytes for its sink:
only 32,768 bytes (32 KiB) of extra headroom. The Python service-plan validator
explicitly accepts this output+32,768 boundary. The qualified native worker
requires output+65,536 bytes (64 KiB), using its `maximum_entry` constant. Thus
this exact admitted plan cannot satisfy native prestart; it is short by 32 KiB.
The file-count limit is sufficient (4,096 versus required 3,242).

`budget-diagnosis.json` pins the plan, validator and native source hashes and
records the arithmetic. The observed rejection matches this deterministic
configuration contradiction. The software checks did not cover agreement of
the complete production plan with this actual native prestart predicate.

The next repair should align admission/plan headroom with the native entry bound
and test the complete request against the actual prestart boundary before another
source replay. This check changes no code, native image, scientific method or
historical outcome and issues no new campaign authorization.

## Qualification results and restoration

Near p99.999 is 11.988/12.016 us: within the approved 20 us exploratory bound,
outside original strict 10 us. Near cross-core widths are 137–143 ns and pass
both selected and strict cross-core criteria. Far p99.999 is 2.838/3.694 us and
passes both per-core bounds; its cross-core widths 229–276 ns pass selected
500 ns but fail original strict 200 ns/offset criteria. Both verdicts remain
in the saved records. This does not establish a repaired physical clock or
formal confirmation under the original strict protocol.

The normal root restoration capsule reports no errors: hardware value 0 verified
on CPUs 0/1/8; CPU isolation, controller affinity and maintenance restored;
compaction restored to 1. Direct observations show an empty compaction lease,
empty root isolated CPU set and absent service/recovery cgroups. No native start
grant was sent. Both clock helpers and Q15 were reaped normally without cleanup
overruns. These facts do not imply a completed operational-success publication;
that final phase was not reached.

Original source/qualification/failed evidence remains on the stand. Only bounded
control metadata is copied here. Stage17 remains historically complete; Stage18
is stopped and incomplete. `read_status.py` is the read-only extractor and
`stopped-status.json` contains the exact observed records and traceback.
