# D521 bounded diagnostic results — no reproduced failure or demonstrated repair

Both prespecified engineering diagnostics complete and restore successfully.
Each uses the current collector with100000 prime reads and10000000 deltas per
core on0/1, sealed descriptor execution, the qualified private runtime and the
existing isolated CPU placement. Resource counters are collected only outside
sampling; gap analysis/output occurs after both workers finish. Neither result
provides clock qualification, a candidate-selection rule or experiment authority.

| Compaction condition | Producer p99.999 | Consumer p99.999 | Sampling faults/switches | Gaps above10us |
| --- | --- | --- | --- | --- |
| Original1 | 2.396us | 2.959us | 0 / 0 | 0 / 0 |
| Campaign0 | 2.425us | 2.952us | 0 / 0 | 0 / 0 |

Sampling spans are approximately257ms each. Worker/leader cleanup, CPU
isolation and controller affinity restoration pass. The0 condition uses the
existing exclusive compaction guard and verifies its restoration to1 with an
empty lease. Both conditions retain their own source/config/image/output hashes
and actual restoration records. No governor, IRQ, frequency, clocksource or
scientific threshold was changed. The two conditions differ as planned; no
repeat was performed.

A successful diagnostic exit means completion and restoration. The retained
numbers satisfy the original p99.999 bound; this report does not claim a full
qualification PASS or a reconstructed live owner. The diagnostic main does not
issue a verdict for every per-core/cross-core qualification condition.

These observations do not reproduce runtime06's11.791/11.969us failure or its
preceding replay workload. They cannot establish that compaction, page faults,
interrupts, memory migration or a particular software defect caused that failure.
The original helper's disassembly retains timestamp-buffer initialization before
sampling. Independent review confirms that the inverse-ECDF rank, ps/us conversion
and inclusive10us limit correctly reject the failed values; a failed p99.999
over10 million deltas requires at least101 exceedances, not just one maximum.
Earlier D513 diagnostics already retained a few zero-fault11–14us gaps, which
does not identify their source or establish the current campaign mechanism.

No production change or new campaign was started. D522 separately proposes a
prospective20us exploratory upper-tail criterion; it remains unaccepted until
the owner's explicit choice. Keeping10us instead requires further diagnosis;
neither a passing diagnostic nor an unchanged retry repairs or reclassifies the
failed campaign. All raw/failed evidence and the diagnostic executable remain
on the stand. The verified unnecessary PC diagnostic executable is removed;
source/build records and bounded diagnostic reports remain here.
