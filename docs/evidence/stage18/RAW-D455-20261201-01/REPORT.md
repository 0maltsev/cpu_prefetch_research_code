# D455 cold native raw reconciliation

The same retained capture completes in11.96s versus D45435.63s, a2.98× total
speedup. Raw reconciliation falls30.81→7.19s (4.28×). Peak RSS is91.92MiB versus
84.99MiB. Exact D402 numerical processing remains about0.30s and its complete
result hash is identical. Both raw audits, joined sizes/hashes, counts, checksums,
FULL handling and drain observations exactly reproduce the accepted D386 results.
No observation is recollected and no queue/hardware experiment occurs.

The sealed native image is73440bytes, SHA256
`95b78f84c91d3b2fe1e066dad40c99218a67bfef5ea97eaf9c3c82ad123ee119`.
The adapter verifies its marker/ABI, uses bounded owned array copies and the
original independent stream hash/EOF/epoch guards, fsyncs and fully rereads the
joined candidate. The same fixed stand software limits and complete method
ancestry apply. Both original epochs and every historical audit remain unchanged.
The code manifest explicitly identifies the uncommitted software delta at probe
time; this is not a clean-release experiment qualification.

Eight Python cases pass normally and with debug allocation. They cover exact
oracle parity, every primary word mutation, wrong source/order/payload/checksum,
hash/epoch drift, quotas/deadlines, correct timestamp brackets, fresh/short-write
candidates and20001-row batch crossings. Five native cases pass normally and
under ASan/UBSan, including40 word mutants, invalid pointers/counts/overlap/index
bounds and an independent checksum golden. The initial wrapper test exposed an
unwrapped decoder exception and incorrectly rejected a permitted early consumer
invocation; error normalization and the test's actual invalid boundary are now
correct. Consumer linearization remains the publication-order requirement.

Targeted clang-tidy, formatting, protocol integrity, fixtures, canonical checks
and all494 implementation schemas pass. The native helper is cold-only and has
no measurement-worker link. It grants no source, release, scientific validity,
execution or next-capture authority. Existing default analysis remains unchanged;
the fixed production parent still must bind/select the exact qualified helper.

Stage18 remains unlaunched and BLOCKED. Continue with complete row/layout/memory,
archive and runtime feasibility, fixed supervision/exact admission, actual source
author/admission, final controls/family/observed exits and physical/access/clean
release readiness. Give a measured full estimate before launching. The reviewer
gate remains removed and completed Stage17 experiments remain preserved.
