# Far-clock transport investigation: no verified repair

The owner requested a fix and new run after runtime04's far-clock stop. D517
froze two bounded software comparisons before observing their results. Neither
demonstrates a transport fix sufficient to meet the unchanged qualification.
No production change or new campaign was made.

| Fixed sequence | Forward width | Reverse width |
| --- | ---: | ---: |
| Original transport A1 | 214ns | 398ns |
| Arrival-first B1 | 245ns | 357ns |
| Arrival-first B2 | 144ns | 255ns |
| Original transport A2 | 367ns | 363ns |
| Arrival-first control C1 | 269ns | 243ns |
| Compact arrival-first D1 | 376ns | 358ns |
| Compact arrival-first D2 | 241ns | 259ns |
| Arrival-first control C2 | 280ns | 358ns |

Each condition retains100000 round trips in each direction, the accepted
reader, pinned CPUs0/8, parent CPU2, the same private libraries and bounded
limits. All conditions finish normally with zero causal regressions; all
leaders are reaped and groups are gone. First contrast aggregate child time
is0.836s. These are short restored-state diagnostics, without the campaign's
isolation context or prescribed60s qualification spans. They do not prove the
original far-clock gate physically impossible or identify the physical cause.

The arrival-first candidate omits unused request payload fetches and timestamps
reply arrival before payload fetches. Its original three-line storage remains.
The second contrast changes only that storage to one aligned64-byte slot per
leg. Sequence numbers, release/acquire ordering and single-outstanding exchange
semantics are unchanged. Neither candidate is applied to production. Existing
source tests and accepted policies remain unchanged.

The compact contrast first failed at process creation because a copied baseline
had mode0644. The retained root bootstrap proof establishes that no raw/result
file existed before changing only executable permissions and resuming the exact
unstarted sequence. No observation was discarded or repeated for that setup
error. The original attempt, recovery script and bootstrap receipt are retained
in [the second packet](../TRANSPORT-D517-COMPACT-20261203-01/).

All1600000 timestamp tuples (eight conditions, both directions) remain on the
stand in eight6400000-byte diagnostic files, total51200000bytes. Only source,
manifests and small reports are copied here. No scientific raw/source or failed
evidence was deleted. Root report manifests retain every raw path/byte/hash.

The stand remains restored and runtime04 remains stopped. No fifth Window,
clock/Q15 owner or experimental capture was created. Its0/360 count and inactive
ETA remain. D518 prepares a separate exploratory-only coarser clock contract
for an explicit scientific decision; it is not accepted or activated.
