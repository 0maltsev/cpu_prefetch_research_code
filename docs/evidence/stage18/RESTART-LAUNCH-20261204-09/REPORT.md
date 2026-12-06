# D526 runtime09 repair, qualification and launch

Runtime09 is active on the stand. It started on4 December2026 at22:02:14 Moscow;
its fresh Window opened at22:03:06.672. Invocation
`dfa043625ff440cfa1c514e9583aa275`, main PID627218. The22:04:47 snapshot shows
216 retained source files and72 completed source-copy entries, all byte/hash/size
bindings identical to runtime04. No new source generation occurred. Independent
replay remains pending completion; no verified-bank capsule, clock/Q15 namespace,
execution admission or native collection exists yet. Observed collection0/360.
No failure capsule is present. Stage17 remains historically complete; Stage18
is running and incomplete.

The runtime08 failure was a controller-thread publication callback rejected by a
sink created on the native main thread. [D526 repair and native verification](../PUBLICATION-D526-20261204-01/REPORT.md)
preserves the strict default sink and adds an explicit serialized same-process
cold publication mode for this caller. The underlying first sink diagnostic is
retained. Nothing changes inside measurement, source selection, rates or analysis.
Native96 scoped normal/ASan-UBSan/TSan executions pass. Clean Release and all15
scoped strict generated-code reports pass. The exact6997880-byte worker SHA256 is
`2c73c4b8a487945fbde84f85c6827c77c6ca8dcf00947715675afc992bcf5dbf`, from clean
native source`e203ea50b2b475f831911168fbb108dedf3e3bc5`.

All39 stand SOFTWARE checks pass:680 Python cases, including two explicit skips,
and six native publication cases across normal/debug modes. The first34 checks
were retained unchanged. The initial publication SOFTWARE check could not load
GTest; its original35-record failure packet remains separate. Two byte-verified
pre-provisioned GTest libraries were supplied in a private SOFTWARE-only directory,
and only the remaining five checks ran. Source archive contents, original34 records,
worker/fixture hashes and exact dependency loader paths were authenticated before
continuation. No production image, old package, method or experiment was changed
by that dependency repair. Full commands, failed report, continuation, library
hashes and final39 records are retained here. The production worker has no GTest
runtime dependency. No full-matrix experiment was rerun for SOFTWARE qualification.

Clean operator source`1d091c91aa68ba51132e088f886b7a651d4f69dc` was installed with
12 unchanged native components from`aaac33b7`, the unchanged`5f7b1e85` clock helper,
and the repaired worker. Profile4 SHA256
`5d0d1ec39ca7cc8b1831c8194955675fe0fa34ed7a7649744b876637245bb9a2`.
Actual root installation verified60 historical evidence epochs, including the
post-grant runtime08 failure and restoration. CHECK invocation
`aefee23f50cc4a9490541ea9de63e306` completed successfully as`CHECKED_NO_WINDOW`.
The unit was armed without starting, then exactly one explicit RUN was dispatched.
All prior attempts, failed native metadata and closed qualification owners remain.
The first launch snapshot caught211/216 files during copying; the later separate
snapshot verifies216/216. Both remain, with the same invocation and Window binding.

The40–60h complete planning estimate was disclosed before RUN: approximately
6 December14:05–7 December10:05 Moscow. It covers retained-source replay,
near/far clock qualification and Q15, exact layout/admission, all360 captures,
reconciliation, lossless archives, exploratory analysis, finalization and restoration.
This is a planning estimate from measured components, not a measured complete
lifecycle or a guarantee. Keep the323120s finite service allocation inside the96h
operational cap, article target9 December21:00UTC, all180 settings/two blocks,
5s warmup/1s measurement, original offered rates, CLOCKv3 plus original strict
verdicts, stand-only authoritative raw storage and the5TB quota/reserves. Stop
and restore on first failure; no automatic retry, top-up or low-count repetition.

Remaining plan:

1. Complete independent replay of all72 original sources.
2. Pass fresh near/far clocks and Q15, then exact execution admission.
3. Collect360 captures, reconciling and retaining each under the original custody rules.
4. Complete exploratory analysis, seal final results and verify full restoration.

Only reports/manifests were copied to this PC. Its verified69238790-byte source
transfer duplicate and a reconstructible SOFTWARE fixture were removed. All stand
raw and failed evidence remain. Saved receipts are historical evidence and grant
no live authority. `verify_receipts.py` checks the saved launch bindings and source
identity; its result is`verification.json`.
