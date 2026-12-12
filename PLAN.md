# Stage A Implementation Plan

**Stand deletion, 12 December 2026.** The owner reported that the bare-metal stand was deleted. The D532 per-capture tables, paired ratios, clock summary, receipt and dissertation supplement survive on the PC. The receipt describes custody on 6 December. For present availability of event-level data and earlier Stage 17 evidence, see the [preservation inventory](docs/evidence/stand-loss-20261212/README.md).

**Stage 18 exploratory results available, 6 December 2026.** The stand verified custody and exit for all 354 retained captures. The demo stopped on its registered zero-loss rule with six captures uncollected. All 180 settings have observations, 174 in both blocks. The first-article results include per-run latencies, paired comparisons, and the clock and precision limitations. The full campaign remains deferred. [Article results and figure](docs/evidence/stage18/D532-RETAINED-20261206-01/article/RESULTS.md).

**Stage 18 D532 successor running, 5 December 2026.** The stand started the new service at 17:00 Moscow. All 43 software checks and admission passed. The operational window is open and fresh source generation has begun, with 0/360 captures at the launch observation. Estimated completion is 7 December 09:00 to 8 December 05:00 Moscow. [Verified launch](docs/evidence/stage18/SUCCESSOR-LAUNCH-20261205-14/REPORT.md).

**Stage 18 successor frozen, 5 December 2026.** The owner approved a separate D532 exploratory demo. Its first prospective seed pair passed the unchanged address-pattern limits across all 12 contexts and 360 captures. Runtime13’s four archived captures remain in the closed family. The fresh-source package must pass stand qualification and time/resource admission before launch. [Successor evidence](docs/evidence/stage18/SUCCESSOR-D532-20261205-01/REPORT.md).

**Stage 18 stopped, 5 December 2026.** Runtime13 archived four captures before the first block’s far L2 node order failed the frozen 1% address-pattern limit. The stand has restored its settings. Offline replay covers all 12 contexts and reproduces the failure at capture 5. The current matrix is blocked. [Diagnosis and next scientific decision](docs/evidence/stage18/CONTEXT-D532-20261205-01/REPORT.md).

**Stage 18 runtime13 running, 5 December 2026.** The service started at 14:47:42 Moscow and copied all 72 source schedules. Independent verification is underway, with 0/360 captures accepted at launch. Both checkpoint repairs passed stand software qualification. Estimated completion is 7 December 06:47 to 8 December 02:47 Moscow. [Verified launch](docs/evidence/stage18/RESTART-LAUNCH-20261205-13/REPORT.md).

**Runtime13 in preparation, 5 December 2026.** The retained first checkpoint passed the 8 MiB reader on the stand. D531 aligns the native and analysis checkpoint ceilings and checks their compatibility during plan validation. Runtime12 acknowledged 0/360 captures. A fresh launch requires successful qualification and an updated ETA. [Checkpoint decision](docs/decisions/0531-stage18-checkpoint-budget-and-thirteenth-attempt.md).

**RUNTIME12 STOPPED AT FIRST ANALYSIS CHECKPOINT — 5 December 2026, 12:47 Moscow (verified14:00–14:02).** All72 source replays, both selected CLOCKv3 pairs, Q15 and execution admission pass. The first native capture completes and publishes six originals, but retention rejects “checkpoint byte quota exceeded”: the configured16MiB checkpoint ceiling exceeds the8MiB metadata allowance. No capture is acknowledged/archived (0/360). [Failure, retained progress and verified restoration](docs/evidence/stage18/STATUS-20261205-1400-12/REPORT.md). Main/control PIDs0; hardware/isolation/compaction restored. Six failed originals (758324577 bytes) remain on the stand, with about5.927TB free. No repair or retry in this read-only check; prior ETA inactive. Stage17 historically complete; Stage18 stopped/incomplete.

**D529/D530 RUNTIME12 RUNNING — 5 December 2026, 12:08 Moscow.** The exact RAW-clock preparation repair passes native sanitizer/clean Release checks and all43 stand SOFTWARE checks (760 Python cases, two optional skips, plus60 native cases). Protected106-epoch installation passes. The initial no-Window CHECK caught a perf-cache hard link; only that verified alias was removed, its failure preserved, and a fresh CHECK passes. One RUN opens its Window at12:09:40. All216 original source artifacts match and independent replay is pending completion. Fresh clock/Q15, execution admission and all360 captures remain pending (0/360); no failure recorded. [Repair, verified launch and remaining plan](docs/evidence/stage18/RESTART-LAUNCH-20261205-12/REPORT.md). Planning40–60h:7 December04:10–8 December00:10 Moscow; original finite service budget/96h ceiling, first-failure stopping and no automatic retry. PC transfer duplicate removed; stand raw/failed evidence retained. Runtime11’s physical fault remains unlocated. Stage17 historically complete; Stage18 running/incomplete.

**D529 Q15 CLOCK PREPARATION VERIFIED; RUNTIME12 PREPARATION — 5 December 2026.** Eight old stand SOFTWARE traces locate first-clock faults in libc/vDSO; all eight repaired traces report zero faults. The exact runtime11 fault address remains unknown. Final81 native normal/ASan-UBSan/TSan checks,280 integrated Python checks,528 schemas and clean Release audits pass. [Repair and verification](docs/evidence/stage18/Q15-D529-20261205-01/REPORT.md). The zero-fault gate, single prime/pass and D528 checkpoint fix remain. Stand43 SOFTWARE checks, protected106-epoch admission, actual no-Window check and complete ETA precede one fresh runtime12. All previous evidence/settings/finite limits remain. No runtime12 Window started; Stage17 historically complete, Stage18 incomplete.

**RUNTIME11 STOPPED IN Q15 — 5 December 2026, 02:00 Moscow (verified11:12).** Source replay72/72 and both approved clock pairs pass; H0 regular-stream Q15 counts one minor fault, so collection never begins (0/360). The same runner passed Q15 in runtime10; the physical fault source remains unknown. [Failure evidence and verified restoration](docs/evidence/stage18/STATUS-20261205-1112-11/REPORT.md). Main/control PIDs0; hardware/isolation/compaction restored. The requested repair is under software fault tracing before one fresh runtime12; zero-fault gate, full matrix and previous evidence remain. Prior ETA inactive. Stage17 historically complete; Stage18 stopped/incomplete.

**RUNTIME11 ACTIVE — 5 December 2026, 01:36–01:37 Moscow.** Independent source replay is running with16 runnable workers; all216 original source files remain and the author-complete capsule matches launch. No failure is recorded. Clock/Q15, execution admission and all360 captures remain pending (0/360); first live checkpoint ACK still unverified. [Read-only status evidence](docs/evidence/stage18/STATUS-20261205-0136-11/REPORT.md). Planning range remains6 December17:30–7 December13:30 Moscow, with first-failure stopping and no automatic retry. No repair, restart or new measurements in this check. Stage17 historically complete; Stage18 running/incomplete.

**D528 RUNTIME11 RUNNING — 5 December 2026, 01:23 Moscow.** The parent's checkpoint bound now includes the already-admitted source allowance (540s); original absolute deadlines and plan allowances remain unchanged. All43 stand SOFTWARE checks pass (744 Python cases, two explicit skips, plus50 native cases), including actual archive/release/ACK. Protected96-epoch admission, retained failed-raw hashes and no-Window admission pass. The new Window opened at01:24:27; all216 original source files are retained unchanged, with independent replay pending completion. Fresh clock/Q15, execution admission and all360 captures remain pending (0/360). [Repair, verified launch and remaining plan](docs/evidence/stage18/RESTART-LAUNCH-20261205-11/REPORT.md). Complete planning40–60h:6 December17:30–7 December13:30 Moscow; original finite service budget/96h ceiling, first-failure stopping and no automatic retry. PC transfer duplicate removed; stand raw/failed evidence retained. Stage17 historically complete; Stage18 running/incomplete.

**D528 RETENTION REPAIR VERIFIED; RUNTIME11 PREPARATION — 5 December 2026.** The parent omitted the already-admitted20s source allowance from its remaining checkpoint bound. The repair composes540s without changing any absolute deadline or plan allowance. Service/actual archive-release-ACK regressions52 and namespace/history220 normal/debug cases pass;527 schemas validate. [Repair and verification](docs/evidence/stage18/RETENTION-D528-20261205-01/REPORT.md); [one requested successor](docs/decisions/0528-stage18-checkpoint-budget-composition-and-eleventh-attempt.md). All14 production image bytes remain qualified and unchanged. Root43 SOFTWARE checks, protected96-epoch admission and complete ETA precede launch. No runtime11 Window started; Stage17 historically complete, Stage18 incomplete.

**RUNTIME10 STOPPED AT FIRST CHECKPOINT — 5 December 2026, 00:05 Moscow.** Source replay72/72, both approved clock pairs, Q15 and execution admission pass. The first warmup/measurement completes and six original payloads publish successfully. The controller rejects their checkpoint retention deadline: “requested retention budget exceeds parent limit.” No capture is acknowledged/archived (0/360); raw failed evidence remains on the stand. [Progress, failure boundary and verified restoration](docs/evidence/stage18/STATUS-20261205-0030-10/REPORT.md). Main/control PIDs0, native reaped/group gone, hardware/isolation/compaction restored. No repair or retry in this read-only check; prior ETA inactive. Stage17 historically complete; Stage18 stopped/incomplete.

**D527 RUNTIME10 RUNNING — 4 December 2026, 23:26 Moscow.** Q15 counter setup now precedes the specified counted fault bracket; zero counted faults and all other gates remain. Final native sanitizer checks, clean Release audits and all41 stand SOFTWARE checks pass (714 Python cases, two explicit skips, plus50 native cases). Actual installation verifies70 historical epochs and no-Window admission passes. The new Window opened at23:27:28; all216 original source files are retained unchanged, with independent replay pending completion. Clock/Q15, execution admission and all360 captures remain pending (0/360). [Repair, verified launch and remaining plan](docs/evidence/stage18/RESTART-LAUNCH-20261204-10/REPORT.md). Complete planning40–60h:6 December15:30–7 December11:30 Moscow; original finite service budget/96h ceiling, first-failure stopping and no automatic retry. PC transfer duplicate removed; stand raw/failed evidence retained. Stage17 historically complete; Stage18 running/incomplete.

**D527 Q15 REPAIR VERIFIED; RUNTIME10 PREPARATION — 4 December 2026.** The Q15 fault snapshot included counter creation/reset before the specified enable/traversal/disable bracket. The conformance repair preserves zero counted faults, one prime/pass and no retry; the exact runtime09 fault page remains unknown. Final66 native normal/ASan-UBSan/TSan executions and242 focused Python cases pass;526 schemas validate. [Repair and verification](docs/evidence/stage18/Q15-D527-20261204-01/REPORT.md); [one requested successor](docs/decisions/0527-stage18-q15-counter-setup-boundary-and-tenth-attempt.md). Clean exact runner audit passes; stand SOFTWARE checks, protected admission and complete ETA precede launch. The qualified publication worker/clock helper and original sources remain. No runtime10 Window started; Stage17 historically complete, Stage18 incomplete.

**RUNTIME09 STOPPED IN Q15 — 4 December 2026, 22:39 Moscow.** All72 retained sources pass independent replay and both clock pairs pass approved CLOCKv3. Q15 rejects the H0 regular-stream probe onCPU0 because it counts one minor page fault; collection never starts (0/360), so D526 publication remains unexercised by this attempt. [Failure diagnostic, retained progress and verified restoration](docs/evidence/stage18/STATUS-20261204-2242-09/REPORT.md). Native worker reaped/group gone, main/control PIDs0, hardware/isolation/compaction restored. No repair or retry in this read-only check; prior ETA inactive. Stage17 remains historically complete; Stage18 stopped/incomplete.

**D526 RUNTIME09 RUNNING — 4 December 2026, 22:02 Moscow.** The controller-thread publication repair passes native sanitizer checks, clean Release audits and all39 stand software checks (680 Python cases, two explicit skips, plus six native publication cases). Protected installation verifies60 historical evidence epochs; actual no-Window admission passes. The new Window opened at22:03:06; all216 original source files are retained unchanged and independent replay is pending completion. Clock/Q15, execution admission and all360 captures remain pending (0/360). [Repair, verified launch and remaining plan](docs/evidence/stage18/RESTART-LAUNCH-20261204-09/REPORT.md). Complete planning40–60h:6 December14:05–7 December10:05 Moscow; unchanged finite service budget/96h ceiling, first-failure stopping and no automatic retry. The initial missing GTest dependency was repaired only for SOFTWARE checks, preserving all earlier passing records and the failure. PC transfer duplicate removed; stand raw/failed evidence retained. Stage17 remains historically complete; Stage18 running/incomplete.

**D526 PUBLICATION REPAIR VERIFIED; RUNTIME09 PREPARATION — 4 December 2026.** A reproducer confirms that runtime08's controller-thread callback was rejected by its main-thread-bound sink. The fixed caller explicitly selects serialized cold publication; default ownership and all durability/failure guards remain. All96 scoped native normal/ASan-UBSan/TSan checks and210 focused Python cases pass. [Repair and verification](docs/evidence/stage18/PUBLICATION-D526-20261204-01/REPORT.md); [one requested successor](docs/decisions/0526-stage18-controller-thread-publication-and-ninth-attempt.md). The clean Release worker and all15 scoped generated-code reports pass; stand software qualification, protected admission and complete ETA precede launch. Full matrix, rates, original sources, CLOCKv3 and prior evidence remain. No runtime09 Window has started. Stage17 remains historically complete; Stage18 incomplete.

**RUNTIME08 STOPPED — 4 December 2026, 20:21 Moscow.** Replay, approved near/far clocks, Q15, execution admission and repaired native prestart pass. The start grant is sent and the first warmup/measurement phases execute, but first-artifact publication fails: “native sink receipt missing or different.” No capture is retained or archived (0/360); deeper publication cause remains unresolved. [Failure boundary, retained progress and verified restoration](docs/evidence/stage18/RESTART-COLLECTION-STOP-20261204-08/REPORT.md). Main/control PIDs are0, native cleanup and hardware/isolation/compaction restoration pass. No fix or restart in this check; prior ETA inactive. Stage17 remains historically complete; Stage18 stopped/incomplete.

**RUNTIME08 ACTIVE — 4 December 2026, 19:59–20:01 Moscow.** Independent source replay is running with 16 runnable workers; all 216 retained files remain, and the author-complete record matches its launch hash. No failure is recorded. Clock/Q15, execution admission and all 360 captures remain pending (0/360). [Read-only status evidence](docs/evidence/stage18/STATUS-20261204-1959-08/REPORT.md). The 6 December 11:45–7 December 07:45 Moscow planning range remains unchanged. No repair, restart or new measurements in this check. Stage17 remains historically complete; Stage18 incomplete.

**D525 RUNTIME08 RUNNING — 4 December 2026, 19:42 Moscow.** The sink-budget repair now rejects insufficient headroom before replay; the actual production-worker prestart regression passes normally/debug with the full prospective numeric budgets. All 37 stand software checks (666 cases, two explicit skips), protected installation and actual no-Window admission pass. The fresh Window opened at 19:43:37; all 216 original source files are copied unchanged and independent replay is underway. Clock/Q15, execution admission and all 360 captures remain pending. [Verified repair, launch and remaining plan](docs/evidence/stage18/RESTART-LAUNCH-20261204-08/REPORT.md). Complete planning 40–60h (6 December 11:45–7 December 07:45 Moscow), with the declared 89h45m20s service watchdog inside the unchanged 96h ceiling, first-failure stopping and no automatic retry. CLOCKv3 policy, full matrix, original sources and all failed evidence remain; the verified PC transfer duplicate is removed. Stage17 remains historically complete; Stage18 incomplete.

**D525 SINK REPAIR VERIFIED; RUNTIME08 PREPARATION — 4 December 2026.** Prospective admission now reserves the native worker's full 64 KiB entry ceiling; runtime08 adds only the missing 32 KiB of sink headroom. Boundary tests reject the failed configuration before replay. [Repair and verification](docs/evidence/stage18/SINK-D525-20261204-01/REPORT.md); [one requested successor](docs/decisions/0525-stage18-native-sink-headroom-repair-and-eighth-attempt.md). Actual native prestart integration, clean source, stand software qualification, protected admission and a complete ETA precede launch. All 180 settings/360 captures, original runtime04 sources, CLOCKv3 policy and prior evidence remain. No runtime08 Window has started; Stage17 is historically complete and Stage18 incomplete.

**RUNTIME07 STOPPED — 4 December 2026, 17:35 Moscow.** All 72 sources, both approved exploratory clock qualifications, Q15 and signed execution admission pass. The native worker then rejects its sink budget before waiting/start grant: Python admission allows 32 KiB headroom, while the actual native worker requires 64 KiB. Captures remain 0/360. [Exact mismatch, retained progress and verified restoration](docs/evidence/stage18/RESTART-PRESTART-STOP-20261204-07/REPORT.md). Main/control PIDs are 0; hardware, CPU isolation and compaction restoration pass. No fix or restart in this check; previous ETA inactive. Original strict clock failures remain disclosed. Stage17 remains historically complete; Stage18 stopped/incomplete.

**D523 RUNTIME07 RUNNING — 4 December 2026, 16:58 Moscow.** The approved exploratory 20 us per-core p99.999 policy is implemented and independently validated, with original strict outcomes retained. All 35 stand software checks (620 cases, two explicit skips), protected installation and actual no-Window admission pass. The fresh Window opened at 16:59:13; all 216 unchanged files from 72 original sources are copied and independent replay is underway. Clock/Q15, execution admission and all 360 captures remain pending. [Verified launch, custody repair and remaining plan](docs/evidence/stage18/RESTART-LAUNCH-20261204-07/REPORT.md). Complete planning 40–60h (6 December 09:00–7 December 05:00 Moscow), 96h hard ceiling, first-failure stopping and no automatic retry. This is an outcome-informed scientific relaxation, not an established physical repair. Prior attempts/diagnostics remain preserved; verified PC duplicates and obsolete software builds are removed. Stage17 remains historically complete; Stage18 incomplete.

**D522 APPROVED; RUNTIME07 PREPARATION — 4December2026.** D523 activates the explicitly approved exploratory per-core20us p99.999 bound, retaining the original strict10us verdict and all other gates. [Acceptance and one requested successor](docs/decisions/0523-stage18-demo-v3-acceptance-and-seventh-attempt.md). Implementation, independent numeric validation, native sanitizers, clean release, exact stand admission and a complete ETA precede launch. No runtime07 campaign has started. This is an outcome-informed scientific relaxation, not an established clock repair. All180 settings/360 captures and previous evidence remain; Stage17 is historically complete and Stage18 incomplete.

**RUNTIME06 STOPPED; DIAGNOSTICS COMPLETE — 4December2026.** Near per-core clock p99.99911.791/11.969us correctly fails10us; all72 sources verified and captures0/360. [Failure/restoration](docs/evidence/stage18/RESTART-CLOCK-STOP-20261204-06/REPORT.md). [Both D521 diagnostics](docs/evidence/stage18/CLOCK-D521-DIAG-20261204-01/REPORT.md) pass at2.396–2.959us with zero sampling faults/switches but do not reproduce the campaign or establish a repair. No new campaign is started. [D522 proposed20us exploratory criterion](docs/decisions/0522-exploratory-per-core-clock-tail-proposal.md) is unaccepted pending the owner’s choice; keeping10us requires further diagnosis. The old ETA is inactive. Stage17 remains historically complete; Stage18 is incomplete.

**RUNTIME06 STOPPED; D521 DIAGNOSIS — 4December2026.** Near per-core clock p99.99911.791/11.969us exceeds the unchanged10us gate; cross-core checks pass. All72 sources verified; captures0/360. [Failure and verified restoration](docs/evidence/stage18/RESTART-CLOCK-STOP-20261204-06/REPORT.md). The owner requests a repair and one new run; [bounded engineering diagnosis](docs/decisions/0521-stage18-recurring-per-core-clock-diagnostic.md) precedes any successor. No root cause or qualified repair is established yet; no restart has occurred and the old ETA is inactive. Stage17 remains historically complete; Stage18 is incomplete.

**RUNTIME06 ACTIVE — 4December2026,12:14 Moscow.** All72 retained sources have passed independent replay and workers are reaped. The run has advanced to platform/clock qualification; no failure is recorded. Clock results, Q15 and exact execution admission remain pending; captures0/360. [Read-only status evidence](docs/evidence/stage18/STATUS-20261204-1214-06/REPORT.md). The6December03:40–23:40 Moscow planning range and96h hard ceiling remain unchanged. No restart or new measurements in this check. Stage17 remains historically complete; Stage18 is incomplete.

**RUNTIME06 ACTIVE — 4December2026,12:05–12:06 Moscow.** Independent source replay is underway, about25 minutes into the Window; all216 files remain and16 workers are runnable. No failure is recorded. Clock/Q15 and execution admission are pending; captures0/360. [Read-only status evidence](docs/evidence/stage18/STATUS-20261204-1205-06/REPORT.md). The6December03:40–23:40 Moscow planning range and96h hard ceiling remain unchanged. No restart or new measurements in this check. Stage17 remains historically complete; Stage18 is incomplete.

**D520 RUNTIME06 RUNNING — 4December2026,11:40 Moscow.** The Store lifecycle repair is verified; all33 stand software checks and actual no-Window admission pass. The fresh Window opened at11:41:06;216 unchanged files from72 sources are copied and independent replay is underway. Clock/Q15, execution admission and all360 captures remain pending. [Verified launch, repair and remaining plan](docs/evidence/stage18/RESTART-LAUNCH-20261204-06/REPORT.md). Complete planning40–60h (6December03:40–23:40 Moscow),96h hard cap, first-failure stopping and no automatic retry. Original sources and accepted D518 policy remain; attempts01–05 are preserved. The verified PC transport duplicate is removed. Stage17 remains historically complete; Stage18 remains incomplete.

**D520 STORE REPAIR VERIFIED; RUNTIME06 PREPARATION — 4December2026.** The Store now opens and verifies its lease/scope before platform preparation; admission rejects closed owners. The exact original failure is reproduced and170 focused normal/debug cases pass. [Repair and verification](docs/evidence/stage18/STORE-D520-20261204-01/REPORT.md); [one requested attempt](docs/decisions/0520-stage18-store-lifecycle-repair-and-sixth-attempt.md). All180 settings/360 captures, original sources and accepted D518 policy remain. Stand software verification and exact no-Window admission precede launch. Planning40–60h,96h hard cap, first-failure stopping and no automatic retry. Prior attempts remain preserved; Stage17 is historically complete and Stage18 incomplete.

**D519 RUNTIME05 STOPPED — 4December2026,00:55 Moscow.** All72 sources, both D518 clock qualifications and Q15 pass. Execution admission then fails because the unopened Store has no `scope` attribute; no start grant or captures occur (0/360). [Failure, retained progress and verified restoration](docs/evidence/stage18/RESTART-ADMISSION-STOP-20261204-05/REPORT.md). Main/control PIDs are0; hardware, CPU isolation and compaction restoration pass. No restart; the previous ETA is inactive. Strict far-clock FAIL remains recorded alongside approved demo PASS. Stage17 stays historically complete; Stage18 is incomplete.

**D519 RUNTIME05 RUNNING — 4December2026,00:19 Moscow.** The explicitly approved D518 exploratory clock policy is implemented and bound through admission and final metadata, with strict outcomes retained. All33 stand software checks and actual no-Window admission pass. The new Window opened at00:19:53;216 unchanged source/dependency files are copied and independent replay is underway. Clock/Q15 and all360 captures remain pending. [Verified launch, policy scope and remaining plan](docs/evidence/stage18/RESTART-LAUNCH-20261204-05/REPORT.md). Complete planning40–60h,96h hard cap, first-failure stop and no automatic retry. Prior attempts/diagnostics remain preserved; Stage17 stays historically complete. This is an outcome-informed exploratory method change, not confirmation of the original strict protocol.

**D518 ACCEPTED; RUNTIME05 PREPARATION — 3December2026.** The owner approves a separate exploratory-only clock policy:500ns interval width,±250ns containment and100ns midpoint range. All original counts/per-core limits and360 captures remain; strict-policy outcomes will also be retained. [Scientific acceptance and one requested attempt](docs/decisions/0519-stage18-demo-clock-v2-acceptance-and-fifth-attempt.md). The two bounded transport diagnostics did not demonstrate a repair, so neither candidate is promoted. Explicit policy implementation, verification, clean release, exact admission and ETA precede a new Window; no runtime05 run has started. This is an outcome-informed method change, not confirmation of the original strict protocol. Stage17 remains historically complete.

**D516 RUNTIME04 STOPPED — 3December2026,20:11 Moscow.** All72 sources and fresh near-clock qualification pass. Far per-core checks also pass, but cross-core intervals248–347ns exceed200ns, with forward midpoint drift52ns above50ns. Q15/admission and all360 captures remain unstarted. [Exact rejection and verified restoration](docs/evidence/stage18/RESTART-CLOCK-STOP-20261203-04/REPORT.md). Main/control PIDs are0; hardware, CPU isolation and compaction restoration pass. No restart; the previous ETA is inactive. Failed/source evidence remains preserved. Stage17 remains historically complete.

**D516 RUNTIME04 RUNNING — 3December2026,19:34 Moscow.** Pacing/window-anchor and private-loader repairs pass fresh native/sanitizer and stand software checks; actual no-Window admission passes. The new Window opened at19:35:13; all216 retained source/dependency files were copied unchanged and independent replay is underway. Clock/Q15 and all360 captures remain pending. [Launch, evidence and remaining plan](docs/evidence/stage18/RESTART-LAUNCH-20261203-04/REPORT.md). Complete planning40–60h,96h hard cap, first-failure stop and no automatic retry. Prior attempts/diagnostics remain preserved; the original per-core failure's cause is unconfirmed. Stage17 remains historically complete.

**D516 RUNTIME04 PREPARATION — 3December2026.** The owner requests one new same-source attempt. D514 fixes active clock pacing and actual-first-window anchoring; D515 corrects private-library loading. Native32-case normal, ASan/UBSan and TSan checks pass; stand qualification and a new Window remain pending. [Repair](docs/decisions/0514-clock-active-pacing-and-actual-window-anchor.md), [loader](docs/decisions/0515-qualification-private-loader-provenance.md), [unchanged-scope restart](docs/decisions/0516-stage18-requested-fourth-attempt.md). All180 settings/360 captures, limits,96h cap and first-failure stopping remain. The prior per-core tail's cause is unconfirmed; all diagnostics are separate from accepted qualification.

**D511 RUNTIME03 STOPPED — 3December2026,15:57 Moscow.** All72 sources passed replay, but near-clock p99.999 gaps11.841/11.870us exceed10us; the corrected cross-core gate also fails. Far/Q15 and all360 captures remain unstarted. [Failure and verified restoration](docs/evidence/stage18/RESTART-CLOCK-STOP-20261203-03/REPORT.md). Main/control PIDs are0; hardware, CPU isolation and compaction restoration pass. No restart; the previous ETA is inactive. All failed/source evidence remains preserved.

**D511 RUNTIME03 RUNNING — 3December2026,15:22 Moscow.** Corrected clock software and actual no-Window admission pass. The new Window opened at15:23:05; all216 retained source/dependency files were copied unchanged, and independent replay is underway. Fresh clock/Q15 gates precede all360 captures. [Launch, validation and remaining plan](docs/evidence/stage18/RESTART-LAUNCH-20261203-03/REPORT.md). Planning40–60h;96h hard cap, first-failure stop, no automatic retry. Attempts01/02 remain preserved. Stage17 remains historically complete; legacy cross-core limitations are disclosed.

**D511 NEW RUN PREPARATION — 3December2026.** The owner requests one new same-policy attempt after the preserved runtime02 stop. Runtime03 retains all72 sources and360 captures; D512 repairs clock units, missing-exchange rejection and worker phase ordering. Native software tests pass16/16 in normal, ASan/UBSan and TSan builds. Corrected clean-image verification, stand software checks and admission remain before launch; no new Window has started. [Recovery scope](docs/decisions/0511-stage18-requested-third-attempt-same-retained-source-policy.md), [clock repair](docs/decisions/0512-stage18-clock-unit-completeness-and-phase-repair.md). Stage17 remains complete.

**D507 REPLACEMENT STOPPED — 3December2026,14:06 Moscow.** All72 sources independently verified, but near-clock p99.999 gaps11.789/11.821us exceed the unchanged10us limit. Far/Q15 and all360 captures remain unstarted. [Measured rejection and verified restoration](docs/evidence/stage18/RESTART-CLOCK-STOP-20261203-02/REPORT.md). Cleanup is normal; MSR, CPU isolation and compaction restoration pass. No automatic retry; the prior ETA is inactive. Failed evidence is preserved and Stage17 stays complete.

**D507 REPLACEMENT RUNNING — 3December2026,13:32 Moscow.** Runtime02 passed actual admission and started its separate approved Window. At13:34:19 all216 source/dependency files were copied unchanged, with generation=false, and independent replay was underway; no measurements yet. [Launch receipts, remaining steps and ETA](docs/evidence/stage18/RESTART-LAUNCH-20261203-02/REPORT.md). Then fresh clock/Q15,360 captures, validation/restoration follow automatically.40–60h is a planning range;96h is the hard cap. Stop on first failure, no further retry. Attempt01 is preserved; Stage17 stays complete.

**ROOT-PUBLISHED RESTORATION AUTHORITY REPAIRED — D510.** No-experiment admission caught a user-owned legacy diagnostic; admission now uses the identical isolation proof in the already hash-bound root-owned platform capsule, without altering old evidence or relaxing root software checks.18 normal/debug admission cases pass. [Failure, repair and passing root component receipts](docs/evidence/stage18/ROOT-CAPSULE-D510-20261203-01/REPORT.md). D507's replacement has not started; next are targeted clean qualification and actual admission. No Stage17 rerun or new measurements.

**RETAINED METADATA ENCODING REPAIRED — D509.** Root SOFTWARE integration caught an overstrict JCS parse before installation or a replacement Window. The helper now preserves and hashes the generator's original metadata bytes; independent accepted replay remains mandatory. All21 normal/debug custody cases pass. [Failure and repair evidence](docs/evidence/stage18/METADATA-D509-20261203-01/REPORT.md). D507's single retained-source restart remains approved; next are fresh clean stand checks and actual admission. No replacement experiment started.

**D507 APPROVED; RETAINED-SOURCE RESTART IMPLEMENTED — D508.** The owner accepted unchanged72-source reuse and one new96h Window with the existing deadline. Runtime02 preserves attempt01, rejects generation fallback, copies/hash-checks all216 original files and independently replays them into fresh ownership. [Implementation evidence and remaining stand gates](docs/evidence/stage18/RECOVERY-D508-20261203-01/REPORT.md). Local checks pass except the explicitly root-gated native-placement test, which remains for the stand. No replacement experiment or Window started; Stage17 stays complete.

**D506 VERIFIED ON THE STAND.** Clean repaired release `20952586` passes84 normal/debug SOFTWARE cases,513 implementation schema checks and its repair packet verifier. [Stand receipts and PC cleanup](docs/evidence/stage18/STAND-SOFTWARE-D506-20261203-01/REPORT.md). It is not installed/running; the exact D507 retained-source/new-window recovery decision is still pending. No new experiment or Window started.

**LIVE Q15 HANDOFF REPAIRED — D506.** The service now retrieves the checked live completion instead of passing its terminal receipt as authority.16 normal/debug cases and five integration checks pass; the ASan peer environment limitation is retained separately. [Repair evidence](docs/evidence/stage18/Q15-HANDOFF-D506-20261203-01/REPORT.md). The failed attempt stays stopped/preserved with zero captures. [D507 proposes unchanged-source reuse and one new four-day Window](docs/decisions/0507-stage18-retained-source-restart-proposal.md); exact scientific recovery acceptance, implementation and fresh qualification precede restart. Stage17 remains complete.

**STAGE18 DEMO STOPPED — 3December2026,02:10 Moscow.** All72 sources, both clock checks and Q15 completed, but the service passed a terminal receipt instead of the required live Q15 owner to execution admission. Zero of360 captures ran. [Failure, retained progress and restoration evidence](docs/evidence/stage18/DEMO-STOPPED-20261203-01/REPORT.md). MSR, CPU isolation and compaction restoration records pass; no restart or production change was made during the status check. The previous completion ETA is inactive. Stage17 remains complete.

**STAGE18 DEMO STARTED — 3December2026,01:05 Moscow.** The clean fixed service passed fresh stand software and actual no-experiment admission, then started the approved once-only360-capture campaign. At01:06:50 its original Window/source admission and source-author attempt were recorded; source preparation is active, not measurement collection. [Launch receipts, ETA and remaining plan](docs/evidence/stage18/DEMO-LAUNCH-20261203-01/REPORT.md). Next: source verification/layout, clock/Q15 qualification, conditional collection, validation and restoration.40–60h is a planning range;96h is the hard operational ceiling. Stop on first failure; no automatic retry. Stage17 remains complete.

**ARTIFACT GUARD API REPAIRED — D505.** The second no-experiment check passes actual trust/signer/resource/codec/budget preflight, then catches an incomplete outer digest-guard call. Both call sites now use the real API, which also replaces the permissive test double;28 focused normal/debug cases and three CTests pass. [Preserved failure and next gates](docs/evidence/stage18/GUARD-API-D505-20261203-01/REPORT.md). Fresh clean stand admission still precedes the once-only demo; no scientific source, Window or experiment started. Stage17 remains complete;40–60h planning range and89.756h total finite allocation are unchanged.

**SIGNER NAMESPACE REPAIRED — D504.** The first supervised no-experiment check correctly rejects the service’s wrong signing namespace, before any source permission or Window. The fix preserves original trust/key and also completes the recovery import closure;80 local normal/debug cases and three CTests pass. [Failure, restored state and remaining gates](docs/evidence/stage18/SIGNER-D504-20261203-01/REPORT.md). Next: fresh repaired release/stand checks and actual admission, then the approved source/clock/Q15/demo sequence. No experiment started; Stage17 stays complete;40–60h planning range and89.756h total finite allocation are unchanged.

**FIXED SERVICE IMPLEMENTED — D503.** The new service/admission/complete budget passes76 normal/debug SOFTWARE cases and three registered CTests. Privately pinned stand dependencies pass their smoke and all513 schema checks without system changes. [Evidence, 40–60h planning range and remaining gates](docs/evidence/stage18/SERVICE-D503-20261203-01/REPORT.md). The full prospective allocation is89.756h, not a completion guarantee. Next: clean operator release, fresh stand software checks, protected unit/resource admission, then the approved source/clock/Q15/360-capture sequence. No scientific bank, Window or experiment started; Stage17 stays complete.

**NATIVE RAW BACKEND BOUND — D502.** The extra cold reconciler passes six Release CTests and five native sanitizer cases; the actual stand controller passes18 normal and18 debug checks. The initial wrong-library failure is retained, and the stand remains restored. [Evidence and remaining gates](docs/evidence/stage18/NATIVE-BACKEND-D502-20261202-01/REPORT.md). Fixed service/admission integration and complete runtime/resource admission remain before fresh physical qualification and360 captures. No scientific bank, Window or experiment started; Stage17 stays complete.

**LARGE CONTROL COST MEASURED — D501.** A bounded stand SOFTWARE proxy processes234.1 MB of synthetic metadata: native JSON15.9s, Python reader156.8s, plus durable archive/two full readbacks; total180.2s. [Exact timings and limitations](docs/evidence/stage18/CONTROL-COST-D501-20261202-01/REPORT.md). This exposes a material omission in the old8.2-hour partial point; it is not the whole ETA. No research sources, Window, qualification or experiment started. Next complete the fixed service assembly and all-in measured admission, then qualify the stand once. Stage17 remains complete.


**NATIVE SOFTWARE COMPONENT VERIFIED — D500.** All15 scoped strict codegen reports,33 selected CTests and four SOFTWARE self-tests pass for clean native revision `aaac33b`. The root stand passes all28 normal/debug pre-start and simulated-placement checks. [Evidence, preserved setup failure and scope](docs/evidence/stage18/NATIVE-SOFTWARE-D500-20261202-01/REPORT.md). Verified PC transport duplicates (126.7 MB) are removed. Fixed service assembly, complete measured admission and fresh physical qualification remain before collection. No scientific bank, Window or experiment started; Stage17 stays complete.


**NATIVE JOIN TEST RELEASE BUILD REPAIRED — D499.** Malformed-record fault injection now checks its fixture index before mutation. The exact strict Release compile passes and all26 checks pass normally and with ASan/UBSan; production queue/codec code is unchanged. [Evidence and current release limits](docs/evidence/stage18/NATIVE-JOIN-TEST-D499-20261202-01/REPORT.md). Native qualification still needs its stand-only software checks; fixed service assembly and complete measured admission remain before physical qualification/collection. No scientific bank, Window or experiment started. Stage17 remains complete.

**NATIVE QUEUE RECEIPT RENEWED — D498.** The new ELF/tool receipts now bind exactly the same reviewed queue-operation bytes under both disassemblers. The unmodified strict checker passes and rejects its mutant; historical review is preserved without a new human-review claim. [Exact comparison and activation limits](docs/evidence/stage18/NATIVE-QUEUE-RENEWAL-D498-20261202-01/REPORT.md). Next rerun the original release gates in the same updated clean checkout, then complete fixed service assembly and measured admission before physical qualification/collection. No scientific bank, Window or experiment started; Stage17 stays complete.

**DEMO CONTROL READER QUOTA VERIFIED — D497.** The declared monitoring capacities can exceed the parser's legacy10-million-node ceiling. A frozen explicit resident-node quota is now supported; the old default and all byte/hash/scratch gates remain. All11 reader cases pass normally/debug and three control/archive compatibility suites pass. [Evidence and remaining admission work](docs/evidence/stage18/DEMO-CONTROL-QUOTA-D497-20261202-01/REPORT.md). The clean native build is undergoing strict codegen qualification; fixed service assembly and complete measured admission remain. No scientific bank, physical qualification, Window or experiment started. Stage17 remains complete.

**DEMO QUALIFICATION DEADLINES / BOUNDED CLEANUP VERIFIED — D496.** Near/far keep their original stage cutoffs and preserve the later shared Q15 deadline. Both qualifiers now use bounded held-leader cleanup; uncertain ownership remains held and blocks another transport. All28 clock and38 signed SOFTWARE Q15 cases pass normally/debug;17 child-owner cases and513 schemas pass. [Evidence and remaining launch work](docs/evidence/stage18/DEMO-DEADLINES-D496-20261202-01/REPORT.md). Next assemble the fixed qualified service, complete measured admission and qualify the clean release/stand. No scientific bank, physical qualification, Window or experiment started; Stage17 stays complete.

**DEMO NATIVE REQUESTS / PROTECTED NAMESPACE VERIFIED — D495.** Current360 requested captures compile from pinned controls; all76 affected checks pass normally/debug both locally and on the root stand. The new private `/var/lib/cpu-prefetch-stage18` parent passes actual ownership checks; the fresh campaign leaf remains absent. Cold layouts expose a4.83GB maximum mapping and about1.07TB raw wire ceiling. [Evidence, partial resource arithmetic and limits](docs/evidence/stage18/DEMO-REQUESTS-D495-20261202-01/REPORT.md). Five registered checks and513 schemas pass. Next complete the admitted measured budget and fixed qualified service/source admission, then qualify the clean release and stand. No scientific bank, physical qualification, Window or experiment started. Stage17 remains complete; all180 settings and the four-day cap remain fixed.

**DEMO SOURCE PHASE / PROSPECTIVE INPUTS VERIFIED — D494.** One original-window source phase now authors all72 frozen jobs, performs one accepted parallel replay and retains the actual bank owner through downstream work and closure. All16 cases pass normally/debug on the root stand; five registered checks and512 schemas pass. The prospective360-capture seeds/declaration and a2.89GB source-payload ceiling are saved. [Evidence, limits and next work](docs/evidence/stage18/DEMO-SOURCES-D494-20261202-01/REPORT.md). Next bind current native requests/resources, the full measured ETA and qualified service/source admission, then qualify the clean release and stand. No scientific bank, physical qualification or experiment started. Stage17 remains complete; all180 settings and the four-day cap stay fixed.

**DEMO CAMPAIGN WINDOW / EXTERNAL EXIT VERIFIED — D493.** The original four-day budget now covers preparation through external exit, and the same actual finalizer publishes a handoff for a separate controller-exit observer. All19 exit checks pass normally/debug on the stand,28 budget/window checks pass in both modes, an actual systemd observer proof passes, four registered checks and512 schemas pass. [Evidence, deployment fixes and limits](docs/evidence/stage18/DEMO-EXIT-D493-20261202-01/REPORT.md). Next connect the fixed qualified outer/source admission, authenticate the complete measured ETA/resources and qualify the exact clean release and stand before360 captures. No scientific source bank, physical qualification or experiment started. Stage17 remains complete; all180 settings and the four-day cap remain fixed.

**DEMO FINAL FAMILY/NATIVE EXIT VERIFIED — D492.** The prospective finalizer now binds the closed collection owner to original native/ACK/Store lineage, archived-control reconstruction, family consistency and actual native cleanup/restoration. All12 new checks pass normally/debug on the stand; three controller compatibility cases,14 family cases, three adjacent suites and512 schemas pass. [Evidence, limits and remaining work](docs/evidence/stage18/DEMO-FINAL-D492-20261202-01/REPORT.md). No raw reconciliation or quantile analysis is repeated. Next connect the fixed qualified outer/external controller-exit observer, complete measured ETA/resources and exact clean-release/stand qualification before360 captures. No scientific source bank, physical qualification or experiment started. Stage17 remains complete; all180 settings and the four-day cap remain fixed.

**DEMO FIXED CONTROLLER VERIFIED — D491.** The private driver now connects one start grant, live source/checkpoint service, original-derived analysis, lossless archive/release/ACK and owned child cleanup/platform restoration. All15 controller cases pass on the stand normally/debug;12 production no-grant cases, three adjacent checks and512 schemas pass. [Evidence, review fixes and scope](docs/evidence/stage18/DEMO-EXECUTION-D491-20261202-01/REPORT.md). Positive grants went only to a separate SOFTWARE peer; no scientific bank, physical qualification or experiment started. Next finish archived-family/operational-exit composition and the fixed qualified outer, then complete measured ETA/resources and exact clean-release/stand qualification before360 captures. Stage17 remains complete; all180 settings and the four-day cap stay fixed.

**DEMO NATIVE LIFETIME VERIFIED — D490.** The supervisor lease now precedes fork and owns the leader/descendants through cleanup. All17 kernel cases pass normally/debug; three registered checks,15 isolation and34 platform cases and512 schemas pass. The stand passes12 actual no-grant pre-start cases (normal/debug),17 lifetime and two simulated-placement cases. [Evidence, review fixes and scope](docs/evidence/stage18/DEMO-CHILD-D490-20261202-01/REPORT.md). No source bank, physical qualification or experiment started. Next connect qualified admission/start and final family/exit/restoration, complete measured ETA/resources and exact clean-release/stand qualification before360 captures. Stage17 remains complete; all180 settings and the four-day cap stay fixed.

**HISTORICAL Q15 SCHEMA CHECK REPAIRED — D489.** The previously disclosed failure mixed a current runtime with a frozen historical image schema. The test now uses independently hash-pinned historical release metadata. All16 authority cases pass normally/debug; all16 demo signature compatibility cases pass. [Evidence and scope](docs/evidence/stage18/DEMO-HISTORICAL-SCHEMA-D489-20261202-01/REPORT.md). Production, frozen schemas and completed Stage17 results are unchanged. Continue native-child supervision/admission, final family/exit, complete measured ETA/resources and exact release/stand qualification. No demo run or source bank has started.

**DEMO GUARDED HANDOFFS VERIFIED — D488.** All18 targeted cases pass normally and with Python debug allocation/ASan/UBSan peer; all five final affected demo suites and512 schemas pass. [Evidence, discovered fast-path gap and fixes](docs/evidence/stage18/DEMO-HANDOFF-D488-20261202-01/REPORT.md). Actual live platform/native/witness bindings now protect source sends, primary release and both ACK checks; original retained D482 samples are checked inside the existing live reader too. Privileged OS facts remain simulated. Next compose the actual outer admission/start/supervision controller and final family/exit, complete measured ETA/resources and exact clean-release/stand qualification before360-capture collection. No scientific bank or run started. Stage17 remains complete; all180 settings and the four-day cap stay fixed.

**DEMO PERSISTENT Q15 SESSION VERIFIED — D487.** All37 software cases pass normally/debug, including actual signatures, sealed peer/pipe barriers, complete process cleanup and durable finalization failures. [Evidence, review fixes and scope](docs/evidence/stage18/DEMO-Q15-SESSION-D487-20261202-01/REPORT.md). Five registered checks, three unchanged write-gate cases and512 schemas pass. Privileged hardware/deployment facts are simulated; no physical qualification or measurements occurred. Next connect guarded source/checkpoint/phase checks, exact admission/family/exit, complete measured ETA/resources and exact clean-release/stand qualification before360-capture collection. Stage17 remains complete; all180 settings and the four-day cap stay fixed.

**DEMO Q15 SIGNATURES VERIFIED — D486.** All16 demo carrier/signature checks pass normally/debug;512 schemas and protocol/fixture/canonical/format checks pass. [Evidence and disclosed legacy failure](docs/evidence/stage18/DEMO-Q15-AUTH-D486-20261202-01/REPORT.md). One adjacent Stage17 compatibility case fails independently on an obsolete pinned-image schema; its files and completed results remain unchanged. The new demo verifier uses independently qualified current image/source/profile bindings. Next connect persistent Q15-R/W, guarded controller/phase checks, exact admission/family/exit, complete measured ETA/resources and exact clean-release/stand qualification. No physical qualification, source bank or measurements started; all180 settings,360 captures and the four-day cap remain fixed.

**DEMO CLOCK TRANSPORT VERIFIED — D485.** Fresh near/far qualification now binds the actual guarded demo owner, unchanged evaluator/counts and original four-day scope. All20 software cases pass normally/debug;34 platform and14 isolation compatibility cases, three registered checks and all511 schemas pass. [Evidence and scope](docs/evidence/stage18/DEMO-CLOCKS-D485-20261202-01/REPORT.md). The sealed endpoint emits synthetic records; no physical clock qualification or stand change occurred. Next integrate persistent Q15-R/W and guarded controller/phase checks, exact admission/family/exit, then complete measured ETA/resources and exact release/stand qualification before360-capture collection. Stage17 stays complete; all180 settings and the four-day cap remain fixed.

**DEMO PLATFORM GUARD VERIFIED — D484.** D482/D483 now has a separate owned guard and fixed supervised recovery component. All34 platform cases pass normally/debug, including actual owner death and pidfd exit checks;14 original-guard and14 isolation cases, both registered entries and all510 schemas pass. [Evidence, review fixes and scope](docs/evidence/stage18/DEMO-GUARD-D484-20261202-01/REPORT.md). Privileged OS/deployment operations are simulated in this proof; no physical qualification or experiment is claimed. Next integrate clock/Q15 and guarded source/checkpoint/phase validation, exact admission/family/exit, complete measured ETA/resources and exact release/stand qualification before launch. The stand remains unchanged/idle. Stage17 is complete; all180 settings,360 captures and the four-day cap remain fixed.

**DEMO PLATFORM METHOD ACCEPTED — D483.** The owner selected option1 and approved D482's guarded0 regime for the360-capture demo, with supervised recovery and exact original-value restoration. [Acceptance and immutable bindings](docs/decisions/0483-demo-locked-compaction-owner-acceptance.md). The scientific choice is resolved. Implement/test the demo-specific guard/recovery and qualification route, complete measured ETA/resources and exact release/stand admission before launch. The stand has not been changed; no source bank, window or collection started. Stage17 remains complete; all180 settings and the four-day cap remain fixed.

**DEMO PLATFORM DECISION PENDING — D482.** D481 isolation/placement software verification is complete. The old locked-page compaction approvals explicitly exclude Stage18; the stand currently reads1 with an empty lease and no active research unit. [D482](docs/decisions/0482-demo-locked-compaction-extension-proposal.md) prepares a versioned, demo-only guarded0 extension with exact supervised restoration; it is inactive pending the owner's scientific choice. No setting, scientific bank, window or measurement changed. After selection continue qualification/recovery/exact admission, complete measured ETA/resources and exact release/stand qualification before the approved360-capture demo. Stage17 remains complete; all180 settings and the four-day cap remain fixed.

**DEMO ISOLATION OWNER VERIFIED — D481.** The separate four-day OS owner now binds actual preparation, ordered placement, the actual no-grant production child and bounded restoration to the demo programme. All16 software cases pass normally/debug; both registered entries, the unchanged native-process compatibility entry and all509 schemas pass. [Evidence and limits](docs/evidence/stage18/DEMO-ISOLATION-D481-20261202-01/REPORT.md). Systemd/cgroup/scheduler/privileged observations are simulated in these tests; physical qualification remains pending. Next connect clock/Q15 and supervised compaction/restoration, exact admission/release and final family/exit, then complete the measured total budget and exact release/stand qualification before launch. No scientific bank or collection started; Stage17 remains complete.

**DEMO STAND LOADER CHECK PASSED — D480.** The retained verified production image loads on the authorized stand and reaches its first argument-count guard with the exact expected rejection, without input FDs, start grant or experimental work. [Actual report and precise limits](docs/evidence/stage18/DEMO-LOADER-D480-20261202-01/REPORT.md). This is loader compatibility only; complete runtime/library/codegen/physical/readiness qualification and measured ETA remain pending. Next complete fixed outer stand environment/admission and final restoration/family/exit composition before launch. No scientific source bank or collection started; Stage17 stays complete.

**DEMO PRODUCTION PRE-START VERIFIED — D479.** The sealed input/programme/Store binding and owned child boundary now run against the actual clean optimized production worker, with no start-grant method or execution issuer. Nine cases pass normally and with Python debug allocation; actual executable/environment/entry identity, EOF stop, failed-start pidfd cleanup and unchanged output evidence are checked. All 508 schemas pass. [Evidence and remaining plan](docs/evidence/stage18/DEMO-PRESTART-D479-20261202-01/REPORT.md). The verified image is retained; the temporary checkout/build outputs were removed from this PC. Next: fixed outer stand environment/readiness owner and exact admission, complete measured ETA/resources, physical qualification and final restoration/family/exit composition before launch. The fresh stand check reports no active research service; no scientific source bank or collection started.

**DEMO OPTIMIZED FACTORY BUILD FIXED — D478.** A strict GCC 16 Release build exposed a capture-definition ownership/inlining diagnostic. An explicit unique_ptr-to-shared_ptr handoff fixes the build without warning suppression or scientific/hot-loop changes. All five existing capture/lifetime cases pass normally/ASan/UBSan and targeted static checks pass. [Evidence and source-cleanliness limits](docs/evidence/stage18/DEMO-FACTORY-D478-20261202-01/REPORT.md). Next rebuild the committed fix from an actually clean checkout for owned production-worker pre-start tests, then finish outer supervision/admission, complete measured ETA and physical/release qualification before launch. No scientific source bank or collection started.

**DEMO CHECKPOINT CYCLE VERIFIED — D477.** The fixed coordinator now owns source-pair reacquisition, original-derived analysis, archive verification, scratch retirement and separate primary release; it closes the pair and bounded Store operation before ACK. Both final pre-send checks consume the actual live scratch owner, so changed/saved completion metadata cannot allow continuation. Nine distinct cases pass normally and with Python debug/sanitizer peer, including genuine low-count FAIL and measurement FULL; both existing controller/capture compatibility entries and 507 schemas pass. [Evidence and remaining plan](docs/evidence/stage18/DEMO-CYCLE-D477-20261202-01/REPORT.md). Next: fixed outer stand supervision/exact admission, complete measured ETA, and exact clean-release/physical/resource qualification before launch. No scientific source bank or collection started. Data target: before 10 December 2026 Europe/Moscow, within the accepted four-day ceiling.

**DEMO SCRATCH RETIREMENT VERIFIED — D476.** The owned two-file joined workspace now bridges final guard epochs into actual verified custody, closes/censuses aliases, durably records intent, quarantines/unlinks/fsyncs only its derived files and retains uncertain prefixes. Completed live proofs remain checkable after bounded Store exit at the original deadline. Seventeen distinct software cases pass in normal/debug/sanitizer-peer modes; three existing retention/release/capture integration entries and 507 schemas pass. [Evidence and remaining plan](docs/evidence/stage18/DEMO-JOINED-D476-20261202-01/REPORT.md). No extra full candidate read pass or scientific setting changes. Next: compose the fixed checkpoint coordinator and stand supervisor/exact admission, measure the complete ETA and qualify the exact clean release/stand before launch. The stand has no active research service; no scientific source bank or collection started. Data target: before 10 December 2026 Europe/Moscow, within the accepted four-day ceiling.

**DEMO FAMILY ASSEMBLY VERIFIED — D475.** Separate demo projection and final family checks now require every one of the 360 settings, twelve contexts, four restored plots and 72 original sources. Actual low/undefined gates remain informational; loss stops and its retained prefix stays visible. Fourteen cases pass normally and with Python debug allocation; both full-family/projection compatibility entries and 506 schemas pass. [Evidence and remaining plan](docs/evidence/stage18/DEMO-FAMILY-D475-20261202-01/REPORT.md). Existing archived numerical reports already contain p50/p99/p99.9, so article table export needs no additional raw-data pass. Next: fixed supervision/exact admission, safe joined-scratch retirement, complete measured ETA, and exact clean-release/physical qualification before launch. The stand remains idle; no scientific source bank or collection started. Data target: before 10 December 2026 Europe/Moscow; four-day cap and all 180 settings retained.

**DEMO NATIVE ENTRY VERIFIED — D474.** The fixed demo launcher/session now uses the approved 360 captures, twelve contexts, four recovery plots and four-day window, with separate profile/readiness/custody bindings and ledger identity. All 31 demo session/entry cases pass normally and with Python debug/ASan/UBSan; 43 full-profile compatibility cases, strict schemas and targeted static checks pass. [Evidence and next steps](docs/evidence/stage18/DEMO-ENTRY-D474-20261202-01/REPORT.md). Next integrate demo final family/result assembly and the fixed supervisor, then report the complete measured ETA and qualify the exact clean release/stand before launch. The stand is reachable and idle; no scientific source bank or collection started. Data target: before 10 December 2026 Europe/Moscow; the full matrix remains deferred.

**DEMO ORIGINAL-TO-ACK VERIFIED — D473.** The separate demo checkpoint grammar now supports the complete original-data analysis, verified lossless archive, conditional working-copy release and authenticated native ACK. Actual computed low-effective-count FAIL and undefined outcomes remain unchanged and continue; measurement loss archives evidence and stops. Eight distinct software cases pass in normal/debug/sanitizer-peer modes; finalization verifies controls without a second raw pass. Six full-profile integration entries and 503 schemas pass. [Evidence and next steps](docs/evidence/stage18/DEMO-ORIGINAL-D473-20261201-01/REPORT.md). Next compose demo native session/entry/journal and supervision, then measure the complete ETA and qualify the exact clean release/stand before launch. No scientific source bank or collection started. Data target: before 10 December 2026 Europe/Moscow; four-day cap and all 180 settings retained.

**DEMO TRANSPORT VERIFIED — D472.** Fixed four-day source and encoded-checkpoint entries now preserve the approved 360-capture limit and informational effective-count outcomes, with strict peer/FD/count/deadline/Store guards. Native normal/sanitizer checks, 19 demo source-parent cases, six controller cases and full-profile regressions pass. [Evidence and next gate](docs/evidence/stage18/DEMO-IPC-D472-20261201-01/REPORT.md). The full original-checkpoint grammar correctly rejects demo identities/windows; next implement the separately selected demo original/analysis grammar and prove live original-to-archive/release/ACK, then complete native entry/journal and supervision. No scientific source bank or collection started. Data target remains before 10 December 2026 Europe/Moscow; complete measured ETA and exact qualification precede launch.

**DEMO ARCHIVE SCOPE VERIFIED — D471.** The accepted stand-only demo custody now has a distinct four-day/360-capture archive scope, strict accepted policy hashes and exact release-store type checks. Nine cases pass normally and with Python debug; five existing store/retention/release/final-capture/checkpoint integration entries and 502 schemas pass. [Evidence and remaining work](docs/evidence/stage18/DEMO-STORE-D471-20261201-01/REPORT.md). Next integrate four-day authenticated source/checkpoint IPC, composed native entry/journal and the fixed stand supervisor, then qualify and report the complete timed budget before launch. No scientific source bank, stand archive changes or collection started. Data target: before 10 December 2026, Europe/Moscow; full matrix remains deferred.

**DEMO SOURCE OWNER VERIFIED — D470.** All 72 demo sources now pass the complete provenance/live-owner/native-loading route in software, including actual process-backed replay, 36 bounded sealed pairs and ten-setting native templates. Ten cases pass normally and with Python debug/ASan/UBSan, with no skips; full-profile compatibility checks and 501 schemas pass. [Evidence and next steps](docs/evidence/stage18/DEMO-BANK-D470-20261201-01/REPORT.md). Next integrate four-day authenticated IPC and approved demo archive custody, then compose and qualify the fixed stand launcher and measured total budget. No scientific source bank or collection started. Data target: before 10 December 2026, Europe/Moscow; four-day cap and all 180 settings retained.

**DEMO MEMORY AND RECOVERY VERIFIED — D469.** Native demo source profiles, twelve shared contexts, 360 sequential definitions and four recovery/restoration plots now pass the normal and ASan/UBSan regressions; full-profile behavior remains verified. A residual full-horizon source-loader assumption was fixed with an explicit immutable profile. [Evidence and remaining work](docs/evidence/stage18/DEMO-CONTEXT-D469-20261201-01/REPORT.md). Next: the 72-source live provenance owner, four-day authenticated IPC and demo custody; then the fixed supervisor, complete timed budget and exact physical/release admission before launch. The stand is reachable and idle, with about 5.96 TB free. No scientific bank or collection started. Data target remains before 10 December 2026, Europe/Moscow; the operational cap stays four days.

**DEMO NATIVE PROFILE VERIFIED — D468.** The accepted 360-capture demo now reaches the real native layout/exact-family parser and session controller with a strict four-day window. Low/undefined effective counts remain reported and informational; measurement loss, correctness, analysis, custody and restoration failures still stop. Seven integration/six native demo cases pass normally and with ASan/UBSan/Python debug; original full-mode checks remain green. [Evidence and remaining work](docs/evidence/stage18/DEMO-NATIVE-D468-20261201-01/REPORT.md). Next integrate demo shared contexts, hardware/recovery, authenticated IPC and custody into the fixed qualified stand launcher, then measure and report the full ETA before launch. No scientific bank or collection started. Data target: before 10 December 2026, Europe/Moscow.

**DEMO INPUT VERIFIED — D467.** The corrected accepted360-capture profile now compiles and replays its exact two-block/72-source/12-context shape, reversed randomized hardware orders,101 disjoint namespaces and720 compact/full identity mappings. Nine cases pass normally/Python debug;18 full-input cases and496 schemas pass. [Evidence and remaining work](docs/evidence/stage18/DEMO-INPUT-D467-20261201-01/REPORT.md). Next adapt the native shape/continuation policy and fixed stand pipeline, qualify the whole budget/release and report the ETA. No scientific bank or experiment started; data target remains before10December.

**DEMO METADATA CORRECTION — D466.** The current version2 contract explicitly uses the repository's existing packages `R0,R1,R2,L0,L1`. It corrects a draft transcription while preserving the approved180 settings ×2 blocks,360 captures, five-second/one-second windows and four-day cap. [Correction and preserved predecessors](docs/decisions/0466-demo-existing-package-label-correction.md). No data was collected under the draft; the full campaign is unchanged/deferred and the demo remains unlaunched pending readiness.

**DEMO PREPARATION: SOURCE OWNERSHIP VERIFIED — D465.** The fixed replay pool now creates the existing live owner only after whole-bank original checks and actual process cleanup, preserving old report bytes. Six stand cases pass normally/Python debug, both legacy suites and495 schemas pass. [Evidence and remaining demo work](docs/evidence/stage18/SOURCE-OWNER-D465-20261201-01/REPORT.md). This uses SOFTWARE fixtures, not a scientific Demo bank. Active scope remains the approved360-capture/four-day demo, data targeted before10December; the full campaign stays preserved/deferred. No experiment has started.

**ACTIVE: APPROVED360-CAPTURE ARTICLE DEMO — D464.** The owner accepted all180 settings ×2 balanced blocks, five-second warmup/one-second measurement, informational actualN_eff and a four-day cap. Data is targeted before10December2026 (Moscow). [Accepted contract and remaining gates](docs/decisions/0464-stage18-demo-design-acceptance.md). The full1440-capture campaign remains preserved/deferred. Implement and qualify the smaller runner, report its measured total ETA, then obtain exact scoped admission. No scientific bank or experiment has started.

**ACTIVE PRIORITY: FOUR-DAY ARTICLE DEMO — D462.** The owner deferred the full campaign and requested a separate demo. [The full1440-capture campaign is preserved](docs/research-plans/stage18-full-qhcb8-deferred/README.md) on local branch `archive/stage18-full-qhcb8-20261201`. [D463 proposes](docs/decisions/0463-stage18-two-block-one-second-demo-proposal.md) all180 settings ×2 balanced blocks, five-second warmup/one-second measurement, descriptive outputs and a four-day cap; exact design acceptance and complete measured readiness remain pending. D461's30-day option is unaccepted. Stage17 remains complete; no Stage18 experiment or scientific bank is running.

**STAGE18 OPERATIONAL BUDGET CHOICE PROPOSED — D461.** The timed-component serial planning point is about17days before omitted costs, so the existing evidence cannot admit the approved seven-day programme. [The unaccepted proposal](docs/decisions/0461-stage18-prospective-operational-cap-proposal.md) offers a30-day ceiling conditional on a complete measured budget, or retention of seven days with further optimization. No scientific setting, source or experiment changes, and no authority/window starts. Independent integration continues; Stage18 remains unlaunched/BLOCKED.

**STAGE18 FIXED SOURCE PROCESS POOL VERIFIED — D460 (1 December 2026).** Eleven cases pass on the root stand normally/Python debug, with parent-observed resources and complete cleanup. A16-core software probe generates958952 arrivals in9.595s and independently replays them in9.948s; source preparation alone extrapolates to2.201days before headroom. [Evidence, limits and remaining plan](docs/evidence/stage18/SOURCE-POOL-D460-20261201-01/REPORT.md).495 schemas pass;37MB of verified PC transfer duplicates are removed. No scientific bank or experiment started. Stage17 is complete; Stage18 is unlaunched/BLOCKED pending complete bank/live ownership, all-in budget/resources, fixed supervision/admission and physical/access/clean-release qualification.

**STAGE18 STREAMED SOURCE ENCODING VERIFIED — D459 (1 December 2026).** The bounded candidate writer preserves accepted Philox/Decimal80/terminal-draw behavior and reproduces all original bytes, metadata and hashes with64KiB I/O. Eleven cases and eight original generator cases pass normally/Python debug;495 schemas pass. [Evidence and authority boundary](docs/evidence/stage18/STREAM-D459-20261201-01/REPORT.md). Only temporary software candidates were generated. Stage17 remains complete; Stage18 is unlaunched/BLOCKED pending fixed source author/verification, complete time/resources, fixed supervision/exact admission and physical/access/clean-release qualification.

**STAGE18 JOINED HANDOFF READS REDUCED — D458 (1 December 2026).** Owned actual native readback proofs replace repeated internal joined-file reads; complete final byte/hash readbacks after retention remain mandatory. Ten proof cases and nine integration cases pass normally/Python debug,14 legacy cases and495 schemas pass. [Evidence, corruption handling and limits](docs/evidence/stage18/JOINED-PROOFS-D458-20261201-01/REPORT.md). No source or experiment ran. Stage17 stays complete; Stage18 is unlaunched/BLOCKED pending complete time/resources, fixed supervision/exact admission, sources and physical/access/clean-release qualification.

**STAGE18 NATIVE GUARDED RETENTION VERIFIED — D457 (1 December 2026).** The native checker now runs through complete original-derived analysis and encoded retention, preserving reports, bytes and all guards without failure fallback. Eight cases pass normally/Python debug,14 legacy cases and495 schemas pass. A retained stand profile identifies SHA256 as the main archive cost. [Evidence and remaining work](docs/evidence/stage18/RETENTION-D457-20261201-01/REPORT.md). Stage17 remains complete; Stage18 is unlaunched and BLOCKED pending complete runtime/resources, fixed supervision/exact admission, sources and physical/access/clean-release qualification. No scientific source or experiment ran.

**STAGE18 COMPACT ROW IDENTITIES VERIFIED — D456 (1 December 2026).** Version2 keeps an exact run ID in every row and a complete replay-checked full-identity manifest. All1440 hypothetical native layouts shrink; rows become168/128/240bytes. Eight cases pass normally/Python debug,18 old-input cases and495 schemas pass. [Evidence and limits](docs/evidence/stage18/IDS-D456-20261201-01/REPORT.md). No source or experiment ran. Stage17 remains complete; Stage18 is unlaunched and BLOCKED pending actual source/layout/resources, complete archive/runtime feasibility, fixed supervision/exact admission and physical/access/clean-release readiness.

**STAGE18 OFFLINE RAW PROCESSING ACCELERATED — D454/D455 (1 December 2026).** The separate native checker reproduces both accepted audits, joined hashes and the exact numerical result on retained stand bytes. Raw reconciliation falls30.81→7.19s; total processing35.63→11.96s, with91.92MiB peak RSS. Eight Python/debug and five native normal/ASan/UBSan cases pass;494 schemas pass. [Evidence, limits and remaining plan](docs/evidence/stage18/RAW-D455-20261201-01/REPORT.md). No observations were recollected. Stage17 remains complete; Stage18 is unlaunched and BLOCKED pending complete row-layout/resources/archive/runtime feasibility, fixed supervisor/exact admission, source generation/admission, final controls/family/observed exits and physical/access/clean-release qualification.

**STAGE18 NATIVE FAMILY PROJECTION VERIFIED — D453 (1 December 2026).** Original native cleanup/recovery/readback observations now project into the unchanged final family validator. All48 cleanup records stay checked, including contexts without retained frames; missing or failed observations cannot be filled with requests. Eight cases pass normally/Python debug, including an exact1440-frame scripted family;494 schemas pass. [Evidence and remaining work](docs/evidence/stage18/FAMILY-D453-20261201-01/REPORT.md). Stage17 remains complete; Stage18 is unlaunched and BLOCKED pending fixed supervision/exact admission, authenticated final archive/family/observed exits and actual whole-pilot source/resource/time/physical/access/clean-release readiness.

**STAGE18 FIXED NATIVE WORKER VERIFIED — D452 (1 December 2026).** The separate sealed-input worker binds actual image/boot/parent/output and the original window, then waits for an authenticated parent start grant before hardware or capture dispatch. All16 real-process cases pass normally and with ASan/UBSan plus Python debug;494 schemas and targeted static checks pass. [Evidence and remaining launch work](docs/evidence/stage18/ENTRY-D452-20261201-01/REPORT.md). Stage17 remains complete; Stage18 is unlaunched and BLOCKED pending the fixed supervisor/exact admission, final family/observed exits and actual source/layout/resource/runtime/clock/Q15/control/masked-access/clean-release readiness. No source draw or research capture ran.

**STAGE18 ARCHIVE-BACKED FINAL CAPTURE VERIFIED — D451 (1 December 2026).** Final controls/shared cleanup now compose with the exact archived pre-ACK raw analysis, without numerical reanalysis. The adapter reproduces the original full-validator report and family frame, reconstructs only control metadata through both decoders and safely retires its temporary cache. Eight cases pass normally/Python debug;493 schemas and repository checks pass. [Evidence, reuse contract and remaining launch work](docs/evidence/stage18/FINAL-CAPTURE-D451-20261201-01/REPORT.md). Stage17 remains complete; Stage18 is unlaunched and BLOCKED. Next: native worker entry/fixed stand supervisor, actual ledger-to-family/observed-exit integration, source/layout/resources/runtime/clock/Q15/control/masked-access and clean release/readiness. The independent-reviewer gate stays removed.

**STAGE18 ENCODED NATIVE INTEGRATION VERIFIED — D450 (1 December 2026).** The separate fixed controller factory selects release-backed v2 feedback and records a version2 requested-custody ledger. A private empty-directory sink closes/fsyncs outputs before checkpoint waiting, retains failed prefixes and forbids retry. All27 normal controller cases,26 ASan/UBSan controller cases and19 sink cases per build pass;492 schemas and targeted static checks pass. [Evidence, verification profiles and remaining launch work](docs/evidence/stage18/NATIVE-D450-20261201-01/REPORT.md). Stage17 remains complete; Stage18 is unlaunched and BLOCKED. Next: fixed stand supervisor/exact admission, archive-backed final controls/family/exit, actual source/layout/resource/runtime/clock/Q15/control/masked-access and clean release/readiness. D442 removes the independent-reviewer gate.

**STAGE18 RELEASE-BACKED ACK VERIFIED — D449 (1 December 2026).** The separate v2 checkpoint response accepts only the actual live release completion from the pending native worker and exact Store/admission, after bounded archive work exits. All85 native cases pass normally/ASan/UBSan; eight new real IPC cases pass normally/Python debug with a sanitized peer, and eight v1 compatibility cases pass. [Evidence, corrected assertions and remaining launch work](docs/evidence/stage18/ACK-D449-20261201-01/REPORT.md). Direct SSH works; no matching research service is running. Stage17 remains complete; Stage18 is unlaunched and BLOCKED. Next: fixed encoded native-controller wiring/durable sink, exact admission and final family/exit custody, then full stand qualification, measured complete ETA and clean release/readiness. D442 removes the independent-reviewer gate.

**STAGE18 PERSISTENT STORE DEADLINES VERIFIED — D448 (1 December 2026).** One archive Store can remain open while each capture uses a shorter owned deadline; pinned source bytes are not rehashed just to enter the next operation. Existing capture/release deadlines never extend. Five new cases pass normally/Python debug and13 release compatibility cases pass;490 schemas and repository checks pass. [Evidence and remaining launch work](docs/evidence/stage18/DEADLINES-D448-20261201-01/REPORT.md). Stage17 remains complete; Stage18 is unlaunched and BLOCKED. Next: release-backed v2 ACK/native integration, exact admission/final custody and full stand source/layout/resources/runtime/clock/Q15/control/access/clean-release readiness. D442 removes the independent-reviewer gate.

**STAGE18 RELEASE MECHANICS VERIFIED — D447 (1 December 2026).** Separate scope2 now records durable intent, quarantines without overwrite, rehashes moved originals, rechecks live aliases and fsyncs release before crediting workspace. All13 release cases pass normally/Python debug;40 legacy storage and14 retention cases pass, with490 checked schemas. [Evidence, failure handling and remaining admission](docs/evidence/stage18/RELEASE-D447-20261201-01/REPORT.md). Only temporary software fixtures were deleted; no production admission issuer or v2 ACK exists here. Stage17 remains complete; Stage18 is unlaunched and BLOCKED. Next: v2 ACK/native integration, bounded persistent Store deadlines, exact admission/final custody and full stand source/layout/resources/runtime/clock/Q15/control/access/clean-release readiness. D442 removes the independent-reviewer gate.

**STAGE18 ARCHIVE COMPONENT TIMED ON STAND — D446 (1 December 2026).** One retained791MB capture passes complete legacy reconstruction and two independent fused archive sweeps in33.31s supervised:6.22s staging,7.16s publication and18.08s verification, with90.80MiB peak RSS. All eight originals and both joined hashes match; exactly eight decodes run per backend and original epochs stay unchanged. [Evidence, exact limits and remaining plan](docs/evidence/stage18/TIMING-D446-20261201-01/REPORT.md). This qualifies one byte-processing sample, not D444's full lifecycle or the complete campaign ETA. Stage17 remains complete; Stage18 is unlaunched and BLOCKED. Next: admitted release/workspace credits before v2 ACK, native entry/final custody, then actual sources/layouts and complete resource/runtime/clock/Q15/control/access/clean-release readiness. D442 removes the independent-reviewer gate.

**STAGE18 ORIGINAL ALIAS OBSERVER VERIFIED — D445 (1 December 2026).** The live controller/native FD and mapping census now binds an owned encoded capture and fails on surviving original aliases, races, unexpected tasks or expired bounds. All10 cases pass normally/Python debug, including real D444 integration, mapping-only alias detection and actual observation schemas;489 implementation schemas pass. [Evidence and remaining launch work](docs/evidence/stage18/RETIREMENT-D445-20261201-01/REPORT.md). Stage17 remains complete; Stage18 is unlaunched and BLOCKED. Next: admitted quarantine/hash/release ledger and workspace credits before v2 ACK, native entry/final family/exit, then complete stand source/layout/resources/runtime/clock/Q15/control/access and clean release/readiness. The observer supplies no deletion, ACK or checkpoint-blocking authority. D442 removes the independent-reviewer gate.

**STAGE18 GUARDED ENCODED RETENTION VERIFIED — D444 (1 December 2026).** Original-derived analysis now hands eight objects and two joined targets to durable two-sweep custody; a live handle exists only after final original checks retire all readers. All14 integration cases pass normally and with Python debug allocation, including source-binding drift, corruption, reentry and combined cleanup failure; actual records validate against488 checked schemas. [Evidence and remaining launch work](docs/evidence/stage18/RETENTION-D444-20261201-01/REPORT.md). D442 removes the independent-reviewer gate. Stage17 remains complete; Stage18 is unlaunched and BLOCKED pending admitted working-copy release/v2 ACK, native dispatcher/final family/exit, actual source/layout/resource/runtime/clock/Q15/control qualification, masked access and exact clean release/readiness. Direct SSH works; no enumerated research service is active.

**STAGE18 APPEND-ONLY BYTE CUSTODY VERIFIED — D443 (1 December 2026).** The new pilot store binds one exact session and approved D441/D442 policies, publishes durably, and verifies all original/joined bytes in two complete independent sweeps. All37 native checks pass normally/ASan/UBSan;16 join and40 filesystem/codec cases pass normally/Python debug. [Evidence and remaining launch work](docs/evidence/stage18/CUSTODY-D443-20261201-01/REPORT.md). The independent-reviewer requirement is removed; no review is claimed. Stage17 remains complete. Stage18 remains unlaunched and BLOCKED pending encoded retention/continuation/release integration, the fixed entrypoint, actual source/layout/resource/runtime/clock/Q15/control qualification, masked access and exact clean release/readiness. No data release or operational window started.

**STAGE18 NATIVE SESSION COMPOSITION VERIFIED — D439 (1 December 2026).** The fixed backend now joins recovery A,48 shared contexts, sealed-source loading, native worker/checkpoint feedback and bounded attempt/capture/final ledgers under one original window. All18 composed software cases pass normally/ASan/UBSan, including a1440-capture script with real local IPC, source hashes and mappings; worker/recovery/placement are scripted and no research capture ran. [Evidence, fixes and scope](docs/evidence/stage18/NATIVE-D439-20261201-01/REPORT.md). D441 pilot custody is approved; D442 removes the independent-reviewer gate without claiming review. Stage18 remains unlaunched and BLOCKED pending production encoded custody/transport/dispatcher, actual source/layout/resource/runtime/clock/Q15/control qualification, masked-access enforcement and exact clean release/readiness. Stage17 remains complete.

**STAGE18 INDEPENDENT-REVIEWER GATE REMOVED — D442 (1 December 2026).** The owner explicitly approved removing the named independent reviewer, identity/key, independence/access-proof and external-review prerequisites. The [accepted amendment and current selector](docs/decisions/0442-stage18-independent-reviewer-gate-removal.md) preserve historical records and all numerical/source choices; no independent scientific review is claimed. Restricted blind analysis, H3 chronology and every numerical/operational gate remain. D441 pilot custody is approved for implementation; D439 native session verification continues. Stage17 remains complete. Stage18 is unlaunched and BLOCKED by production custody/entrypoint, actual source/resource/runtime/clock/Q15/control qualification and exact clean release/readiness—not by reviewer designation or keys.

**STAGE18 PILOT CUSTODY ACCEPTED — D441 (1 December 2026).** The owner approved D440's [exact pilot-only storage policy](docs/decisions/0441-stage18-d440-custody-acceptance.md): one authoritative stand copy,5TB archive quota,512GiB workspace,256GiB scratch and16GiB reserve, with all observations/failures retained losslessly. Conditional working-copy release needs qualified durable native/reference reconstruction and later exact execution admission. This grants implementation authority only; source generation, measurements, window start/reset, present deletion and launch remain unauthorized. D439 native session software verification continues. Stage17 remains complete; Stage18 is unlaunched and BLOCKED pending production custody, source/resource/runtime/clock/Q15 qualification, verified reviewer/access/review and exact release/readiness.

**STAGE18 CUSTODY POLICY PROPOSED — D440 (1 December 2026).** Stage18 needs its own stand-only storage scope; the accepted Stage17/S180 exceptions do not extend to it. The [concrete pilot-only proposal](docs/decisions/0440-stage18-stand-only-custody-proposal.md) uses a5TB archive quota with512GiB workspace,256GiB scratch and16GiB reserve, preserves every observation and stops incomplete on exhaustion. Read-only stand observation shows5.97TB free and no active research services; this is capacity evidence, not qualification or an ETA. The single-domain loss risk needs explicit acceptance. D439's fixed native session is being integrated; D438's source handoff/authentication checks are complete. Stage18 remains unlaunched and BLOCKED. No new storage release, experiment or window is authorized.

**STAGE18 SEALED SOURCE HANDOFF VERIFIED — D438 (1 December 2026).** The separate source channel loads original sealed bytes into owned native vectors, closes transferred descriptors and independently verifies worker FD release before parent pair cleanup. Both native transports now authenticate every reply's actual kernel sender; forged offers/releases/ACKs stop. All31 source plus63 checkpoint native cases pass normally/ASan/UBSan; all18 source-parent cases pass normally/Python debug allocation, including the sanitized native peer. [Verification and remaining launch work](docs/evidence/stage18/SOURCES-D438-20261201-01/REPORT.md). Stage17 remains complete; Stage18 is unlaunched and BLOCKED. Next: connect the full native session/dispatcher and encoded retention/final family/cleanup/exit lifecycle, then complete reviewer access/review, actual stand source/resource/runtime/clock/Q15 qualification and exact release/readiness admission. No operational window or research measurement started here.

**STAGE18 OWNED CHECKPOINT CHANNEL VERIFIED — D437 (1 December 2026).** A separate Stage18 C++/Python protocol now binds the original window, scope, ordinal, phase identities, checkpoint and independently reconciled feedback. Only a live owned local-retention handle can ACK; missing/foreign/mutated records stop the stream. Local original/analysis/receipt fsyncs remain separate from storage-policy approval, final custody/cleanup, release and exit. All62 native channel cases pass normally/ASan/UBSan; all19 retention and8 real cross-language cases pass normally/Python debug allocation. A repaired receipt-schema mismatch is now checked against JSON on disk. [Evidence, limits and remaining plan](docs/evidence/stage18/CHANNEL-D437-20261201-01/REPORT.md). Read-only SSH still succeeds with no active research services. Stage17 remains complete; Stage18 is unlaunched and BLOCKED. Next: source-descriptor transfer and the full native session/dispatcher, bounded encoded-data lifecycle and final family/exit evidence, then reviewer access/review, exact stand sources/resources/runtime/clock/Q15 and release/readiness admission.

**STAGE18 LIVE CONTINUATION FEEDBACK VERIFIED — D436 (1 December 2026).** A reproduced archive-time low-count failure previously allowed all1440 scripted captures. The controller now requires retained live analysis and independently reconciled counts before continuation; missing/invalid analysis stops rather than becoming UNRESOLVED. The new original-file adapter derives the true primary gate from checkpoint/control/raw/arena evidence and guards all seven originals, candidates, source/replay state and metadata through pending retention. All24 controller plus38 recovery/hardware cases pass normally/ASan/UBSan; all15 live-adapter cases pass normally/Python debug allocation. Static and protocol checks pass. [Regression, evidence and remaining integration](docs/evidence/stage18/LIVE-FEEDBACK-D436-20261201-01/REPORT.md). Final cleanup/custody and durable retention are separate requirements. Read-only default-route SSH succeeds with no active research services. Stage17 stays complete; Stage18 is unlaunched and BLOCKED. Next: connect fixed native parent/worker/source/retention IPC and durable family/exit records, then qualify reviewer access, exact stand sources/resources/runtime/clock/Q15 and release/readiness.

**STAGE18 RECOVERY A ACCEPTED AND IMPLEMENTED — D435 (1 December 2026).** The owner selected `BASELINE_H0_THEN_APPLY`; the separate amendment and composed selector preserve the D433 proposal and original D402 method. The native boundary verifies complete H0 before/after sixty seconds of idle recovery, checks the original window and retains actual clock/application/restoration observations, including conservative bounds for internal failed-application cleanup. Oleg's reviewer assignment is approved; identity, independence, access and completed review remain unverified. [Acceptance, verification and launch blockers](docs/evidence/stage18/RECOVERY-D433-ACCEPTED-20261201-01/REPORT.md). Next: connect the native controller/entrypoint, archive/gate feedback and durable family/exit evidence, then qualify reviewer access, actual stand resources/runtime/source/clock/Q15 and exact release/readiness. SSH through the existing physical-interface helper was refused before login. Stage17 stays complete; Stage18 is unlaunched and BLOCKED, with no operational window started or reset.

**STAGE18 RAW LIFETIME BOUNDARIES — D434 (1 December 2026).** The context owner records raw-clock preparation/worker/cleanup bounds, retains failed or regressing samples and keeps actual worker result ordinals distinct from failed later dispatches. Timing failure stops dispatch without withholding necessary cleanup or resampling it. All19 owner cases, ten worker cases, five binding cases and the cross-language check pass normally/ASan/UBSan; static and protocol checks pass. [Evidence,3072-sample script and scope](docs/evidence/stage18/CLOCKS-D434-20261201-01/REPORT.md). These are cold call boundaries, not measurement windows or physical clock qualification. D433 remains unselected; next integrate durable controller/family records and obtain its explicit recovery profile, then complete access/resources/readiness. Stage17/science stay unchanged; Stage18 is unlaunched, with no stand command or operational window started.

**STAGE18 RECOVERY ORDER PROPOSAL — D433 (1 December 2026).** The paper and accepted D402 method leave recovery versus hardware-application order unfrozen, as D425/D427/D431/D432 record. A [two-profile amendment proposal](docs/decisions/0433-stage18-prospective-recovery-order-proposal.md) is prepared: A recovers60s at restored H0 before applying the next state; B applies the next state before recovery. A is recommended using the existing S180 sequence as precedent. No profile is selected; native begin-plot integration awaits an explicit scientific choice under AGENTS.md. All original counts, windows, gates, sources and accepted selectors stay unchanged. [Evidence and scope](docs/evidence/stage18/RECOVERY-D433-20261201-01/REPORT.md). Stage17 stays complete; Stage18 is unlaunched and readiness BLOCKED. Next: accept one profile, then implement/qualify its full recovery/context/capture/custody route and finish access/resource/readiness work.

**STAGE18 OWNED SHARED CONTEXTS — D432 (1 December 2026).** The new owner binds all1440 exact worker slots and48 persistent contexts under a checked mapping-byte ceiling. It holds arenas through the fixed D428 call, rejects mid-call release/reentrant dispatch and retains original failure/cleanup observations without retry. All13 owner cases, ten worker cases and five binding cases pass normally/ASan/UBSan; static and protocol checks pass. [Evidence, scripted/real scope and limits](docs/evidence/stage18/CONTEXTS-D432-20261130-01/REPORT.md). Physical placement and full successful native capture remain unqualified. Next: approved recovery and hardware/context observations in the full controller/capture/custody route, restricted access and complete resource/readiness qualification. Stage17/science stay unchanged; Stage18 is unlaunched, with no stand command or operational window started.

**STAGE18 FIXED HARDWARE ADAPTER — D431 (30 November 2026).** The native component binds all1440 exact definitions and follows16 frozen hardware plots with per-plot readbacks, complete-value restoration and independent final reads. All19 adapter cases,17 controller cases and five platform cases pass normally/ASan/UBSan; static and protocol checks pass. [Evidence, repaired H0 baseline guard and limits](docs/evidence/stage18/HARDWARE-D431-20261130-01/REPORT.md). CPUID/MSR syscalls are test-linked; physical hardware remains unqualified. Next: shared contexts/recovery and full controller/capture/custody integration, restricted access and complete resource/readiness qualification. Stage17/science stay unchanged; Stage18 is unlaunched, with no stand command or operational window started.

**STAGE18 OWNED CUSTODY HANDOFF — D430 (30 November 2026).** A fixed owned readback worker verifies all ten D429 stored artifacts through20 complete native/reference reads; the parent independently verifies resources, reaps its successful exit and durably commits the receipt chain. All19 focused cases pass normally/debug allocation and both compatibility suites pass. [Evidence, repaired child-cleanup fault and limits](docs/evidence/stage18/HANDOFF-D430-20261130-01/REPORT.md). Recorded inspection cannot attest a live exit; native capture/controller exit and full admission remain unverified. Next: restricted access, real transition/context backend and complete resource/runtime/readiness qualification. Stage17/science stay unchanged; Stage18 is unlaunched, with no stand command or operational window started.

**STAGE18 GUARDED CHECKPOINT / COLD CUSTODY — D429 (30 November 2026).** Original checkpoint facts now drive D424 validation and D425 frame creation while all seven originals remain guarded. The explicit v4 custody path commits seven originals plus their validation record and reconstructs both joins; all ten stored artifacts reopen through three decoding paths. All13 new cases pass normally/debug allocation and four compatibility suites pass. [Evidence and remaining work](docs/evidence/stage18/CHECKPOINT-D429-20261130-01/REPORT.md). FULL/undefined outcomes and failed prefixes stay retained; no source duplication, retry or release is authorized. Next: durable controller completion/receipt handoff, restricted access, real transition/context backend and complete resource/readiness qualification. Stage17/science stay unchanged; Stage18 is unlaunched, with no stand command or operational window started.

**STAGE18 OWNED NATIVE WORKER — D428 (30 November 2026).** The worker owns source handles and prospective metadata across native capture/publication, then records actual returned cleanup facts in a separate checkpoint. All41 affected checks pass normally and under ASan/UBSan; ten worker cases include partial writes, duplicate callbacks, caller-handle mutation and late checkpoint receipt preservation. [Evidence and limits](docs/evidence/stage18/WORKER-D428-20261130-01/REPORT.md). The native envelope is explicitly link-wrapped in software tests; physical execution and durable custody remain unqualified. Next: guarded checkpoint/D424/D425 and archive/frame custody integration, numerical gates and the actual family transition/context backend. Stage17/science stay unchanged; Stage18 is unlaunched, with no stand command or operational window started.

**STAGE18 COLD SESSION CONTROLLER — D427 (30 November 2026).** A separate controller follows1440 native definitions/16 plots/48 contexts, binds the original seven-day window and retains attempted/failed captures once before stopping. All30 registered checks pass normally and under ASan/UBSan, including17 scripted native cases for full/terminal prefixes, FULL/low/undefined gates, exceptions and exit/clock faults. [Evidence and verification scope](docs/evidence/stage18/SESSION-D427-20261130-01/REPORT.md). Callback control flow is separate from physical restoration, original-source and archive qualification. Next: native worker/publisher and transition/context/archive custody integration, then complete budgets, restricted access, review and readiness. Stage17/science stay unchanged; Stage18 remains unlaunched, with no stand command or operational window started.

**STAGE18 NATIVE COLD PUBLICATION — D426 (30 November 2026).** A separate source-bound native publisher emits four raw streams, node order and a distinct Stage18 control with checked identities/layouts, finite quotas and verified sink bindings. All17 affected native tests and the separate byte-decoding/replay/join check pass normally and under ASan/UBSan. [Evidence and limitations](docs/evidence/stage18/PUBLISHER-D426-20261130-01/REPORT.md). Partial originals stay retained; requested geometry and unknown hardware stay distinct. Next: bounded native family restoration/recovery and archive/frame custody integration, then complete budgets, restricted access, review and readiness. Stage17/science stay unchanged; Stage18 is unlaunched, with no stand command or operational window started.

**STAGE18 RECORDED FAMILY — D425 (30 November 2026).** Original-derived compact frames now stream-check the1440-capture/48-context/16-plot/288-source recorded population, shared lifetimes, complete MSR restoration readbacks and60s pre-plot recovery intervals. All19 targeted cases pass normally/debug allocation; D424 and S180 family compatibility pass. [Evidence, context-binding repair and remaining work](docs/evidence/stage18/FAMILY-D425-20261130-01/REPORT.md). STOPPED prefixes, FULL/known-low/undefined outcomes and safe address reuse after recorded release are retained without retry. Expanded SOFTWARE metadata is not1440 actual raw validations; native publisher/layout/frame custody and physical/scientific qualification remain unverified. Next: native family/control publisher and bounded custody/controller integration, complete budgets, access/review and readiness. Stage17/science stay unchanged; no stand command, operational window or research measurement started.

**STAGE18 COMBINED ORIGINAL CAPTURE — D424 (30 November 2026).** One original control now derives both raw publications, arena metadata and node order into combined D422/D423 validation. All13 focused cases, eight registered regression suites and three debug-allocation suites pass. [Evidence, reviewed receipt repair and remaining work](docs/evidence/stage18/CAPTURE-D424-20261130-01/REPORT.md). All six originals stay guarded, reader scratch remains live through joins, and late raw/output mutations are rejected. FULL and undefined estimability stay retained; publisher/layout/custody and whole-family validity remain unqualified. Next: whole-family lifetimes, restoration/recovery, native publisher and bounded controller/custody integration, complete budgets and access/readiness admission. Stage17/science stay unchanged; no stand command, operational window or research measurement started.

**STAGE18 ORIGINAL CONTROL EVIDENCE — D423 (30 November 2026).** The offline adapter checks all54 residency queries, six hardware/thread/environment groups and recorded private/shared cleanup against original control files and source-bound windows. All18 focused cases pass normally/debug allocation and all six registered regression suites pass. [Evidence, four reviewed repairs and remaining work](docs/evidence/stage18/CONTROLS-D423-20261130-01/REPORT.md). CPU/placement, last-arrival causality, exact cleanup context and final scratch/file guards are enforced. Recorded consistency grants no native publisher/layout/custody or physical qualification. Next: compose raw/arena/control evidence, whole-family lifetimes and restoration/recovery, then bounded controller/custody, complete budgets and access/readiness admission. Stage17/science stay unchanged; no stand command, operational window or research measurement started.

**STAGE18 ARENA / ORIGINAL NODE BRIDGE — D422 (30 November 2026).** Bounded context-owned deterministic replay now supplies D421 record order/payloads, verifies original node bytes and reconciles native arena hashes/pattern/address metadata. All18 focused cases pass normally/debug allocation and all four registered regression suites pass. [Evidence, native golden checks and reviewed repairs](docs/evidence/stage18/ARENA-D422-20261130-01/REPORT.md). Capacity/deadline/packed-work limits, latched integrity and final file guards preserve FULL/low/undefined outcomes without reseeding or retries. Physical geometry/mappings/immutability and custody stay unqualified. Next:54 residency observations, hardware and cleanup/restoration integration, then bounded controller/custody, complete resource/runtime and access/readiness qualification. Stage17/science stay unchanged; no stand command, operational window or research measurement started.

**STAGE18 PHASE-PUBLICATION BRIDGE — D421 (30 November 2026).** Native snapshots/layouts/capacities/append/current metadata now derive both original raw-phase inputs into D420 and cross-check the final original producer rows. All14 focused cases pass normally/debug allocation, and all five registered regression suites pass. [Evidence, reproduced alias repair and remaining work](docs/evidence/stage18/PUBLICATION-D421-20261130-01/REPORT.md). This retains final FULL, empty warmup, accepted ordinal0 and both D415 capacity policies. Outer preflight prevents original evidence from serving as output even after inner path replacement. Next: native arena/node/residency/hardware and cleanup/restoration integration, then bounded controller/custody, complete resource/runtime and access/readiness qualification. Native publisher/custody and full capture validity remain unqualified. Stage17/science stay unchanged; no stand command, operational window or research measurement started.

**STAGE18 RECORDED LIFECYCLE / PAIRED RAW — D420 (30 November 2026).** Both original raw phases now cross-check recorded native windows, resets, counts and separately published checksums before one paired receipt. All16 focused cases pass normally and under Python debug allocation; all six registered regression suites pass. [Evidence, reviewed repairs and remaining work](docs/evidence/stage18/LIFECYCLE-D420-20261130-01/REPORT.md). Pinned-root reads and file/namespace guards protect evidence through final receipt validation. FULL and low/undefined counts remain retained with separate gates; native-incompatible empty measurements cannot claim lifecycle success. Next: full phase publication, arena/node/residency/hardware and cleanup/restoration integration, then bounded controller/custody, complete resource/runtime and access/readiness qualification. Stage17/science remain unchanged; no stand command, operational window or research measurement started.

**STAGE18 COMPLETE RAW-PHASE BRIDGE — D419 (30 November 2026).** The separate adapter reconciles complete independent producer/consumer bytes against the live original schedule before D416 numerical analysis. All11 targeted cases, the registered debug-allocation suite and six related regression suites pass, including the200-second window, FULL/drain reconciliation, empty original schedules and both reviewed file-safety repairs. [Evidence, software scope and remaining work](docs/evidence/stage18/RAW-PHASE-D419-20261130-01/REPORT.md). Low/undefined counts stay retained; S180 caps and all scientific bytes remain unchanged. Next: native control/window/arena/lifetime and bounded controller/custody integration, then whole resource/runtime and access/readiness qualification. No full-capture validity, stand command, research source generation, operational window or measurement is claimed.

**STAGE18 FULL/LOO SIZING — D418 (30 November 2026).** The separate calculator implements all36 fixed family/subset calculations with20000 complete-block bootstrap replicates and separate7/20/270/540 families. All19 affected checks,15 accepted-analysis regressions and14 ASan/UBSan checks pass, including13 native/11 integration cases. [Evidence, numerical scope and limits](docs/evidence/stage18/SIZING-D418-20261130-01/REPORT.md). Counts use complete full/LOO maxima, exact5/4 scale sensitivity and original floors/go-no-go rules; zero/undefined outcomes stay retained. All outputs remain provisional numerical results. Next: raw/cohort and bounded controller/custody integration, then whole resource/runtime and access/readiness qualification. Stage17 and scientific bytes stay unchanged; no stand command, source generation, operational window or research measurement started.

**STAGE18 WARMUP/ORDER DIAGNOSTICS — D417 (30 November 2026).** Exact numerical warmup and balanced hardware-order checks now bind all1440 D416 reports and retain all90 package/context diagnostics. All11 new cases, five affected suites and Python debug-allocation checks pass. [Evidence, exact units and limits](docs/evidence/stage18/WARMUP-ORDER-D417-20261130-01/REPORT.md). The code preserves unresolved/low-count outcomes, rounds to declared logical picoseconds and emits no treatment effects or H3 selections. No actual warmup/recovery qualification or freeze is issued. Next: full/LOO covariance sizing, then raw/custody/access integration and complete resource/runtime readiness. Stage17 and scientific bytes stay unchanged; no stand command, source generation, operational window or measurement started.

**STAGE18 FULL-RUN NUMERICAL BRIDGE — D416 (30 November 2026).** The separate long-trace tail path preserves exact D346 arithmetic and binds all1440 required numerical reports before global event-block and D410 stability calculations. All27 final cases, four affected suites and Python debug-allocation checks pass; the earlier47-check regression baseline also passes. [Evidence, review and limits](docs/evidence/stage18/TAIL-D416-20261130-01/REPORT.md). Undefined horizons and low effective counts stay retained; Stage17 limits and scientific bytes remain unchanged. Next: warmup/order diagnostics, covariance/LOO sizing, then raw/custody/access integration and complete resource/runtime qualification. Numerical report consistency establishes no raw validity or empirical qualification. No stand command, operational window or measurement started.

**STAGE18 EXACT-COUNT CAPTURE INTEGRATION — D415 (30 November 2026).** The separate adapter computes all1440 exact-count layouts and48 contexts from a live verified source owner; native capture definitions own metadata and sealed-source vectors and require a matching shared arena. All46 regression checks and seven ASan/UBSan checks pass, including13 integration cases and five native cases. [Proof, compatibility and limits](docs/evidence/stage18/EXACT-CAPTURE-D415-20261130-01/REPORT.md). The legacy ceiling report reproduces unchanged; empty measurement sources remain explicitly incompatible. Next: full-run/global-horizon analysis and covariance/LOO sizing, then whole resource/runtime/controller qualification and readiness. Approved-rate research sources and launch budgets remain unqualified. Stage17 and scientific bytes stay unchanged; no stand command, operational window or measurement started.

**STAGE18 OWNED SOURCE PAIRS — D414 (30 November 2026).** The live parent verifies the full288-source bank, then seals/loads one original pair at a time under explicit byte, FD and deadline limits. All144 pairs pass the complete SOFTWARE pipeline;40 regression tests and nine ASan/UBSan tests pass, including14 integration and eight native cases. [Proof, cleanup review and exact scope](docs/evidence/stage18/OWNED-SOURCES-D414-20261130-01/REPORT.md). The C++ API owns decoded vectors without an extra result copy; source bytes/counts remain unchanged. Approved-rate research sources, exact-count native capture plans and whole resource/time budgets remain unqualified. Next: exact-count native layout/capture integration and remaining analysis/resource qualification. Stage17 and all scientific bytes stay unchanged; no stand command, source author, operational window or measurement started.

**STAGE18 ORIGINAL-SOURCE VERIFIER — D413 (30 November 2026).** The separate provenance path authenticates all288 supplied source slots against D411, their eight block seeds, exact rates/windows/roles and complete accepted-generator replay. All14 focused cases and31 Stage18/legacy-source regression suites pass. [Evidence, explicit low-rate fixture scope and limits](docs/evidence/stage18/SOURCES-D413-20261130-01/REPORT.md). Counts/hashes are point-in-time evidence; source ownership, sealing, native exact-count integration and complete budgets remain pending. Approved-rate research sources are neither generated nor claimed verified. Next: owned/sealed native sources and exact-count layouts, followed by remaining analysis and resource/time qualification. Stage17 evidence and the old S180 paths stay unchanged; no stand command or research measurement occurred.

**STAGE18 COLD NATIVE LAYOUT ADAPTER — D412 (30 November 2026).** The separate metadata calculator computes all1440 prospective layouts and48 shared contexts under explicit requested geometry, controls and source ceilings. All28 normal regression suites pass, including14 focused cases, three direct API bounds and unchanged S180 preparation. Both new suites also pass ASan/UBSan. [Native proof, review repairs and limits](docs/evidence/stage18/LAYOUT-D412-20261130-01/REPORT.md). The pinned development image binds the full request; hypothetical hardware metadata remains unobserved, source bytes stay unbound and all execution/readiness authorities remain false. Next: actual-source/resource integration and full-run/global-horizon analysis, then covariance/LOO sizing and measured complete budgets. No stand command, source generation or research measurement occurred; Stage17 evidence and the old S180 entry remain unchanged.

**STAGE18 PROSPECTIVE INPUT CONTRACT — D411 (30 November 2026).** The separate compiler/verifier covers all eight blocks/1440 capture slots,288 schedules,48 arena/node contexts and16 fixed recovery periods. Candidate seeds/orders/ceilings are explicit; actual counts/hashes/geometry/layout remain unknown and all authorities stay false. All18 focused cases,25 Stage18 suites, legacy native-plan preparation and eight blueprint cases pass. [Proof, type-boundary repair and remaining seam](docs/evidence/stage18/INPUT-D411-20261130-01/REPORT.md). Fixed windows plus recovery total26h41m20s before all other costs; this is a lower bound, not an ETA. Next: the separate Stage18 metadata-to-native layout adapter and actual-source/resource integration. S180's fixed1-second parser/loader and all scientific/Stage17 bytes remain unchanged. No source generation, stand command or experiment occurred.

**STAGE18 EXACT STABILITY ARITHMETIC — D410 (30 November 2026).** The approved D402 three-length dispersion and split-quantile diagnostics are implemented in a separate numerical module with exact integer/rational arithmetic. All17 targeted cases,24 Stage18 suites and the unchanged D346 suite pass. Six synthetic examples reproduce exactly and validate against a strict no-authority schema. Zero/undefined outcomes and the full remainder stay retained; the helper selects no global ell and issues no overall scientific qualification. [Evidence and limits](docs/evidence/stage18/STABILITY-D410-20261130-01/REPORT.md). Next: prospective multi-block source/native inputs and full-run/global-horizon analysis integration, followed by covariance/LOO sizing. Long-window resources, full budgets/access/readiness remain unqualified. Stage17 and approved scientific bytes stay unchanged; no research data, source generation or experiment is involved.

**STAGE18 COMPLETE COLD CAPTURE — D409 (30 November 2026).** The software driver now covers all eight original artifacts and both joined identities with unchanged v4 codec/Store checks, six extra Python paths and twenty complete reopened reads per capture. One serial capture passes in 329.586s; two isolated workers pass captures0/1 in 335.269s. Capture0's canonical identities agree across modes; capture1 is smaller, so this is not an equal-work speedup claim. All23 Stage18 suites,14 lifecycle cases,12 worker cases and five native ASan/UBSan suites pass. [Proof, retained stopped attempt and limits](docs/evidence/stage18/LIFECYCLE-D409-20261130-01/REPORT.md). Next: implement approved D402 stability diagnostics and prospective source/native inputs, then qualify the complete scientific-analysis and campaign budgets. D402 remains approved for implementation only; no research measurement, source generation, storage release or operational window starts.

**STAGE18 BOUNDED NATIVE JOIN — D408 (30 November 2026).** The explicit v4 software profile passes 26 native checks normally and under ASan/UBSan, 12 streaming cases, 51 custody/fault cases and all 21 Stage18 suites. The complete retained-capture proof takes 4m43s including 2m14s extra Python qualification; core time is 2m30s versus D407's 3m58s, a 37.1% observed reduction across separate invocations. All original hashes and fresh-process three-way joined reconstruction pass. [Evidence and remaining gates](docs/evidence/stage18/JOIN-D408-20261130-01/REPORT.md). Joined work outside decoder calls falls 119→30s; decoding now dominates this serial slice. Next: qualify the complete prospective capture lifecycle, bounded concurrency and exact resources. Full runtime/storage, native/source/control/analysis, access and readiness remain unqualified. D402 remains approved for implementation only; no research collection or data release starts. V1/v2/v3 codec implementations and the original Python joiner remain unchanged.

**STAGE18 INDEPENDENT NATIVE INVERSE — D407 (30 November 2026).** The separate-source native decoder and explicit v3 profile pass296 normal/ASan/UBSan checks, Python parity,47 custody/fault cases and all18 Stage18 suites. The same retained-capture durable proof passes in5m43s including1m45s extra full Python qualification; excluding that extra pass,3m58s versus D4058m19s. All original/new and joined hashes match; fresh-process three-decoder replay also passes. [Proof and scoped timing](docs/evidence/stage18/REFERENCE-D407-20261130-01/REPORT.md). Independent read time falls305→44s for the same volume; unchanged joined processing is now about50% of core proof time and is next. D402 remains approved for implementation only; full budgets/native/access/readiness remain unqualified. No research run, historical conversion or release occurred; v1/v2 remain unchanged.

**D402 METHOD APPROVED — D406 (30 November 2026).** The owner approved the exact eight-block/1440-capture pilot method for implementation/software qualification. The [accepted amendment](docs/protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-QHCB8-IMPLEMENTATION-v1.md) and [approved selector](config/stage18/approved-method-d402-v1.json) preserve the original reviewed proposal and old selected-science profile. [Acceptance checks and remaining gates](docs/evidence/stage18/ENTRY-D406-20261130-01/REPORT.md). Numerical method choice is resolved; qualified horizons/counts, runtime/resources, independent review/access and readiness remain pending. D407/D408 address the measured decoder/join bottlenecks; the complete prospective lifecycle, bounded concurrency and full resources are next. Approval grants no source generation, empirical qualification, operational-window start, measurements or release; no research run started.

**STAGE18 DURABLE ZIGZAG SOFTWARE PROFILE — D405 (30 November 2026).** The separate version-2 provider passes45 custody/fault cases and all15 Stage18 suites. A complete retained capture publishes four primary archives/two joined recipes and reconstructs all original hashes through both backends after reopening in8m19s; fresh-process replay/readback also passes. New primary containers are75.33MB versus126.65MB under D392. [Durability evidence and lifecycle timing](docs/evidence/stage18/DURABLE-D405-20261130-01/REPORT.md). Independent decoding consumes61% of this serial proof and joined processing outside decoder calls24%; these are now the runtime optimization targets. Future all-in time, whole-family resources/custody/access and D402 scientific approval remain pending. No working-copy release or research run occurred; v1 codec/science and historical data stay unchanged.

**STAGE18 ZIGZAG SOFTWARE PROOF — D404 (30 November 2026).** All72 original primary archives/18 contexts reconstruct exactly in6m50s with native and independent-reference agreement. Zigzag plus byte planes reduces accounted bytes13.87% versus D403 at3. The unchanged8-pilot+20-main conditional forecast now fits at4.61TB versus5.13TB available;10% primary inflation gives5.04TB (86GB headroom), while25% and30 main blocks exceed capacity. [Proof and exact worksheet](docs/evidence/stage18/ZIGZAG-D404-20261130-01/REPORT.md). Native normal/ASan/UBSan checks, six Python cases and14 Stage18 suites pass. Durable codec/custody, full lifecycle timing, scientific/native contracts and readiness remain unqualified. D402 stays proposed; default codecs/science and all historical data remain unchanged. No research run started.

**STAGE18 BYTE-PLANE SOFTWARE PROOF — D403 (30 November 2026).** The isolated reversible byte layout passes72 full retained archives/18 contexts in9m10s; every original/new canonical hash matches, including retained failures. Level3 reduces accounted bytes21.90% versus prior7. The unchanged8-pilot+20-main conditional forecast falls from6.57TB to5.31TB, still185GB above5.13TB available; total runtime and custody remain unqualified. Native normal/ASan/UBSan checks, five Python cases and12 Stage18 suites pass. [Proof, image continuity and exact resource worksheet](docs/evidence/stage18/BYTEPLANES-D403-20261130-01/REPORT.md). Default codecs/scientific profile stay unchanged; D402 remains proposed and no research run started.

**STAGE18 CONTEXT CODEC / PILOT PROPOSAL — D401/D402 (30 November 2026).** All72 primary archives across18 contexts reconstruct exactly at levels7/9 in12m41s. The revised8-pilot+20-main forecast is6.57TB at9 versus5.13TB available; current storage/time budgets do not justify launch. [Measured findings](docs/evidence/stage18/CONTEXT-CODEC-D401-20261130-01/REPORT.md). [D402](docs/decisions/0402-stage18-eight-block-pilot-design-proposal.md) proposes eight complete pilot blocks, fixed candidate windows and explicit stability/covariance/phase rules for owner review; it is inactive and grants no measurements. Further lossless lifecycle/resource work and scientific approval remain required.

**STAGE18 NATIVE LAYOUT REPLAY — D400 (30 November 2026).** The stand reproduces all180 retained native layouts and recalculates all180 exact-count candidates in8.5s. Peak historical family mappings fall from4.97GB to2.72GB; selected writer/process models are refined, without an RSS or future launch-budget claim. [Actual layout evidence](docs/evidence/stage18/LAYOUT-D400-20261130-01/REPORT.md). Private plans/sizing inputs remain on the stand. Next are the prospective Stage18 scientific/native input contract and writer/process qualification; no collection started.

**STAGE18 NATIVE MEMORY CANDIDATE — D399 (30 November 2026).** A separate exact-source capacity/attempt-bound candidate preserves all offered events and reduces summed raw capacity from53.40GB to26.70GB across18 retained representatives. This is a raw-byte comparison, not a future RAM budget. All24 native cases pass normally/ASan/UBSan; six Python cases and nine Stage18 suites pass. [Evidence and phase ledger](docs/evidence/stage18/MEMORY-D399-20261130-01/REPORT.md). Historical plans and native production code stay unchanged. Full prospective native layouts, writer/process limits and pilot design still need qualification; no Stage18 collection started.

**STAGE18 DISK-BACKED CONTROL READER — D398 (30 November 2026).** The new offline reader passes the largest retained control (85.9MB, every field/value) and synthetic inputs beyond both old256MiB limits in3m31s on the stand. It preserves all page values under explicit input/scratch/deadline limits and cleans temporary data. Nine local cases and ten registered checks pass. [Evidence and limits](docs/evidence/stage18/CONTROL-D398-20261130-01/REPORT.md). Stage17 sources/settings stay unchanged. Native writer, whole-capture resource budgets and scientific pilot design still need qualification; Stage18 collection has not started.

**STAGE18 CONTROL RESOURCE BOUNDS — D397 (30 November 2026).** The read-only stand inspection verifies 18 controls/972 residency snapshots in 38.1s. Page arrays account for 94.14% of their JSON bytes. Under the unselected long-window projections and existing capacity rule, raw-only bounds prove seven contexts exceed the old packed-reader limit; five also exceed its control-file limit. [Evidence and exact bounds](docs/evidence/stage18/CONTROL-D397-20261130-01/REPORT.md). Seven planning tests and seven Stage18 suites pass. Next: qualify a lossless Stage18 control/resource profile, then the prospective pilot design and measured budget. Historical data and scientific settings remain unchanged; no new experiment started.

**STAGE18 PRIMARY COMPRESSION — D396 (29 November 2026).** The read-only stand comparison verifies four complete original archives/1834 blocks at levels 3/5/7/9 in 86.8s. Level 7 reduces component-accounted bytes 8.1% relative to level 3; level 9 saves 9.2%. All 38 custody/profile cases and six Stage18 suites pass. [Measurements and refined budget](docs/evidence/stage18/PRIMARY-D396-20261129-01/REPORT.md). The fixed-control illustration fits at level 7, but plausible control growth exceeds its capacity; no feasible whole-campaign budget or pilot count is established. Control-layout/reader qualification and prospective pilot design are next. Default level 3, scientific configuration and all historical data remain unchanged; no new experiment started.

**STAGE18 SOURCE-SHARING SOFTWARE PROOF — D395 (29 November 2026).** Forty retained schedule/node-order archives verify fully; two shared payloads preserve 40 original identities and pass 80 complete readbacks after reopening. The test store uses 8.13 MB versus 157.63 MB of original containers, a 94.8% reduction for those two contents. All 34 custody tests and six registered suites pass. [Actual proof and limits](docs/evidence/stage18/SOURCE-D395-20261129-01/REPORT.md). Historical data stays preserved; no experiment or copy release started. Whole-campaign compression/budgets, source-sharing production admission and scientific qualification remain pending.

**D394 APPROVED — STAGE18 MATCHED-CONTEXT PLANNING (29 November 2026).** The owner approved 18 fixed context horizons while retaining all 180 settings and strict gates. H2 explicitly compares context-specific finite-window regimes including duration. The [accepted amendment](docs/protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-MATCHED-CONTEXT-HORIZONS-v1.md) and [new version2 planning profile](config/stage18/selected-science-d388-d389-d394-v1.json) preserve the old records and leave every duration unset. [Approval and planning evidence](docs/evidence/stage18/ENTRY-D394-20261129-01/REPORT.md). Horizon/stability/covariance qualification, counts, measured budgets, empirical/access admission and separate execution authority remain required. Stage17 stays complete; this approval starts no experiment.

**STAGE18 NEXT-STEP AUDIT — D393 (29 November 2026).** The existing analysis core passes all 15 cases normally and under ASan/UBSan; new checks verify all 4,860 H1/H2 cell weights. S180 cannot provide repeated-block covariance. Applying the one-capture storage ratio to the conditional common-window scenario gives a 13.29 TB archive analogy versus 5.13 TB after illustrative reserves, not an admitted budget. [Evidence and exact worksheet](docs/evidence/stage18/NEXT-D393-20261129-01/REPORT.md). [D394](docs/decisions/0394-stage18-context-specific-horizons-proposal.md) proposes 18 matched-context horizons, explicitly changing finite-window interpretation; it is NOT ACTIVE and authorizes no measurements. Current science/configuration and all 180 settings remain unchanged.

**STAGE18 DURABLE STORAGE SOFTWARE PROOF — D392 (29 November 2026).** A separate stand store durably publishes four primary archives and two joined recipes, reopens successfully and reproduces both original joined hashes with native and independent Python inverses. New primary containers total 126.65 MB (56.0% smaller); 1.80 GB of joined bytes reconstruct exactly. All 22 custody tests and six registered suites pass. [Actual proof and remaining limits](docs/evidence/stage18/STORAGE-D392-20261129-01/REPORT.md). Historical data remains preserved. This qualifies software for one retained capture; campaign budgets, scientific freezes and production/access admission remain pending. No new research run or copy release occurred.

**STAGE18 STORAGE PROOF — D391 (29 November 2026).** The isolated native predictor passes 593 checks under normal execution and ASan/UBSan. On one complete retained Stage17 capture, all four original primary archives/full hashes and 1,834 archive blocks pass; candidate compressed payload plus origin metadata falls from287.42MB to126.47MB. Both original joined streams (1.80GB) reconstruct exactly in memory. [Full-capture proof and limits](docs/evidence/stage18/STORAGE-D391-20261129-01/REPORT.md). Five registered suites pass. This is a byte-reconstruction proof, not an admitted durable archive/recipe provider or a launch budget. All existing data stays retained; no new research measurements or qualification started.

**STAGE18 STORAGE PROTOTYPE — D390 (29 November 2026).** A reversible cold timestamp predictor passes nine new tests and actual in-memory stand reconstruction on eight retained primary frames. Sampled compressed size falls 51.6% at level3 / 62.1% at level19, including predictor metadata; this is not whole-capture qualification or an admitted codec. The pilot also retains 216.45GB of joined data, so its future retention/reconstruction needs a separate resource solution. [Measured prototype and limits](docs/evidence/stage18/STORAGE-PROBE-D390-20261129-01/REPORT.md). The target remains the shortest feasible multi-day Stage18 campaign on existing storage. No new scientific run or qualification started.

**STAGE18 PREPARATION — D388 AND D389 APPROVED (29 November 2026).** The owner selected the application-independent research margin `delta_star=ln(21/20)`; its explicit amendment preserves the original protocol and leaves final treatment-blind freeze pending. The entry assessment verifies that the old D036 whole-matrix zero-loss bound is impractical even with hypothetical all-zero probes. [Acceptance, mathematical proof and resource worksheet](docs/evidence/stage18/ENTRY-D388-20261129-01/REPORT.md); [D389 scientific proposal](docs/decisions/0389-stage18-descriptive-load-and-observed-zero-loss-proposal.md). D389 is separately approved: keep fixed descriptive rates, require strict observed zero loss, and make no prior whole-matrix loss-free probability claim. Scientific horizon/covariance, final counts, affordable budgets, empirical integration and separate access authority remain. Stage17 stays complete; no new measurement or qualification started.

**Historical D387 preparation checkpoint (29 November 2026).** The retained-data audit verifies all 180 summaries: primary effective counts are defined and FAIL in all 180 cases (approximately 1,001–103,422 versus the required 200,000). The current paper and Markdown decisions supply no application budget or approved δ*; the 5% value remains sensitivity-only. [Audit and evidence](docs/evidence/stage18/PILOT-PREPARATION-D387-20261129-01/REPORT.md); [step-by-step preparation plan](docs/STAGE18_PREPARATION_PLAN.md). Stage17 remains scoped operationally complete. Stage18 execution remains prohibited pending scientific freezes, covariance, counts/budget and separate authority. No experiment or rerun was started.

**STAGE17 DESCRIPTIVE PILOT OPERATIONALLY COMPLETE (29 November2026,00:08:00 Moscow).** The signed `SCOPED_STAGE17_OPERATIONALLY_COMPLETE` exit for D310-S180 confirms180/180 captures collected/archived/acknowledged and independently analyzed,1,440 original archives inversely verified, full family consistency PASSED and restored hardware/isolation/maintenance/compaction. Both services exited successfully with zero restarts; fresh original-trust verification at00:24:00 Moscow passed both signatures, report bindings and exit-observer termination. [Completion report and signed proof](docs/evidence/stage17/PILOT-D386-COMPLETE-20261129-01/REPORT.md). Scientific limits remain retained: one measurement's zero-loss gate failed (215 FULL;capture118,cell82),39 warmup zero-loss failures,180 non-PASS effective-count gates and180 withheld secondary p99.99 outputs. The2500-event block-length value is a candidate, with no inferential freeze or repeated-block covariance. Stage18 requires separate planning/freezes and authorization. All179 D385 datasets and completed calibration remain preserved; no rerun or new experiment was started.

**D385 STOPPED AT ARCHIVE ACKNOWLEDGEMENT (28 November2026,00:24:14 Moscow):178/180 captures acknowledged;179 raw captures archived.** Capture179 (ordinal178,cell80) is native-complete and has durable ARCHIVED_AND_RELEASED custody/parent receipts, but the archive deadline expired before native acknowledgement. Capture180 never started. Input verification, both clock pairs, Q15-R/Q15-W and scoped admission passed. Independent family analysis did not start; scientific validity remains NOT_ASSESSED. All179 datasets are retained. Zero restarts; stop-post exited0. Fresh11:26:38 Moscow readbacks verify original hardware/isolation/maintenance/compaction state, empty unlocked lease and no worker/recovery cgroups. [Exact terminal, final custody and restoration](docs/evidence/stage17/PILOT-D385-STOP-20261128-01/REPORT.md). The previous02:00–04:00 finish estimate is withdrawn. No retry or new run was performed. Stage17 is incomplete; Stage18 is deferred.

**D374 HISTORY REPAIR VERIFIED ON STAND (2026-11-25,14:34Moscow); D372 remains STOPPED,0/180 captures.** The repaired history preflight passed91,727files with zero errors/collisions and recognizes only the exact authenticated original S180 plan for the preserved empty/unadmitted reservation. All generic collision/missing-plan gates remain intact. Audit failures/exceptions are saved before rejection; full history checking now precedes restart eligibility. All84 affected registered tests,56 final development-mode tests and protocol/schema/canonical/format checks pass. [Repair and actual stand proof](docs/evidence/stage17/PILOT-D374-HISTORY-REPAIR-20261125-01/REPORT.md). The separate clean55-file1ce4aba candidate authenticated; the failed production package/unit and all original data remain unchanged. No new window, qualification, capture or restart was performed. Redundant PC transport was cleaned. Stage17 remains incomplete; Stage18 execution is deferred.

**Historical D369 approval (2026-11-24):** one separate supervisor may resume under the unchanged 25November16:16:55Moscow deadline. [Acceptance](docs/evidence/stage17/PILOT-D369-ACCEPTED-20261124-01/owner-acceptance.json), [fixed same-window binding](docs/decisions/0370-s180-same-window-operator-binding.md). The old failed attempt is charged30s of the combined metadata budget;570s remain. No source generation, completed verification, calibration or measurement will be repeated. Packaging/data dependencies are repaired; implementation/regression/stand preflight precede the one restart. The one restart has now launched; its actual current phase is reported above.

**D367 stopped (2026-11-24, 16:16:55 Moscow): 0/180 captures; supervised abort VERIFIED.** The relocated namespace reader lacked its three frozen declaration files. It failed before namespace creation, source-verification permit consumption, qualification or hardware preparation. Stop-post exited0 and proved unchanged controls/MSRs/lease; both old attempts remain preserved with zero restarts. The packaging fix now passes all11 service tests and actual stand candidate authentication, including the exact reader and all three frozen files. [Failure and remaining steps](docs/evidence/stage17/PILOT-D367-CONTINUATION-20261124-01/REPORT.md). [D369](docs/decisions/0369-s180-startup-failure-and-same-window-restart-proposal.md) is now accepted for one restart within the unchanged deadline; fresh actual gates remain required. Stage17 remains incomplete; Stage18 execution is deferred.

**Historical D367 approval (2026-11-24):** the owner approved one new 24-hour continuation using all36 retained schedules, with no regeneration or automatic retry. [Acceptance record](docs/evidence/stage17/PILOT-D367-ACCEPTED-20261124-01/owner-acceptance.json). [Implementation and exact release bindings](docs/decisions/0368-s180-retained-bank-implementation-and-release-bindings.md). The new root/service is separate from the failed attempt; the four-hour bank verification cap includes ownership and sealing. Independent verification, fresh qualification, scoped admission, all180 captures, validation and operational exit remain pending. Estimated runtime is12–14h after launch, excluding remaining software preparation; no new operational window or measurement has started. Stage17 remains incomplete and Stage18 execution is deferred.

**S180 repair verified (2026-11-24, 15:31 Moscow):** clean native revision55f4065 accepts the unchanged retained-bank identities and passes all180 read-only layouts on the actual stand. All nine generated-code audits,42 normal/ASan/UBSan native cases and117 affected Python cases pass. Both the source-ID defect and proven pre-hardware abort cleanup are fixed. [Clean build and stand proof](docs/evidence/stage17/PILOT-D366-CLEAN-20261124-01/REPORT.md). The failed operator remains stopped, all36 schedules/108 original bank files remain unchanged, and0/180 scientific captures have run. Controller rebinding, independent source verification, qualification and collection remain pending. [D367](docs/decisions/0367-s180-retained-bank-continuation-proposal.md) is now accepted for one retained-bank continuation; actual release/readiness/qualification and scoped admission gates still precede collection. Stage17 remains incomplete; Stage18 execution is deferred.

**Historical S180 failure (2026-11-24,14:34 Moscow): all36 input schedules generated,0/180 captures.** The native planner rejected slash-containing approved artifact IDs before qualification or hardware preparation; the stop-post hook also failed on its absent pre-hardware owner record. All108 bank files and failure evidence remain retained on the stand, with zero restarts. Fresh14:54 readbacks confirm original CPU0/1/8 MSR values, compaction1 and no experiment/recovery cgroup. Independent source verification and scientific collection have not occurred. The previous03:00 estimate is withdrawn; preserve the failed root/window and do not retry automatically. [Failure diagnosis](docs/evidence/stage17/PILOT-S180-STOP-20261124T113434Z/REPORT.md).

**Current EXT007 checkpoint (2026-11-20, 07:36:08 Moscow): scoped descriptive calibration COMPLETE and operationally ADMITTED.** Q16a **708**, Q16b **120** and Q16c **180** validated reports are preserved in the owner-signed descriptive freeze. The actual policy65/journal62 preview, canonical resolution007/journal000010 and final full replay passed. All six prior resolutions and three transitions are unchanged. The finite metadata service exited0 with no PID/control group; the native cgroup is absent and the restored guard remains1. [Completion report and actual proof](docs/evidence/stage17/EXT007-D309-ADMITTED-20261120-01/REPORT.md).

No completed measurement, raw validation or qualification was repeated; raw stays on the stand. Q16b retains its two-repetition descriptive method and no59-run tolerance guarantee. Q16c retains86 UNRECORDED/94 VERIFIED_ZERO platform strata; separate zero-loss gates FAIL in3 measurement captures and25 warmups, with all valid FULL evidence retained. Final feasibility/scale and legacy statistical guarantees remain unresolved. **Full Stage17 is incomplete:** actual EXT008–010, pilot/exit await completion of the active approved S180 route and exact admission; Stage18 remains deferred. The two metadata failures, their original source, signed freeze and preview custody history remain preserved.

**S180 APPROVED — native entry, planning, signatures and generated code verified; operational admission pending.** The owner approved all180 settings once,5s warmup/1s measurement, descriptive initial rates, one24h cap and stand-only lossless custody. [Exact D310 acceptance](docs/evidence/stage17/PILOT-D310-ACCEPTED-20261120-01/owner-acceptance.json). [D317](docs/evidence/stage17/PILOT-D317-WORKER-20261121-01/REPORT.md) verifies the native worker/archive entry; [D318](docs/evidence/stage17/PILOT-D318-PLANNING-20261121-01/REPORT.md) fixes R1 input and derives all180 prospective layouts; [D319](docs/evidence/stage17/PILOT-D319-AUTHORITY-20261121-01/REPORT.md) verifies the owner signature boundary and exact request construction (57 focused CTest entries, including11 new crypto/contract cases).

[D320 clean-release/codegen proof](docs/evidence/stage17/PILOT-D320-CODEGEN-20261122-01/REPORT.md) verifies the clean34247ce native candidate: eight existing gates pass; a separate dual-disassembler audit covers20 actual pilot plus42 formal workers and48 rejected machine mutants. Six report-binding tests pass. The optimized41-entry regression passed36 within the managed boundary; all six affected IPC cases pass unchanged outside its SO_PEERCRED restriction. The initial toolchain/provenance failures and corrections remain visible. This is software verification, not stand qualification.

[D321 directory-admission proof](docs/evidence/stage17/PILOT-D321-RESERVATION-20261122-01/REPORT.md) removes the circular output-inode/EXT009 dependency: reserve one real FAMILY directory without capture authority, admit EXT008/009 using its identity, then bind actual EXT009 before capture. Eight filesystem,12 signature/contract and18 combined original/reserved broker tests pass, plus a targeted post-archive admission-drift case;11 related CTest entries also pass. The native34247ce bytes and D320 codegen proof remain unchanged. No real scoped resolution or stand reservation is issued by these software tests.

[D322 journal proof](docs/evidence/stage17/PILOT-D322-JOURNAL-20261122-01/REPORT.md) verifies ordered signed S180 EXT008–010 persistence anchored in the unchanged original seven resolutions. Fifteen signature/filesystem/fault cases pass against the frozen release; five related CTest suites pass (45 cases). Independent semantic replay is mandatory, historical proof grants no live permission, and the legacy descriptive-only guard remains intact. Actual semantic fact producers and the qualified parent/profile are still pending; no real scoped admission or stand action occurred.

[D323 original-source proof](docs/evidence/stage17/PILOT-D323-SOURCES-20261122-01/REPORT.md) verifies the full36-source S180 bank against its exact frozen plan and accepted generator, including PILOT/WARMUP roles and slash-separated namespaces. Fourteen S180 cases and the existing Q16c/planning suites pass (20 cases). Tests generate only a disjoint synthetic bank; actual sources, namespace freshness, resource admission and qualified producer/journal integration remain pending. No stand preparation or operational window started.

[D324 owned-source proof](docs/evidence/stage17/PILOT-D324-OWNED-SOURCES-20261122-01/REPORT.md) connects once-verified original sources to sealed native inputs and short signed-journal replay in the same parent process. Fourteen new cases and four related suites pass (46 cases), including actual child reads and failure cleanup. Serialized success reports cannot construct the owner; original/descriptor changes block reuse. Full qualification/resource semantics remain pending. No stand action or pilot window started.

[D325 namespace/history proof](docs/evidence/stage17/PILOT-D325-NAMESPACES-20261122-01/REPORT.md) freezes360 phase IDs,36 shared source declarations and52 namespaces. Candidate read-only previews pass over91,723 stand/36,812 local metadata files with no collisions;24 software cases pass. The original legacy diagnostic is preserved and its exact wrapper recognized; only1.73MB historical plan metadata was retrieved. No registration or pilot started. Stand timing suggests6.8h for serial generation/verification kernel work, before other overhead; it is not a whole-pilot ETA.

[D326 resource/deadline proof](docs/evidence/stage17/PILOT-D326-RESOURCES-20261122-01/REPORT.md) verifies the full180-setting prospective packet against unchanged native34247ce:584.8GB archive upper bound,164.7GB conservatively summed requested process/page caps and23h48m1s declared stage caps. The source owner now requires a separate setup-bounded loading deadline;67 affected registered cases and repository checks pass. Read-only locked replay finds no pending custody/reservations and579.6GB quota usage. These are prospective limits and selected observations, not qualified resource admission or a measured whole-run ETA. The parent/profile, semantic producers and independent pilot validator remain pending; no stand preparation or window started.

[D327 parent handoff proof](docs/evidence/stage17/PILOT-D327-PARENT-20261122-01/REPORT.md) connects quota-accounted one-attempt consumption to the actual native channel, broker, independent ledger/archive checks and durable parent receipt before ACK. Failed/partial evidence receives only a stop ACK; other failures latch the parent/channel. Seven affected suites pass76 cases; all12 parent cases also pass Python debug/development checks. This is the attempt/archive portion of the parent, not the remaining outer launcher, semantic/resource admission or independent pilot validator. No stand action or window started.

[D328 owned-launch proof](docs/evidence/stage17/PILOT-D328-LAUNCHER-20261123-01/REPORT.md) implements sealed native dispatch, child-only limits, bounded console/IPC, stop-ACK finalization, descendant reaping, mandatory restoration and original terminal gates. All106 affected registered cases,15 Python debug cases, targeted static checks and the new C++ endpoint’s ASan/UBSan case pass. Original native administrative metadata now counts in the S180 quota. Actual fixed operator/profile and semantic/restoration implementations plus independent scientific validation remain pending; no stand action or window started.

[D329 stand-environment proof](docs/evidence/stage17/PILOT-D329-ENVIRONMENT-20261123-01/REPORT.md) implements the fixed Intel06_3EH CPU0/1/8 restorer, owned managed isolation and native placement before exec with independent kernel readback. Sixteen environment and18 launcher cases, including preparation-timeout cleanup, pass Python development/debug checks; all125 cases in10 affected registered suites pass. The corrected prospective monitoring packet retains all180 settings and the original limits. Read-only stand inspection confirms the original journal/core bytes; no actual preparation, qualification or operational window started. The fixed qualified operator/profile, semantic producers, exact admission and independent scientific validator remain pending.

[D330 archive-package proof](docs/evidence/stage17/PILOT-D330-ARCHIVE-PACKAGE-20261123-01/REPORT.md) fixes the missing actual S180 broker in the historical profile’s closure through a separate fixed profile and clean-source component package. All134 cases in11 affected suites and11 development/debug cases pass, including a real sealed-broker/codec round trip for all eight originals. A clean35-file component from0f1b962 also passes exact package replay and runtime loading. The original archive profile, codec and frozen native remain unchanged. This is the archive portion of packaging; the qualified outer operator, actual semantic producers/live admission and independent scientific validator remain pending. No stand preparation, qualification, pilot or operational window started.

[D331 live-resource proof](docs/evidence/stage17/PILOT-D331-RESOURCE-ADMISSION-20261123-01/REPORT.md) implements the owned EXT009 resource checker: exact cold native/layout/output arithmetic, actual source/image/prestate checks, physical/ancestor memory and parent-limit checks, locked original reservation/custody/capacity replay, and future metadata/inode/ledger budgets. All141 cases in11 affected suites pass. A failed live handle cannot retry; historical inspection preserves only its originally derived context. This is the mechanism, not an actual scoped admission: the qualified outer operator/EXT008 producer and independent scientific validator remain pending. Direct read-only SSH confirms no matching native process/S180 cgroup and the unchanged accepted journal; no preparation, qualification or window started.

[D332 qualification-helper proof](docs/evidence/stage17/PILOT-D332-QUALIFICATION-HELPERS-20261123-01/REPORT.md) fixes a reproduced stale /2 self-test check in the auxiliary evidence tool whose accepted builder already emits /3. Its new registered regression, GCC ASan/UBSan round trip and six helper software diagnostics pass; the measurement worker remains unchanged. Generic06_55H hardware actions are excluded from the stand route. The corrected auxiliary also passes its regression in a clean3266ed3 Release build, separately from frozen native34247ce. The full qualified outer operator/EXT008 producer still precedes actual qualification; no stand run/window started.

**D333/D334 implemented and software-verified.** The owner-approved [S180 compaction extension](docs/decisions/0333-s180-locked-compaction-extension-proposal.md) is bound by [its acceptance record](docs/evidence/stage17/PILOT-D333-ACCEPTED-20261123-01/owner-acceptance.json). The owned guard, fixed supervised recovery, checkpoint checks and exact restoration pass150 cases in10 related suites,21 debug guard cases and14 original guard cases. The recomputed archive ceiling rises1060380 bytes; time caps stay unchanged. A [follow-up regression](docs/evidence/stage17/PILOT-D334-RESTORATION-QUARANTINE-20261123-01/REPORT.md) fixes lease clearance after incomplete platform restoration; all73 affected integration cases and22 guard cases in Python debug mode pass. [Evidence](docs/evidence/stage17/PILOT-D334-COMPACTION-INTEGRATION-20261123-01/REPORT.md). Actual operator/profile, EXT008 producer and scientific validator remain pending; no stand control, qualification or window has started.

[D335 clock-qualification proof](docs/evidence/stage17/PILOT-D335-CLOCK-QUALIFICATION-20261123-01/REPORT.md) completes the owned near/far clock portion of Step3: fixed sealed helper, ordered single-use placement, original deadlines, protected raw summaries, bounded console and independently verified child cleanup. All20 clock cases pass normally and in Python debug mode, alongside86 related integration cases; the separate endpoint passes GCC ASan/UBSan and targeted static analysis. Initial encoding, entry-budget and shell-umask defects are retained with corrections. Full Q15 qualification, EXT008 producer, qualified outer operator/profile and scientific validator remain pending. No stand control, qualification, source generation or operational window started.

[D336 Q15 signed-input proof](docs/evidence/stage17/PILOT-D336-Q15-SIGNED-INPUTS-20261123-01/REPORT.md) completes the separate signed R/W request boundary for the current frozen worker, preserving original EXT003 and all seven resolutions. Actual SSHSIG, fixed CPU0/1/8 prestate/session scope, original qualification deadlines and legacy native request/context compatibility pass43 cases in3 suites; all16 new cases pass Python debug allocation. Reproduced missing root metadata and request-serialization defects are corrected; legacy serializers and schemas stay unchanged. Persistent Q15 collection/live facts, outer operator/profile, EXT008 admission and scientific validation remain pending. No stand action or operational window started.

[D337 persistent-Q15 proof](docs/evidence/stage17/PILOT-D337-Q15-SESSION-20261123-01/REPORT.md) completes the owned R/W transport portion of Step3: one retained native process/buffer, independently checked R evidence before a separate W signature, actual private-pipe barrier, exact readbacks and bounded supervised cleanup. All25 new cases pass Python development/debug checks, including the separate GCC ASan/UBSan peer; six existing suites pass108 cases. A ready-file publication race is prevented by observing the actual control-pipe read; denied procfs access stops without fallback. An additional4MiB/40 inodes is explicitly required for Q15 metadata. Frozen native34247ce and completed calibration are unchanged. Read-only SSH confirms the accepted journal is unchanged and S180 is idle. Complete EXT008 semantics, qualified operator/profile and independent scientific validation remain pending; no actual qualification or operational window started.

[D338 T0 codegen proof](docs/evidence/stage17/PILOT-D338-T0-CODEGEN-20261123-01/REPORT.md) fixes a qualification gap: the original standalone checker audited only the PREFETCHW mapping, while this stand uses approved T0-only. The explicit T0 target now verifies all three actual emitter sites and rejects five machine mutants under GNU and LLVM22 for both GCC16 and Clang22. Both original mapping audits remain passing; all10 targeted cases, both compiler ASan/UBSan T0 self-tests and repository checks pass. The emitter header matches frozen34247ce exactly; the measurement worker is unchanged. Both support probes are rebuilt from clean d024758 with actual compiler/command metadata; the unchanged typed builder also passes10 software envelopes and rejects2 missing-proof cases. This is software proof, not actual qualification or EXT008 admission; the operator/profile, semantic facts, calibration compatibility and independent scientific validator remain pending. No stand action or operational window started.

[D339 dynamic-qualification proof](docs/evidence/stage17/PILOT-D339-QUALIFICATION-EVIDENCE-20261123-01/REPORT.md) completes owned Q15 evidence retention and its accepted-builder export:21 original files remain bound; ten near/far qualification envelopes preserve actual producer identities, original timestamps and source hashes. Completed proofs remain inspectable after action expiry within the original operational window and cannot start another run. All six registered suites pass; both optional sanitizer cases are separately exercised and pass. One hundred distinct cases are covered across registered/explicit runs. The actual D338 support and clean builder pass debug integration, including timeout/failure retention, tamper latching and original-seven/profile lineage. Existing4MiB/40-inode metadata bounds are unchanged. A local compatibility audit finds eight libraries identical, with three changed calibration capture objects and one added pilot object; compatibility admission remains pending. Completed calibration and frozen native34247ce are unchanged. Current platform/compatibility semantics, qualified operator/profile and independent pilot validator remain; no stand qualification or operational window started.

[D340 software-compatibility proof](docs/evidence/stage17/PILOT-D340-CALIBRATION-COMPATIBILITY-20261123-01/REPORT.md) verifies the exact accepted calibration-release to frozen34247ce software edge: eight identical libraries, explicitly reviewed calibration archive changes and all193 current native source files. The original bundle has121 native files;54 omitted originals are separately pinned to identical Git blobs at both revisions, and18 pilot files are added. Actual original/current codegen report bindings pass. Six registered suites cover68 cases, six additional codegen-binding cases and19 Python debug cases pass; the real-artifact integration also passes in debug mode. The initial JSON/source-closure and test-fixture errors are retained. The owned proof rehashes files and ancestry, latches alteration and rejects inspection mirrors for execution; full EXT008 and execution authority remain false. Read-only SSH confirms idle services/native workers and the unchanged journal. Completed calibration and frozen native are unchanged. Current platform semantics, qualified operator/profile and independent scientific validator remain pending; no operational window started.

[D341 current-geometry/regime proof](docs/evidence/stage17/PILOT-D341-PLATFORM-GEOMETRY-20261123-01/REPORT.md) connects fresh fixed kernel metadata to the owned qualification/environment and exact calibration-software edge. The pinned prospective request matches two read-only stand snapshots; all six full-footprint boundaries remain512 /65536 /1048576. Actual global NUMA balancing1, THP madvise and schedutil policies are recorded without changing them or claiming they are disabled. Original/current queue and workload archives are identical; the real D340 ABI check passes. Seven related suites collect134 cases:132 pass and2 optional native sanitizer cases skip; all22 new cases pass across registered/explicit runs, with debug coverage, two final targeted checks and an extra request-tamper regression. Original report identity is stable, current facts are freshly checked, and failure latches restoration only. Full platform inventory, full EXT008 and execution remain false. The stand is S180-inactive at12:49:43UTC; no operational window started. Full source/namespace/EXT008 semantics, qualified operator/profile and independent scientific validator remain before exact admission and the whole-run ETA.

[D342 namespace/source-membership proof](docs/evidence/stage17/PILOT-D342-NAMESPACE-ADMISSION-20261123-01/REPORT.md) verifies a durable single-owner claim, strict fresh stand-history boundary, one source-generation consumption and all108 original source-file bindings through the actual sealed source owner. The actual PC audit preserves three exact ceiling-only software declaration matches and its original FAIL; a separate exact-byte review accepts no unknown consumption. Six registered suites pass79 cases, including18 new cases; all18 and two final affected cases pass Python debug checks. Original audit support is retained, with no recursive public JSON copy. No actual stand reservation, source generation or operational window started. The supervised source author, complete EXT008 semantics, qualified operator/profile and independent pilot validator remain before the whole-run ETA and exact admission.

[D343 supervised-source-author proof](docs/evidence/stage17/PILOT-D343-SOURCE-AUTHOR-20261123-01/REPORT.md) verifies one owned serial generation child, concrete-plan construction, one independent accepted-generator verification and same-parent sealed source membership. All115 cases in nine registered suites pass; all14 new cases pass Python debug checks, including interruption immediately after fork, timeout, escaped descendants and retained partial outputs. Fixed source ceilings require1.443GB binary/1.519GB bank storage, plus explicit metadata commitments within the existing limits. The frozen native correctly rejects changed software fixture blueprints; its actual cold planning tests remain separate. No actual research source, stand preparation, qualification or window started. Complete EXT008 semantics, qualified outer operator/profile and independent pilot validator remain before the whole-run ETA and exact admission.

[D344 scoped-EXT008 semantic proof](docs/evidence/stage17/PILOT-D344-PLAN-ADMISSION-20261123-01/REPORT.md) connects actual source/namespace, qualification, current platform, software compatibility and reserved FAMILY owners to the closed signed-journal context. Eight suites collect124 cases:123 pass and one optional native sanitizer case skips; all13 new cases pass Python debug checks, including actual signed-journal integration. The17:07Moscow read-only check confirms idle services, no S180 directory/cgroup and unchanged journal/controls. No operational preparation or admission occurred. Repeated historical custody replay is a concrete short-admission timing risk: the next integration must retain one actual locked programme owner and safely release it to launch. The qualified outer operator/profile, independent pilot validator, whole-run ETA and exact admission remain pending.

[D345 held-custody admission proof](docs/evidence/stage17/PILOT-D345-ADMISSION-CUSTODY-20261123-01/REPORT.md) retains one actual programme replay/lock across scoped admission, verifies every original filesystem stamp and fresh capacity, publishes EXT009 once and releases only after exact authorization/native identity to the original relocking launcher. All84 cases in six registered suites pass; all12 new cases and two final handoff/signature cases pass Python debug checks. Actual read-only stand rechecks take about0.60s after one30.05s replay over79869 records/100295 objects. Existing UID1000 ownership is preserved. Distinct preparation/lifetime/admission deadlines keep the original caps. No source, qualification, actual admission or window started. The independent pilot validator, qualified outer operator/profile, full ETA/budgets and actual admission remain pending.

[D346 exact numerical conventions are owner-approved](docs/evidence/stage17/PILOT-D346-ACCEPTED-20261123-01/REPORT.md), binding the unchanged proposal3563546e... and acceptanceb0ef4397.... This prospective amendment fixes the pilot autocorrelation/IPS numerical choices and retains all undefined/low-count/FULL outcomes, the180 settings and existing limits. An independent18324-comparison algebra check passes. No actual analysis, source, qualification or operational window was started; implementation, independent raw validation and the qualified operator/profile still precede complete ETA/budget/admission.

[D347/D348 pilot-analysis software proof](docs/evidence/stage17/PILOT-D348-RAW-JOIN-20261123-01/REPORT.md) implements the approved exact tail numerics and an independent scheduled primary-join core. Five registered suites pass65 cases;49 related cases pass Python development/debug execution. Maximum-size synthetic stand numerics take2.26s and187864KiB RSS; this is not empirical latency or a whole-run ETA. FULL, undefined/low effective counts and normal drain are retained, with warmup separate. The extra unchanged-C++ lint pass was interrupted and is not claimed passing; targeted checks pass and frozen native34247ce is unchanged. Full controls/family validation, supervised durable analysis publication, qualified outer operator/profile and complete ETA/resource admission remain pending. No actual source, qualification, admission or operational window started; Stage17 remains incomplete and Stage18 execution deferred.

[D349 nine-region capture-control proof](docs/evidence/stage17/PILOT-D349-CAPTURE-CONTROLS-20261123-01/REPORT.md) verifies the actual pilot lifecycle, all54 queries/environment evidence, exact admitted layout, private cleanup and later shared-context release. Eighteen new cases pass Python development/debug execution; eight registered suites pass123 distinct cases, and protocol/schema/canonical checks pass. The original seven-region route and frozen native are preserved. The19:07Moscow read-only stand check confirms idle services, no native runner/prospective directory and the unchanged journal. Full source/arena/node integration, raw joins and durable analysis publication, qualified outer operator/profile and complete ETA/resource admission remain before launch. No actual preparation, qualification or operational window started; Stage17 remains incomplete and Stage18 execution deferred.

[D350 integrated capture/analysis proof](docs/evidence/stage17/PILOT-D350-CAPTURE-VALIDATION-20261123-01/REPORT.md) connects original-byte source/arena/node/control checks, both primary joins, approved tail numerics and exclusive durable publication with six normative stream envelopes. All21 new cases pass Python development/debug execution; seven registered suites pass104 cases and protocol/schema/canonical checks pass. FULL/all-FULL, drain and undefined/low counts remain retained; no source or measurement is repeated. Conservative joined output plus metadata is433.2GB logical before other workspace/physical charges; aggregate admission remains pending. The19:39Moscow read-only check confirms an idle stand and unchanged journal. Whole-family lineage/custody/restoration, supervised analysis, qualified operator/profile and full ETA/budget remain before launch. Stage17 is incomplete; no operational window or Stage18 execution started.

[D351 whole-family validation proof](docs/evidence/stage17/PILOT-D351-FAMILY-VALIDATION-20261123-01/REPORT.md) checks the exact180 captures/1980 native references,36 paired sources,six shared contexts, both recorded restorations and complete analysis metadata. All14 new cases pass Python development/debug checks; five registered suites pass85 cases and protocol/schema/canonical checks pass. FULL, undefined and low counts remain retained. Actual provenance/custody, supervised analysis, live restoration and operational exit remain separate unverified gates. The read-only stand check confirms idle services and unchanged journal. Supervised archive inverse/analysis, qualified operator/profile and full ETA/resource admission remain before launch. No source, qualification or operational window started; Stage17 remains incomplete and Stage18 execution deferred.

[D352 retained-analysis resource proof](docs/evidence/stage17/PILOT-D352-ANALYSIS-RESOURCES-20261123-01/REPORT.md) fixes the live gate to include all retained joined outputs and explicit other workspace/scratch commitments within unchanged limits. All17 resource cases pass Python development/debug checks; five affected registered suites pass72 cases and protocol/schema/canonical checks pass. Planned workspace under unchanged D334 ceilings is448.0GB before other commitments; actual census/allocation admission remains pending. Initial protected-root fixture errors are retained; isolated ownership-preserving tests pass. No stand action, source, qualification, raw reanalysis or operational window started. Supervised inverse/analysis timing, qualified operator/profile and complete ETA/admission remain before the conditional pilot; Stage17 remains incomplete and Stage18 execution deferred.

[D353 measured analysis/resource-phase proof](docs/evidence/stage17/PILOT-D353-ANALYSIS-PHASE-20261123-01/REPORT.md) finds the four-worker join proposal exceeds the90-minute cap at conservative sizes. Twelve actual stand cores process six million synthetic events in14.399s including generation; the join-only projection is72.165minutes, with full analysis timing still pending. The owned transition requires source release without aliases, verified environment restoration, no remaining child, fresh memory/limits and distinct physical cores before the larger196GiB stage. Eight registered suites pass122 cases;47 ownership/restoration/phase cases pass Python development/debug checks. No research raw was read, scientific source generated, hardware changed or operational window started. Fixed complete analysis/supervision, qualified operator/profile and whole ETA/resources/admission remain; Stage17 is incomplete and Stage18 execution deferred.

[D354 archive-analysis adapter proof](docs/evidence/stage17/PILOT-D354-ARCHIVE-ANALYSIS-20261123-01/REPORT.md) connects actual profile-bound eight-file inverse, all independent capture checks and permanent joined publication. Nine cases pass Python development/debug execution; seven registered suites pass105 cases and protocol/schema/canonical checks pass. Exact header run/phase/worker checks reject coherently relabelled archives; failed spools/results remain retained and successful synthetic spools are cleaned. Actual custody/provenance and worker completion remain separate unverified gates. Fixed twelve-worker supervision, full timing and the qualified outer operator/profile still precede complete ETA/census/admission and the conditional pilot. No research raw was read/copied, actual source/qualification or operational window started; Stage17 remains incomplete and Stage18 execution deferred.

[D355 owned analysis-pool proof](docs/evidence/stage17/PILOT-D355-ANALYSIS-POOL-20261123-01/REPORT.md) implements12 bounded workers, two per shared context, without changing the180 measurements. Actual readiness, archive inverse/capture validation, output bindings, worker exit and descendant cleanup precede success; failures retain evidence and cannot retry. Fifteen cases pass Python development/debug checks; eight registered suites pass113 cases and format/protocol/schema/canonical checks pass. The single-child cleanup mismatch and fixture-budget errors are retained and fixed. New family metadata reserves4MiB within unchanged workspace; actual census remains pending. Read-only SSH confirms an idle unchanged stand. Actual custody/family integration, qualified operator/profile and whole timing/ETA/admission remain before the conditional pilot. No scientific source, qualification, research raw analysis or operational window started; Stage17 is incomplete and Stage18 execution deferred.

[D356 original-custody/family analysis proof](docs/evidence/stage17/PILOT-D356-FAMILY-ANALYSIS-20261123-01/REPORT.md) connects actual retained native/parent records, fresh original ledger/custody, the owned worker pool and all180 family-consistency checks. Seven cases pass Python development/debug execution; five relevant registered suites pass64 cases and format/protocol/schema/canonical checks pass. The reopened storage-extension selection issue is fixed without creating a family or modifying its ledger; the failure remains retained. Completed report publication is bounded/durable and late failures keep uncommitted evidence. Full180-capture stand operation is unverified; final live restoration, operational exit and inference remain separate. Fixed qualified operator/profile, full timing/census/ETA/admission and the single pilot remain. No scientific source, qualification, research raw read/copy or operational window started; Stage17 is incomplete and Stage18 execution deferred.

[D357 final environment readback proof](docs/evidence/stage17/PILOT-D357-FINAL-ENVIRONMENT-20261123-01/REPORT.md) adds the once-only read-only post-analysis restoration check. Fifteen new cases pass Python development/debug allocation; five affected registered suites pass74 cases and pinned format/protocol/schema/canonical checks pass. Actual complete MSRs, CPU root state, maintenance, recovery service and original empty compaction lease/control must match; changed state fails without repair or retry. Family analysis reports version2 and leaves signed operational exit/inference false. Read-only SSH confirms an idle unchanged stand. No research source, qualification, raw read/copy or operational window started. Fixed operator/profile, complete timing/census/ETA/admission and the single pilot remain; Stage17 is incomplete and Stage18 execution deferred.

[D358 analysis timing/optimization proof](docs/evidence/stage17/PILOT-D358-ANALYSIS-TIMING-20261123-01/REPORT.md) measures actual stand synthetic archive-to-publication throughput. Twelve physical cores project107.25minutes at the conservative row ceiling, exceeding the90-minute analysis cap before maximum metadata/family overhead; this blocks a fitting ETA claim. The packed-row/clock optimization preserves the original checks and joined bytes. Eighteen debug cases and100 cases across seven registered suites pass, with format/protocol/schema/canonical checks. Optimized stand timing, maximum metadata/context timing, fixed operator/profile, census and whole ETA/admission remain. No experiment, scientific source, qualification, research raw read or operational window started; Stage17 remains incomplete and Stage18 execution deferred.

[D359 optimized stand timing/runtime proof](docs/evidence/stage17/PILOT-D359-OPTIMIZED-STAND-20261123-01/REPORT.md) confirms a21.9percent improvement in the same12-core synthetic case and a larger24-million-event pass. Primary/page/context component projections total85.6minutes at conservative ceilings, excluding additional serial custody archive hashing and full family/final/outer overhead; complete90-minute accounting and whole ETA remain pending. Fresh locked replay preserves79869 records, the original tip, UID1000 and579.6GB quota usage;37.5GB candidate extents still need W/S classification. A clean877271c archive component loads against the exact accepted stand runtime, without qualification or native authority. No research source, raw read, qualification, pilot or operational window started; Stage17 is incomplete and Stage18 execution deferred.

[D360 post-collection input proof](docs/evidence/stage17/PILOT-D360-ANALYSIS-INPUT-20261123-01/REPORT.md) removes the duplicate serial physical-archive read during analysis preparation. Actual original ledger/header checks produce explicitly pending inputs with no native-continuation permission; the owned inverse workers still verify every physical/canonical byte before publication. The strict collection registry remains unchanged. Twenty-three targeted debug cases and153 cases across ten registered suites pass; final failure-latch checks and format/protocol/schema/canonical checks pass. Family reports become version3 and preserve final live restoration/exit separation. D361's clean rebuild corrects the component assessment: all35 archive payload files remain identical; reuse D359's verified component and bind changed parent sources in the outer profile. Fixed operator/profile, W/S classification and exact whole ETA/budget/admission remain before the one pilot; no scientific source, qualification, raw read or operational window started. Stage17 remains incomplete and Stage18 execution deferred.

[D361 original-owner replay proof](docs/evidence/stage17/PILOT-D361-OWNER-REPLAY-20261123-01/REPORT.md) connects unchanged original semantic/signature validation to the root controller through a supervised full-UID/GID1000 reader. Actual stand replay preserves all seven resolutions and three transitions in41seconds, with exit0, complete cleanup and unchanged root credentials/journal. Seventeen development/debug cases and58 cases across four registered suites pass; contract checks pass. No key permissions, native code, calibration or measurement changes. Fixed operator/recovery/exit wiring, W/S classification and whole ETA/budget/admission remain before the single pilot. No S180 namespace, source preparation, qualification or operational window has started; Stage17 remains incomplete and Stage18 execution deferred.

[D362 stand packet/storage proof](docs/evidence/stage17/PILOT-D362-STAND-PACKET-20261123-01/REPORT.md) binds the verified stand runtime while preserving every scientific field and limit. Frozen native cold description and resource arithmetic pass;15 development/debug and75 cases across six registered suites pass, with contract checks. The complete retained-root stat survey finds previously omitted continuation scratch. Conservative88GiB commitments in each W/S pool plus8GiB future outside-pool obligations pass original policy arithmetic, with7.27GB workspace headroom; all historical/failed data remains preserved. Fresh census/programme/capacity admission is still required. Fixed qualified operator/profile/recovery/exit wiring and complete whole ETA/budget remain before the single pilot. No S180 namespace, source preparation, qualification or24-hour window started; Stage17 remains incomplete and Stage18 execution deferred.

[Cold controller stand proof](docs/evidence/stage17/PILOT-COLD-CONTROLLER-20261123-01/REPORT.md) installs and verifies clean0919b87 common dependencies and the complete frozen34247ce source/tool closure under protected /opt roots. Actual stand native identity, original-seven semantic/signature replay,36-stream cold requirements and193-file native compatibility pass in43.30seconds. The accepted historical release locator and required verifier-tool closure are verified; initial packaging diagnostics remain retained. Verified duplicate PC software trees/transports are cleaned, with all stand research evidence preserved. No S180 namespace, research source bank, qualification or24-hour window starts. Fixed outer execution-service/profile/recovery/exit wiring and full whole-run ETA/fresh admission remain before the single pilot; full Stage17 remains incomplete and Stage18 execution deferred.

[D363 execution coordinator proof](docs/evidence/stage17/PILOT-D363-EXECUTION-COORDINATOR-20261124-01/REPORT.md) joins once-only sources, fresh qualification, actual signed scoped admission, native/custody collection and post-restoration family analysis. Twenty final coordinator cases and94 unchanged affected cases pass, including real signatures/journal/programme bindings and explicit software physics boundaries. The actual stand cold import/archive-contract check passes; report-only entry cannot create a study namespace. No native code or scientific limits change. Qualified root entry/service/profile, complete whole ETA/fresh readiness and independent operational exit remain before the single pilot. No source preparation, qualification or24-hour window started; Stage17 remains incomplete and Stage18 execution deferred.

[D364 fixed service and independent exit](docs/evidence/stage17/PILOT-D364-SERVICE-EXIT-20261124-01/REPORT.md) adds the qualified root entry, exact package/readiness checks, historical signed handoff and a separate read-only exit observer. All180 settings and native34247ce stay unchanged; completed measurements/inverses are not repeated for exit. Software-only metadata timing completes the estimated analysis budget at89m09s and the whole-pilot estimate at about16h, under the existing24h cap. Service packaging and actual live admission remain pending; no S180 source, qualification, capture or operational window has started. Scoped descriptive exit grants no inferential freeze or Stage18 execution authority.

[D365 original-owner trust correction](docs/evidence/stage17/PILOT-D365-PUBLIC-TRUST-20261124-01/REPORT.md) fixes the actual root-controller/UID1000 public-trust mismatch found at the final read-only preflight check. An actual stand challenge now verifies and a changed message is rejected, with original trust bytes/owner/mode unchanged. Original journal replay and all experimental/native/archive methods stay fixed. Updated package/regression checks precede launch; no operational root, qualification, capture or24h window has started.

[D366 repair implemented](docs/evidence/stage17/PILOT-D366-REPAIR-20261124-01/REPORT.md): S180 now accepts the approved source artifact IDs unchanged, checks real ID grammar before generation, and handles proven pre-hardware failures without fabricating a missing hardware owner. Unknown/partial ownership still quarantines. The26-file service/recovery package explicitly carries the repaired modules. All36 stand schedules remain preserved; no scientific retry, window reset or source regeneration has occurred. Replacement native qualification and an explicit retained-bank continuation boundary precede any new stand action.

Remaining sequence: complete the active first retained-bank verification; qualify, admit EXT008–010 and collect all180 settings under the unchanged deadline. Preserve/validate the results, verify restoration and complete the independent scoped Stage17 exit. Stop on the first failure without automatic retry. Stage18 requirements review follows scoped exit; Stage18 execution remains deferred.

**Historical stopped-family checkpoint:** **Current EXT007 checkpoint (2026-11-18,18:34Moscow): Q16c STOPPED after86 completed captures; restoration VERIFIED.** The87th capture (ordinal86, FAR/L1/capacity65536/L075) failed its mandatory observation gate before warmup: neither phase released and zero events attempted. All86completed captures and the failed capture evidence are archived/released (87sets,8artifacts each). Independent scientific validity remains NOT_ASSESSED; analysis did not start. Native workers are reaped, process group gone, exact three-CPU MSR recovery and CPU/maintenance restoration verified; owned services are stopped. No retry or new window occurred. Q16a708/Q16b120 remain preserved. Previous ETA withdrawn; original D282 deadline unchanged. [Failure and actual preserved progress](docs/evidence/stage17/Q16C-D285-NATIVE-STOP-20261118-01/REPORT.md). EXT007/Stage17 remain incomplete; Stage18 prohibited.

**Historical handoff checkpoint:** **Current EXT007 checkpoint (2026-11-17,02:03Moscow): Q16b descriptive handoff VERIFIED.** The bounded read-only stand job exited0 after original signed-lifecycle/custody admission and exact recomposition from all120 reports. Both source histories, all708 Q16a reports and failed separate zero-loss gates remain preserved; no raw validation, measurement or qualification was repeated. [Handoff, exact planning basis and evidence](docs/evidence/stage17/Q16B-HANDOFF-20261117-01/REPORT.md). Q16c has not started: its count/duration and scientific claim need a prospective owner decision. [D270](docs/decisions/0270-q16c-descriptive-screen-proposal.md) proposes a180-setting descriptive screen within one24-hour window, explicitly without D036's formal probability claim; it is PROPOSED, not approved. Further Q16c execution, calibration freeze and EXT007/Stage17 exit remain; Stage18 remains prohibited.

**Historical Q16b data completion (2026-11-17,00:50Moscow): collection, validation and descriptive composition COMPLETE.** All103 new captures passed independent raw validation; with the17 retained originals, all120 reports are VALID across60 settings (2 repetitions each), with0 invalid/missing reports. Supervisor/analysis exited0 and workers are reaped; hardware/CPU/maintenance restoration is verified. Exact descriptive min_mu_ref=1670571/1 records/s; every cell/global minimum and all120 report hashes were independently checked. Separate zero-loss gates are FAIL (20 measurement runs and34 warmups contain valid FULL outcomes); all data is retained, with no rerun or59-run guarantee. All708 Q16a reports remain preserved. [Frozen final reports, exact hashes, restoration and remaining gates](docs/evidence/stage17/Q16B-D268-COMPLETE-20261117-01/REPORT.md). Formal downstream handoff, Q16c, calibration freeze and EXT007/Stage17 exit remain; Stage18 remains prohibited.

**Historical D268 startup checkpoint (2026-11-16,13:10UTC): Q16b continuation RUNNING on the stand.** Actual qualified worker PID253556/hash5497678d is verified under UID1000 in the reserved partition; root supervisor PID252643 owns the single attempt, cleanup and automatic validation. Final signed owner/resource admission passed. Only103 remaining captures are collecting; all17 original VALID/custodied Q16b captures and all708 Q16a reports are preserved, with no repeated qualification or completed measurement. New plan1ccafeba changes only the unused family watchdog to57600seconds within the original65040 ceiling; every capture/seed/scientific/per-capture/storage field is unchanged. At startup0/103 new custody receipts are complete and no failure is recorded. The original absolute deadline remains17November09:41:23UTC (12:41Moscow); no new window or retry. Estimate11–15hours for collection/archive/validation/restoration after launch. [Exact startup, plan, reviewed operators and remaining steps](docs/evidence/stage17/D268-COLLECTION-20261116-01/REPORT.md). EXT007/Stage17 remain incomplete; Stage18 remains prohibited.

**Historical D265 admission stop (2026-11-16): STOPPED before new Q16b collection; restoration verified.** All 17 original Q16b captures are VALID with complete custody; all 708 Q16a reports and fresh near/far clocks and Q15-R/W remain preserved. The first input-admission check rejected elapsed-time diagnostics because it used the scientific integer-only JSON parser. Zero of the 103 new captures started. The waiting supervisor was stopped under the user's failure-stop rule; workers are reaped and CPU/maintenance restoration passed. [D265](docs/decisions/0265-d260-software-diagnostic-reader.md) corrects the exact hash-bound diagnostic locally, with regression tests; the fix is not deployed and no retry has started. [Failure and preserved-progress report](docs/evidence/stage17/D265-DIAGNOSTIC-ADMISSION-20261116-01/REPORT.md). The original window ends17 November09:41:23UTC (12:41 Moscow); reserved-budget latest collection start is16 November13:55:23UTC (16:55 Moscow). EXT007/Stage17 remain incomplete; Stage18 remains prohibited.

**Historical D260 qualification checkpoint (2026-11-16): retained prefix17/17 VALID and custody COMPLETE; fresh qualification PASS.** Near/far clocks and Q15-R/W all passed for actual clean release07a93fb (worker5497678d); Q15-W verified restoration. The supervisor awaits a separately admitted103-capture collection. The approved absolute window began09:41:23UTC and ends09:41:23UTC on17 November (12:41 Moscow). All708 Q16a reports and all17 original Q16b reports remain preserved; no completed measurement was repeated. [D262 custody evidence](docs/evidence/stage17/D262-PREFIX-CUSTODY-20261116-01/REPORT.md) and [D264 execution/budget decision](docs/decisions/0264-d260-suffix-execution-budgets.md) record the completed gates and remaining signed source/namespace admission. EXT007/Stage17 remain incomplete; Stage18 remains prohibited.

**Historical qualification package check (2026-11-16):** all eight generated-code gates passed; extracted-bundle verification exposed a missing executable mode on the new v34 preflight entry point. Its mode is corrected to match v33. A fresh clean package and complete bundle verification are required before deployment or qualification. No new measurement or 24-hour window has started.

**Historical retained Q16b validation checkpoint (2026-11-16,08:45 UTC):17/17 VALID.** [D261](docs/decisions/0261-plan-sized-formal-control-reader.md) repaired the bounded control reader while preserving all scientific checks. The supervisor exited0 with its workers reaped; independent raw reconstruction/validation and final unchanged-ledger replay took33m33s. Original17 captures and all708 completed Q16a reports remain preserved. Capture16's final custody handoff is pending. [D263](docs/decisions/0263-d260-fresh-qualification-policy.md) prepares a separately source-bound qualification policy for the103-capture continuation; software checks pass, but no new qualification or measurement has started. D260's new24-hour experimental window remains unstarted. [Full retained reports and repair evidence](docs/evidence/stage17/D261-CONTROL-READER-20261116-01/REPORT.md). EXT007/Stage17 remain incomplete; Stage18 remains prohibited.

**Previous Q16b checkpoint (2026-11-16): stopped at the raw-validation reader gate.**
All17 retained native-complete captures passed original signed-plan/physical-archive
inspection. Capture16's control archive is PUBLISHED, its original remains, and
its final custody handoff is still incomplete. Independent raw validation stopped
at07:33 UTC on the existing reader's256MiB cumulative packed-page ceiling; the
signed plan requires approximately456–457MiB per capture. This is an unsupported
reader capacity, with scientific validity unresolved and zero completed independent
capture reports. The coordinator reaped its children; collection and validation
both have MainPID0 and empty control groups. Original failure/data/ledger and all
708 completed Q16a reports remain preserved. No measurements, qualification,
custody mutation or scientific-validation retry occurred.

The owner approved [D260's exact103-capture continuation and one new24-hour
window](docs/STAGE17_EXT007_Q16B_CONTINUATION_V1_DECISION.md). That window has not
started. Its versioned declaration and cold native parser are prepared; execution
routing, clean release qualification and all17 prefix validity/custody gates remain
required. The next step is a bounded reader correction, with stopped raw validation
resumed only on further instruction under the failure-stop rule. See the
[recovery report](docs/evidence/stage17/Q16B-PREFIX-RECOVERY-20261116-01/REPORT.md).
EXT007 and Stage17 remain incomplete; Stage18 remains prohibited.

**Previous supervision checkpoint:16/120 archived captures;17 checkpoints retained.** [D258](docs/decisions/0258-stage17-procfs-exit-race.md) repairs the reproduced supervisor process-exit race and adds bounded failure tracebacks. The fix is installed separately on the stand;14 targeted tests and22 supervision regressions passed there. Native identity, genuine worker-loss, signature, cleanup and deadline gates remain enforced. The old operator, all data, original qualification and Q16a708 remain unchanged. No experiment was restarted or repeated. Hardware/CPU/maintenance restoration is verified. EXT007/Stage17 remain incomplete.

**Historical Q16b collection checkpoint (2026-11-15, 10:35 UTC): running at that time; stopped for D252 at 12:50 UTC.** The single formal attempt started at 10:33:56 UTC. Native worker PID 197428 is alive under UID 1000 in the reserved cgroup; its actual memfd executable SHA256 matches qualified release `42f2ebb`. The approved plan is unchanged: 3,540 captures (60 cells × 59), each with 5-second warmup and 1-second measurement. Namespace registration, owner signing and verified isolation are complete; detached supervisor PID 196134 owns cleanup and restoration. No failure or completion receipt exists; scientific validity is NOT_ASSESSED. Completed clocks/Q15 and all 708 validated Q16a reports remain preserved without reruns. [Startup proof and plan](docs/evidence/stage17/Q16B-ADMISSION-20261115-01/REPORT.txt). Next: finish collection and archival, independently validate Q16b, then Q16c, calibration freeze and EXT007/Stage17 exit. Stop at the first new experimental failure; no automatic retry.

**Historical Q16b source-admission correction (2026-11-15):** [D251](docs/decisions/0251-formal-administration-verified-imports.md) closes a cached-module substitution gap found in review before any new authority or measurement. The separately versioned v2 loader compiles verified bytes and checks its admitted reentry. The original v1 packet and actual read-only qualification/input check remain preserved; the exact Q16b plan and measured release remain unchanged. Namespace auditing and supervised launch preparation continue.

**Historical Q16b admission work (2026-11-15):** [D250](docs/decisions/0250-q16b-administrative-admission.md) supplies the separately bound CLI20/controller27 route for the exact stored plan. Focused tests pass; regressions, historical namespace audit/registration and Q16b-specific isolation/supervision preparation are in progress. No new Q16b collection, qualification or Q16a raw validation has run.

**Historical Q16b preparation checkpoint (2026-11-15): Q16a downstream handoff COMPLETE; Q16b cold plan VERIFIED and stored on the stand.** Owner-approved [D248](docs/decisions/0248-q16b-prospective-duration-freeze.md) fixes 1-second measurement, 5-second warmup and 59 repetitions/cell (3,540 captures). The live [D247](docs/decisions/0247-completed-q16a-downstream-handoff.md) job completed at 08:18 UTC, exit0, with the child reaped. All 60 actual native layouts and the full plan passed verification; [D249](docs/decisions/0249-q16b-cold-plan-resource-boundaries.md) records finite resource bounds and remaining admission gates. Plan SHA256 `ba4f0eb1371d3a4dfb0945f9177c98993a08bd6c7ebcf188b4ab40cf5ac2f702`. Q16b is not running: namespace registration, explicit administrative wiring, signed phase admission and Q16b-specific isolation remain required. No completed experiment or raw validation was repeated. [Report](docs/evidence/stage17/Q16B-PREPARATION-20261115-01/REPORT.txt). EXT007 and Stage17 remain incomplete.


**Historical EXT007 checkpoint (2026-11-15): 708-report authenticated Q16a composition VERIFIED; downstream calibration/admission pending.** The original attempt stopped on 2026-11-05 at 03:44:12 UTC after 177 native-complete captures. Capture ordinal 177 failed before warmup when five CPU-isolation reads returned ENODEV; all 178 capture evidence sets remain archived. The [failure investigation](docs/evidence/stage17/FORMAL-Q16A-V23-FAILURE-20261108-01/FAILURE-REPORT.txt) links the retained observations and update/reload timeline. All 177 preserved captures and all 531 continuation captures have passed independent validation. Their authenticated composition is verified; downstream calibration and operational admission remain incomplete.

The owner instructed **“continue from the broken one”** after the bounded reuse proposal. The versioned 531-capture continuation for contexts 3–11 completed collection and archival after prefix validation, isolation repair and qualification. Contexts 0–2 and the original failed attempt remain preserved. Any new Q15/Q16 failure stops dependent work without another automatic retry. Stage 17 and EXT007 remain incomplete.

**Actual composition checkpoint (2026-11-15, 07:03 UTC):** The bounded stand job completed with exit0 and its child reaped. Actual signed suffix/finalization, original prefix/compatibility and native geometry checks passed. Composition contains **708 VALID, 0 INVALID, 0 MISSING** reports, preserving both histories and all original run identities. All six contexts derive **d2=2 cache lines, 16 producer/consumer slots**. Independent arithmetic recomputation matched the saved result. Separate measurement/warmup zero-loss gates are FAIL, with125/352 valid FULL-bearing runs respectively; all outcomes are retained. No capture, raw validation or qualification was repeated. [Completed composition and geometry proof](docs/evidence/stage17/Q16A-COMPOSITION-ACTUAL-20261115-01/REPORT.txt). Formal downstream handoff/admission, Q16b/Q16c and EXT007 remain incomplete.

**Validation completion checkpoint (2026-11-15):** All **531/531** suffix reports independently passed raw/execution validation. The last report finished at **17:30 UTC on Nov14**. The anticipated ledger-representation comparison produced the preserved original exit1; the separate metadata finalizer successfully published the suffix manifest at **17:57:32 UTC (20:57 Moscow)** without repeating raw decode. The ledger remained unchanged, all original analysis children were reaped, and both processes have exited. A fresh report-hash check and D245 finalization guard passed. The original **177/177** validated reports remain preserved. [Completed validation/finalization evidence](docs/evidence/stage17/Q16A-SUFFIX-VALIDATED-20261115-01/REPORT.txt). Actual authenticated composition, geometry provenance and EXT007 admission remain pending.

**Historical composition implementation checkpoint (2026-11-13):** The running analysis has independently validated **4/531** suffix reports at the latest retained check, **08:31 UTC**, with no recorded error. [D245](docs/decisions/0245-q16a-composition-evidence-boundary.md) implements separate two-source mathematics and finished-suffix evidence admission; targeted and regression tests pass. Actual suffix admission/composition still requires the final analysis evidence. Review also found the active operator's final ledger comparison uses incompatible file-binding/summary shapes. A narrowly bounded metadata finalizer started at **08:54:51 UTC**, PID **162249**, and is waiting for the original terminal receipt at 30-minute intervals. It can finish only from all 531 retained reports, without repeating raw decode, and preserves the original process/error receipt with a separate exact correction record. Its UID1000/2 GiB bounds and the original analysis were verified active at 08:56 UTC. No new collection, prefix validation or qualification is authorized. [Implementation and verification](docs/evidence/stage17/Q16A-COMPOSITION-PREP-20261113-01/REPORT.txt).

**Historical offline validation checkpoint (2026-11-13, 07:57 UTC):** Original signed-lifecycle preparation passed at **07:53 UTC**, including exact restoration/prestate and cleanup checks; the supervisor's historical reporting error is preserved. [D244](docs/decisions/0244-retained-q16a-suffix-validation.md) records the bounded offline implementation. The independent **531-capture suffix validation supervisor started at 07:54:17 UTC**, PID **161505**, after memory/disk admission. Four workers use the existing raw validator and D241 reader; aggregate scratch proof is 103.8 GB within 256 GiB. The running coordinator independently passed signed-lifecycle validation and is checking archive metadata; no capture report is complete yet. No startup error is recorded. No collection, prefix validation or qualification is repeated. [Analysis preparation and startup evidence](docs/evidence/stage17/Q16A-SUFFIX-ANALYSIS-20261113-01/REPORT.txt). Authenticated 177+531 composition and EXT007 admission remain pending.

**Collection checkpoint (2026-11-13, 07:41 UTC):** All **531/531** continuation captures have native-complete checkpoints and archive-custody receipts with no archive failure; the original **177/177** independently validated captures remain preserved. The qualified executor completed at **00:36:47 UTC** with exit 0, workers reaped, no quarantine and matching hardware-restoration readbacks. CPU-isolation and maintenance restoration are verified. The external supervisor nevertheless records `success=false`: its reporting code expects `requested_hex`, while the qualified completion receipt uses `expected_hex`. The error is reproduced and original evidence is preserved. This collection is complete; raw validation and formal Q16a admission remain pending. [Completion and diagnosis](docs/evidence/stage17/Q16A-CONTINUATION-COLLECTED-20261113-01/REPORT.txt). No repeat collection or Stage18 authority.

**Historical continuation recovery checkpoint (2026-11-08):** [D240](docs/decisions/0240-stage17-q16a-complete-context-continuation.md) records one incident-bound 531-capture suffix, with unchanged numeric seeds, scientific controls and limits. The managed-isolation cold test passed across an actual systemd reload at 12:35:21 UTC; all five control-file identities and CPU exclusions survived, then exact CPU and apt-timer restoration passed. [Original cold evidence](docs/evidence/stage17/Q16A-CONTINUATION-D240-20261108-01/inventory.json) is retained. The declaration, native admission, prefix/compatibility gate and targeted verification are implemented. Offline prefix analysis was launched at 12:51:48 UTC only after full original release/signature/journal preparation passed; accepted reuse still requires all 177 reports and the supervisor completion receipt. The earlier offline startup omitted release transport arguments and stopped before raw parsing; its evidence is preserved. That earlier checkpoint is superseded by the completed prefix validation, E25 qualification and D243 launch below.

**Historical continuation launch checkpoint (2026-11-09, 10:43 UTC):** The **177/177** preserved captures, both clock pairs and Q15-R/W remain accepted on measured release `42f2ebb`. D242 administrative recovery completed; E25 journal **000009** is ready for phase authorization. The exact **531-capture continuation is registered and signed**. Owner-approved [D243](docs/decisions/0243-stage17-prelaunch-admission-allowance-proposal.md) isolation preparation passed at 10:21 UTC and full prelaunch admission passed at 10:26 UTC. The single detached supervisor started at **10:31:39 UTC**, PID **123370**. The formal attempt began at **10:41:38 UTC**; native Q16a worker **123944** was verified alive under UID1000 at 10:43 UTC. No failure or completion receipt exists at this checkpoint. Only the remaining 531 captures are authorized; the first new failure stops the run without automatic retry. No completed experiment or prefix validation was repeated. Reconciled FULL in 59 original captures remains retained and fails the separate zero-loss gate. [Current launch evidence](docs/evidence/stage17/D243-EXECUTION-20261109-01/REPORT.txt) and the earlier [prelaunch/restoration evidence](docs/evidence/stage17/Q16A-CONTINUATION-E25-20261109-01/prelaunch-inventory.json) are retained. EXT007 and Stage17 remain incomplete.

**Historical EXT007 checkpoint (2026-11-03, 21:53:24 UTC): Steps 1–5 COMPLETE;
Step 6 IN PROGRESS.** Clean release `dd981b4fdcf953386d4a7514fec381ff9be6e359`
completed E23 qualification: both clock pairs and Q15-R/W passed, hardware
restoration and owned-worker cleanup passed, and EXT001–006 are admitted at
journal 000009 (six resolutions, three transitions). The signed Q16a family
is now collecting. At the retained first-capture checkpoint, **1 of 708 captures
is fully archived**: native completion/publication passed and all nine
artifacts have durable `ARCHIVED_AND_RELEASED` custody. Scientific validity is
**NOT_ASSESSED**; this count does not mean independently accepted calibration.
See [the exact first-capture receipt, ledger and fresh qualification snapshot](docs/evidence/stage17/FORMAL-Q16A-V23-FIRST-CAPTURE-20261103-01/README.md).

The fixed prospective plan SHA256 is
`a9bef1239ea03d3871e40a0c52a0a3375d1eac7512d299443dd18405e89572f7`:
708 captures (59 per context), 5 s warmup, 1 s measurement and minimum 100,000
observations per series. D234 validated all 36 diagnostic captures and selected
that duration; diagnostic data contributes zero formal runs. Raw evidence stays
on the stand under D233. Q16a completion, independent validation and family
admission, Q16b/Q16c, calibration freeze and EXT007 admission remain pending.
**Stage 17 remains incomplete.** On any Q15/Q16 failure, stop dependent work,
preserve evidence, reap owned workers and restore hardware/owned isolation;
report without an automatic repair/retry cycle.

Historical E22 release `c962fd757f0b215088e6a91e760af0616ab9636b` completed
qualification but rejected the bundle-relative archive-profile locator before
formal request publication/signature/native execution. Its registered family
remains empty; the original plan SHA256 is
`59898ca78f6b79c14e845859052027241c54298c9f65dcb1042b05b18be6af2e`.
Cgroup restoration passed at 20:36:08 UTC. The locator correction subsequently
passed integration and the stand read-only diagnostic, then received the fresh
E23 qualification above. No scientific method, count or threshold changed.
[The original E22 failure and public release receipt remain preserved](docs/evidence/stage17/FORMAL-Q16A-V22-PREPARATION-FAILURE-20261103-01/README.md).

Historical `d45258f` evidence is preserved: full package verification and the
nine-artifact stand archive fixture passed (18.655 s); v21 EXT001/002/003/006
reached journal 000006 and both clock pairs passed. Q15-R preparation failed on
missing controller26 legacy callbacks before request/signature/worker creation;
Q15-W did not start and restoration passed at 19:44:55 UTC. Those clock passes
remain bound to `d45258f`. The superseded serial D234 reader was stopped with
SIGINT after full success at 19:37:29 UTC; its exit -2 record remains retained.
See [the historical reports and inventory](docs/evidence/stage17/DISCOVERY-D234-COMPLETE-FORMAL-V21-20261103-01/README.md).

Protocol version: **`2.0.0-pre.3`** (with immutable predecessors
`2.0.0-pre.1` and `2.0.0-pre.2`). Status values are `COMPLETE`, `BLOCKED`, `PENDING`, and
`PROHIBITED`. The phases are dependency ordered; a later phase may be explored
only where it cannot force an unresolved earlier choice. Stage B and Stage C
are deferred future work outside this plan and require separate
authorization/amendment.

## Phase 1 — Protocol import and traceability

- **Objective:** Freeze an exact authoritative snapshot and map normative requirements to future owners and gates.
- **Inputs and prerequisite decisions:** Paper repository at the supplied sibling path; actual version and declared hashes established from repository evidence.
- **Files/components:** immutable versioned `protocol/` snapshots and manifests, root governance/status/readme, all `docs/` planning records.
- **Tests:** Source/import size and SHA-256 equality; declared-hash verification; JSON/schema validation; link/version/scope/file audits.
- **Acceptance criteria:** Every required artifact is byte-identical and listed; all requested documents exist; all normative areas have owner/validator; no production code, result, or invented platform value exists.
- **Explicitly excluded:** Benchmark, queues, controls, runner, analysis pipeline, calibration, pilot, confirmation.
- **Rollback or failure behavior:** A declared-hash mismatch or normative contradiction stops bootstrap; do not repair imported bytes. Remove no source evidence; replace a bad import only from verified source and record a new timestamp/manifest.
- **Status:** `COMPLETE_REVERIFIED`; Q11 preserved the original 18-artifact
  pre.1 snapshot and added the authorized 18-artifact pre.2 snapshot. D-116
  added the accepted 18-artifact pre.3 amendment while preserving both
  predecessors. The pinned jsonschema 4.26.0 check verifies all 54
  sizes/hashes, three exact inventories, twelve authoritative hashes, and all
  21 imported Draft 2020-12 schemas.

## Phase 2 — Implementation-decision freeze

- **Objective:** Resolve the smallest engineering decisions needed to finalize production architecture without selecting pilot outputs.
- **Inputs and prerequisite decisions:** Phase 1; queue provenance/license investigation; candidate language/atomic feasibility; storage/validator/sealing/platform capability evidence.
- **Files/components:** ADR-0001 through ADR-0021 for accepted architecture, software, queue/process/atomic/integrity/correctness, platform/custody, and no-license boundaries; synchronized architecture, flow, status, risks, tests, traceability, and decision register.
- **Tests:** License/provenance review; architectural scenario tests for early failure, immutable raw correction, sealing, and unavailable platform control; atomic/sanitizer/tool support matrix.
- **Acceptance criteria:** Every pre-architecture row in `docs/IMPLEMENTATION_DECISIONS.md` has an accepted evidence-backed ADR; no scientific behavior changed; contradictions have amendments, not workarounds.
- **Explicitly excluded:** Production source, concrete physical raw encoding, platform numerical values, pilot/confirmatory decisions.
- **Rollback or failure behavior:** Reject or supersede an unsupported ADR before code depends on it. If no eligible artifact/platform architecture exists, record `BLOCKED_BEFORE_IMPLEMENTATION` and stop.
- **Status:** `COMPLETE`. Q1-Q3 are recorded in ADR-0007 through ADR-0020. The owner's Q4 answer, no license grant, is recorded as D-028/ADR-0021; no `LICENSE` file or SPDX grant was added.

## Phase 3 — Build and CI foundation

- **Objective:** Create reproducible build, dependency, formatting/lint, test, sanitizer, schema, and clean-room entry points for the selected stack.
- **Inputs and prerequisite decisions:** Accepted Phase 2 language, build, dependencies, target support, and licensing ADRs.
- **Files/components:** Minimal build manifests, dependency records, CI workflows, test skeleton, command documentation; no benchmark behavior yet.
- **Tests:** Clean configure/build, empty/minimal test invocation, pinned Draft 2020-12 validator, lint/format, sanitizer capability probes, dependency/license scan, clean-environment reproduction.
- **Acceptance criteria:** Documented commands work from a clean environment; versions and hashes are captured; failures are nonzero and artifacts retained; no platform-specific constant is embedded.
- **Explicitly excluded:** Queue and measurement implementations, performance tests, pilot.
- **Rollback or failure behavior:** Keep previous accepted tool record; supersede build ADR/tool versions rather than silently drifting; block Phase 4 if clean reproduction fails.
- **Status:** `COMPLETE`. ADR-0022 and `config/dependencies.json` constrain the tool/dependency matrix. Clean GCC/libstdc++ and Clang/libc++ smoke builds/tests, both ASan/UBSan and TSan matrices, format/static checks, protocol/schema/document/dependency/CI checks, release-flag policy, metadata inspection, and package generation passed locally. LeakSanitizer is explicitly disabled under the managed ptrace boundary; external self-hosted CI execution and runner provisioning remain platform evidence, not a Phase 4 blocker. No benchmark behavior was added. The exact next safe phase is Phase 4.

## Phase 4 — Protocol/configuration model

- **Objective:** Implement versioned protocol record types, Draft schema validation, checked identities/arithmetic, and cross-record semantic validation framework.
- **Inputs and prerequisite decisions:** Phase 3; storage/identity architecture; canonical serialization policy; compatibility rule.
- **Files/components:** Protocol/config model, schema loader, semantic-validator rule registry, typed lifecycle/status/identity records, test fixtures.
- **Tests:** Positive/negative tests for all seven schemas; `1.x` rejection; arithmetic, referenced-hash, namespace, chronology, factorial, and lifecycle semantic fixtures.
- **Acceptance criteria:** Every imported schema has conformance coverage; semantic-invalid/schema-valid cases reject; validators never repair data; rule failures identify requirement IDs.
- **Explicitly excluded:** Queue operations, platform mutation, raw physical codec, experiment execution.
- **Rollback or failure behavior:** Preserve rejected fixtures and rule evidence; a schema/spec conflict stops implementation and requests amendment.
- **Status:** `COMPLETE`. ADR-0023 records the no-new-dependency typed-model
  boundary. All seven imported schemas have Draft 2020-12 positive/negative
  coverage; C++ types/loaders cover every stable Stage A record family;
  record-local semantic rules, immutable configuration, exact-rate handling,
  stable error paths/categories, `JCS-I64-v1` cross-language fixtures,
  round-trip tests, and sanitizer/static checks pass. Phase 12 now implements
  run-level cross-record checks; Phase 14 retains block/access chronology. Q10
  and Q11 imported D-031 as `2.0.0-pre.2` without changing the immutable
  predecessor.

## Phase 5 — Queue provenance and correctness

- **Objective:** Independently implement the exact ring and linked-plus-recycler packages behind the accepted non-distorting binding and prove their stated semantics.
- **Inputs and prerequisite decisions:** Phase 4; ADR-0013 independent provenance/mode; ADR-0021 no-license posture; exact atomic width/alignment/memory-order/layout decisions under ADR-0014.
- **Files/components:** Queue package sources, static adapters, provenance/refinement records, abstract FIFO/reference tests; no workload driver.
- **Tests:** FIFO/boundary/wrap/reuse; linearization/refinement histories; delayed-worker progress; node ownership/recycler stress; lock-free atomic evidence; ASan/UBSan/TSan where compatible; generated queue-boundary inspection.
- **Acceptance criteria:** Zero unresolved correctness/sanitizer findings; fixed-arena full refinement accepted; required atomics lock-free; no fallback allocation or silent source deviation.
- **Explicitly excluded:** Prefetch-effect measurement, arrivals, timing, pilot.
- **Rollback or failure behavior:** Retain failing artifact/test record; fix or supersede implementation under same proven semantics. A semantic change requires amendment.
- **Status:** `COMPLETE`. ADR-0024, two
  source-hashed independent provenance records, direct adapters, exact
  release/acquire mappings, fixed-arena refinement, lock-free/layout probes,
  FIFO/model/phase-suspension/property/stress tests, and the dual-toolchain
  sanitizer matrix pass. GNU Binutils 2.46 and LLVM 22.1.6 objdump pass four
  release operation bodies and both reject the call mutant; both views were
  reviewed and their hashes are bound into queue provenance. No queue
  performance was observed.

## Phase 6 — Record and working-set construction

- **Objective:** Build immutable one-line event records, persistent arenas, linked node cycle, footprint accounting, and address-pattern evidence.
- **Inputs and prerequisite decisions:** Phases 4–5; line-size/platform facts; RNG/permutation/mixing/checksum candidates for correctness fixtures.
- **Files/components:** Record/arena builders, footprint calculator, permutation/address report, content/index/delta checksum integration.
- **Tests:** Alignment/layout, immutability, persistent identity, exact cycle, bijection/golden order, distinct line/page, stride/modal/period thresholds, paired checksums, corruption/write detection, generated record-load/mix checks.
- **Acceptance criteria:** Both packages use identical event arena/order; linked gates are reproducible; no measured-path allocation/permutation; exact footprint method is documented.
- **Explicitly excluded:** Platform capacity selection from uncollected evidence, performance claims, Stage C mutable records.
- **Rollback or failure behavior:** Pre-freeze seed failure advances only under the frozen treatment-blind stream; post-freeze mismatch invalidates affected run. Never reseed from treatment outcome.
- **Status:** `COMPLETE`. Q5 and ADR-0025 through ADR-0028 freeze the
  deterministic suite, permutation/payload domains, mixer/integrity grammars,
  records, and package representation. The event arena, node-order plan,
  footprint selector, exact five static packages, no-allocation hook,
  known-answer/property/corruption tests, and dual-disassembler workload audit
  pass. Concrete seeds, cache/page facts, capacities, platform prefetch
  encoding, and calibrated `d2` remain later evidence and were not invented.

## Phase 7 — Schedule generation

- **Objective:** Generate reproducible open-loop schedules and namespace/seed records independently of completion.
- **Inputs and prerequisite decisions:** Phase 4; RNG/version/master derivation, permutation, time unit, deadline encoding, overflow behavior.
- **Files/components:** Namespace derivation, schedule generator/codec/envelope, exact rational-rate handling, immutable storage seam.
- **Tests:** Golden cross-build streams; decode round-trip; nondecreasing deadlines; exact count; half-open horizon; overflow rejection; completion independence; disjoint namespaces; matched-treatment sharing.
- **Acceptance criteria:** All semantic schedule rules pass; no implementation-defined RNG behavior; schedule generation is absent from timed path.
- **Explicitly excluded:** Concrete confirmatory rates/horizons/seeds and any tuning from outcomes.
- **Rollback or failure behavior:** Algorithm/version change creates new records and invalidates dependent schedules; never silently regenerate a frozen schedule.
- **Status:** `COMPLETE`. The offline Python 3.14 generator, external u64be
  artifact, imported-schema envelope, implementation-owned derivation record,
  C++ immutable decoder, namespace/common-family validator, append-only
  publication, exact goldens, corruption/boundary/overflow tests, and full
  compiler/sanitizer matrices pass. No queue outcome, clock, or performance
  observation enters the implementation.

## Phase 8 — Timing

- **Objective:** Implement exact producer/consumer timestamp boundaries and an accepted platform clock mapping without altering queue order.
- **Inputs and prerequisite decisions:** Phases 5 and 7; target clock, integer conversion, serialization, overhead policy, acceptance limits.
- **Files/components:** Tick reader/converter, boundary instrumentation, clock acceptance/calibration records, generated-code checks.
- **Tests:** Monotonicity, skew/drift/resolution/read cost, conversion goldens, boundary ordering, regression/negative correction faults, disassembly for compiler motion and synchronization effects.
- **Acceptance criteria:** Every fixed logical boundary is representable exactly; clock passes on explicitly selected cores; raw values are retained without overhead correction; queue order is unchanged.
- **Explicitly excluded:** Performance comparison and pilot until the full measurement system passes.
- **Rollback or failure behavior:** Clock failure makes platform/build ineligible or run invalid as appropriate; no substitute source without new ADR/evidence.
- **Status:** `COMPLETE_SOFTWARE`; Q7 accepted D-009 and ADR-0030. The
  `cpu_prefetch_timing` library now implements checked raw-nanosecond and exact
  relative-picosecond reads, every fixed producer/consumer boundary, offline
  exact interval equations, fail-closed static/per-core/bidirectional
  qualification evaluators, uncorrected overhead diagnostics, and dual-tool
  generated-code rules/mutants for all five packages. Fake-clock, real-clock
  engineering-smoke, cross-thread, failure, overflow, equation, sanitizer, and
  release assembly checks pass locally. No worker CPU pair is inferred; the
  exact 10-million-read, traced vDSO, three-window bidirectional selected-pair,
  affinity/source, and before-block evidence remains an open Stage 9
  operational/Phase 16 platform gate. Stage 9 software preserves that blocker,
  and Stage 10 subsequently completed without using it as experimental
  evidence. Measurement remains prohibited.

## Phase 9 — Platform control

- **Objective:** Implement least-privilege affinity, actual-CPU, NUMA/first-touch/residency, requested/verified HW-PF, relax, environment, and topology evidence.
- **Inputs and prerequisite decisions:** Target OS/architecture/platform inventory; named privilege authority; documented APIs/manuals; clock from Phase 8.
- **Files/components:** Platform inventory provider, control/readback/probe interfaces, placement verifier, environmental recorder, failure-safe restoration path.
- **Tests:** Capability and permission negatives; near/far topology; before/during/after residency; migration faults; readback/probe mismatch; relax generated code; restoration after failure.
- **Acceptance criteria:** Required controls are both requested and independently verified; no generic “disabled/local” claim; loss of verification stops the run; privileges are scoped/audited.
- **Explicitly excluded:** Invented commands/values and confirmatory state changes before authorization.
- **Rollback or failure behavior:** Restore authorized default safely, retain audit/failure evidence, and mark platform ineligible if mandatory control cannot be proved.
- **Status:** `COMPLETE_SOFTWARE_PLATFORM_GATE_OPEN`. `cpu_prefetch_platform`
  implements read-only Linux CPU/core/package/NUMA/cache/PCI/environment
  inventory, capability states, exact Stage A near/far and producer-home/
  worker-local/base-page validation, dry-run, injected external actuation,
  independently identified fresh readback, reverse restoration, canonical rich
  evidence, and exact imported-platform-schema emission. Topology, sibling,
  NUMA/policy, unsupported/authority, partial apply, disagreement, stale state,
  restoration, manifest, safe-host, sanitizer, format, static, schema/import,
  and package checks pass locally. No host state was changed. The exact stand
  actuator/authority/whitelist, selected pair and thread/address readback,
  before/during/after residency, vendor HW-prefetch mapping and probes,
  successful restoration exercise, full clock qualification, and processor
  relax/prefetch instruction mappings remain mandatory before measurement and
  by Phase 16. Phase 10 used only fake/dry-run platform inputs and passed its
  software gate; measurement remains prohibited.

## Phase 10 — Run state machine

- **Objective:** Integrate specialized workers with lifecycle, warm-up/drain/reset/barriers, one-attempt workload, polling, termination, and honest partial-failure recording.
- **Inputs and prerequisite decisions:** Phases 5–9; process/thread model; warm-up/recovery records may remain symbolic for synthetic fixtures.
- **Files/components:** Controller, prepared run image, worker specializations, phase state machine, failure recorder, counts/integrity hooks.
- **Tests:** Every lifecycle transition; delayed/suspended workers; exact reset origin; no remap/retouch; no sleep/yield/backoff; release/acquire termination; backlog order; one attempt; early/partial failure without fabricated artifacts.
- **Acceptance criteria:** Hot path obeys allowlist; lifecycle evidence is complete; warm-up cannot leak; drain/count rules hold; generated code has no dynamic treatment dispatch.
- **Explicitly excluded:** Real pilot/confirmation and offline analysis.
- **Rollback or failure behavior:** Seal actual partial artifacts and failure; never resume the same run identity or synthesize missing output.
- **Status:** `COMPLETE_LOCAL`; `cpu_prefetch_lifecycle` implements the exact
  imported-enum projection, append-only transition metadata/consequences,
  deterministic preparation/warm-up/reset evidence, one-origin start barrier,
  one-attempt producer, polling consumer, dedicated u32 release/acquire
  termination, drain/watchdog/failure, no-retry outcomes, and recovery records.
  Twenty-four focused tests plus full regression/static/sanitizer checks pass.
  Fake queue/clock/platform evidence is software-only. Stage 11 now supplies
  the preallocated observation sinks; concrete reset/package bindings, platform relax,
  watchdog values, stand probes, and measured-release codegen remain later
  pre-pilot gates and do not authorize a run.

## Phase 11 — Raw storage and integrity

- **Objective:** Implement the frozen physical format, preallocated private buffers, immutable artifacts/envelopes, checksums, compression/copy policy, and capacity proof.
- **Inputs and prerequisite decisions:** Phase 10; physical format/row sizes/alignment/endianness/time unit; checksum/serialization/compression/copy decisions; horizon bounds.
- **Files/components:** Producer/consumer codecs and buffers, external artifact store, integrity reports, sealing and decode interfaces.
- **Tests:** Codec round-trip/cross-decoder; exact row count; `run_id`; overflow; no hot I/O/allocation; corruption/truncation/reorder; known checksums; pre/post content; capacity/disk exhaustion; immutable correction behavior.
- **Acceptance criteria:** Longest planned horizon fits without overflow/I/O; decoded rows conform logically; raw sources cannot be overwritten; compression is lossless/post-run only.
- **Explicitly excluded:** Quantiles/models and pilot until integration acceptance.
- **Rollback or failure behavior:** Any overflow/corruption is a measurement failure; append corrected derived/envelope records, never mutate raw bytes.
- **Status:** `COMPLETE_LOCAL`; Q9/ADR-0032/0033 freeze the exact contract.
  `cpu_prefetch_storage` implements independently owned preallocated streams,
  the literal-run-ID fixed codec/decoder, capture binding, integrity and
  imported-envelope documents, checked plan/run budgets, append-only two-copy
  publication, copy ledgers, recovery-only crash reopening, and honest partial
  finalization. Golden C++/Python, corruption, boundary/overflow, no-allocation,
  concurrency, crash/recovery, large synthetic, sanitizer, static, and
  dual-disassembler checks pass. The joined codec is compatibility-only; Stage
  11 does not reconcile. Exact operational run-plan capacity, page residency,
  real distinct failure domains/custody, and recovery exercise remain Phase 16
  evidence and measurement remains prohibited.

## Phase 12 — Reconciliation and validity gates

- **Objective:** Join private streams, derive exact intervals, classify statuses independently, and enforce manifest completeness.
- **Inputs and prerequisite decisions:** Phases 4, 10, 11; frozen logical contracts and integrity algorithms; D-031 simultaneous-blocker representation/precedence.
- **Files/components:** Join audit, accepted-sequence reconciler, joined-derived codec, status/gate evaluator, complete manifest assembler.
- **Tests:** Count/pointer/index/identity/ordinal/loss/duplicate/reorder/timestamp/equation fault injection; failed-audit no-join; valid `FULL`; valid low `N_eff`; missing-artifact negatives.
- **Acceptance criteria:** Latency exists only after passed audit; all equations exact; validity/zero-loss/effective-tail/block statuses remain independent; complete valid Stage A obligations enforced.
- **Explicitly excluded:** Replacement decisions based on FULL/low count and scientific effect analysis.
- **Rollback or failure behavior:** Seal failed audit and retain raw sources; invalid run makes original block incomplete; no in-place repair.
- **Status:** `COMPLETE_LOCAL`. Q10/Q11 authorize D-031 and immutable protocol
  `2.0.0-pre.2`; both snapshots pass inventory/hash/schema checks. ADR-0034
  records the compatibility boundary. `cpu_prefetch_reconciliation` implements
  exact accepted-sequence/k-th joins, conditional interval derivation,
  classified and independently regenerated audits, immutable source/hash/count/
  integrity/failure-evidence relationships, honest partial failures, and
  separate lifecycle/validity/join/count/zero-loss/tail/estimability states.
  Unit, fault-injection, generated property, round-trip/schema, and sanitizer
  checks use synthetic data only. Final estimability remains `NOT_EVALUATED`
  until Phase 14 injects authoritative block-completeness and access evidence.

## Phase 13 — Service-rate, zero-loss, and ring-distance calibration

- **Objective:** Implement treatment-blind calibration modes and records without selecting results in advance.
- **Inputs and prerequisite decisions:** Phases 5–12; approved calibration estimators, durations, repetition counts, matrix feasibility method/threshold/global rule, `d2` procedures, authority and stand budget.
- **Files/components:** Service-ready and open-loop probe modes, calibration planner/records, `mu_ref`/matrix-bound/`d2` calculation validators.
- **Tests:** Cell-configuration equality; continuous-ready-only difference; independent run-level LCB/minimum; all-exposure union bound; zero-observed-not-zero-bound; global action; `d2` rounding/minimum/cap/context properties.
- **Acceptance criteria:** Procedures are frozen before applicable results; outputs source-link valid evidence; no confirmatory outcome or cell-specific favorable adjustment enters decisions.
- **Explicitly excluded:** Pilot/confirmatory collection in this implementation phase and empirical recommendation.
- **Rollback or failure behavior:** Material build/platform/action/capacity change invalidates calibration freeze and requires new calibration; infeasible matrix stops confirmation.
- **Status:** `COMPLETE_LOCAL_SYNTHETIC`. Q12 accepted D-035 through D-038;
  ADR-0039 freezes the delegated Decimal/schema profile. The
  `cpu_prefetch_calibration` library implements the exact 60-cell service
  evaluator, prospective plan/no-top-up/context gates, owner/authority/budget
  evidence, exact rational minima, and per-run status/source decisions;
  preallocated ring acquire traces, advancing-only issue intervals, exact
  run-tail/H0/H1/worker merge, and distance cap/collapse handling. The offline
  Python layer implements the `180*5` run-cluster Hoeffding profile, prospective
  probe decisions, mandatory candidate/exposure/threshold/global-ladder
  validation, canonical hashing, append-only publication, and material
  invalidation. Five Draft 2020-12 schemas and C++/Python synthetic conformance
  tests pass. No platform
  calibration output was created. Exact stand, duration, prospective count,
  per-run sample minimum, seed, capacity, exposure, authority, and budget
  inputs remain unresolved; calibration execution remains unauthorized. The
  exact next safe software phase is Phase 14.

## Phase 14 — Stage A block planning and orchestration

- **Objective:** Build exact 180-cell plans, whole plots, role-specific namespaces, immutable roles, and complete-block replacement workflow.
- **Inputs and prerequisite decisions:** Phases 4, 7, 9–13; frozen `delta_star`, repetition counts, seeds, roles, recovery, budget, sealing, replacement cap/authority before final plans.
- **Files/components:** Factorial block generator/validator, role/access-aware scheduler, orchestration records, replacement authorization/stop workflow.
- **Tests:** Exact product/ordinals; H0/H1 whole plots; order/randomization goldens; role/seed compatibility; count formulas; original null fields; replacement lineage/new identity/full product; cap exhaustion; no cell repair.
- **Acceptance criteria:** Every final block is exact and immutable; all counts are evidence-derived; validation roles technically sealed; replacement workflow stops at budget.
- **Explicitly excluded:** Executing Stage A during planner implementation; Stage B/C blocks.
- **Rollback or failure behavior:** Discard only an unexecuted invalid plan by superseding it; executed/failed plans remain append-only. Any missing count/role/seed keeps confirmation blocked.
- **Status:** `COMPLETE_LOCAL_SYNTHETIC`. ADR-0040 records the
  implementation-owned compatibility profile. `cpu_prefetch_orchestration`
  generates and proves the exact 180-cell/two-whole-plot structure from
  explicit pre-derived keys and role seed catalogs; validates active-pool
  counts/namespaces/counterbalance; pins the separate 7/20/270/540/54
  precision registries and checked count equations; enforces exact
  access/sealing/amendment chronology, complete role block sets, a hashed
  precision-input/count binding at `TRAINING_OPEN`, and authority segregation;
  and permits only new complete role-preserving replacements from exact retained
  invalid-run/failure/authorization/budget evidence. Unit/property/schema and
  sanitizer tests use synthetic inputs only. Concrete counts, seed values,
  platform/build, authorities/custody, budget, and final plans remain later
  freeze inputs. No block was executed. The exact next safe software phase is
  Phase 15.

## Phase 15 — Offline analysis

- **Objective:** Implement source-linked run summaries, tail diagnostics, fixed model/contrasts, separate H1/H2 max-T, and sealed H3 selection/validation.
- **Inputs and prerequisite decisions:** Phases 4 and 12–14; `delta_star`, `B_boot`, seed, model matrix, effective-tail rules, access authorities; synthetic fixtures only until authorized data exist.
- **Files/components:** Quantile/effective-count summaries, design-matrix/contrast registry, block bootstrap, H3 access-aware workflows, derived provenance/manifests.
- **Tests:** Independent quantile goldens; drain/ties/no-pooling; effective thresholds; rank/alias; exact 7/20/270/540/54 registries; complete-block resampling; max-T goldens; selection ties; access negatives; missing/gate-blocked outcomes.
- **Acceptance criteria:** Outputs reproduce from named immutable inputs; no event pseudo-replication; no family mixing; access chronology enforced; blocked estimands reported, not imputed.
- **Explicitly excluded:** Empirical Results/Discussion/recommendation before valid authorized confirmation.
- **Rollback or failure behavior:** Append corrected derived artifact linked to unchanged raw sources; access leakage is a stop/audit condition, not a rerun opportunity.
- **Status:** `COMPLETE_LOCAL_SYNTHETIC`. ADR-0041 records the versioned
  platform-conditioned analysis profile. `cpu_prefetch_analysis` validates
  immutable version/hash/source evidence; verifies or performs exact Stage 12
  reconciliation; derives registered inverse-ECDF summaries and diagnostics;
  proves the full-rank 40-column balanced design; constructs only exact active
  complete blocks; implements separate seven/twenty two-sided complete-block
  max-T families; performs six-context training selection, immutable selection
  hashing, authorized unseal, and 54-comparison one-sided validation; and emits
  byte-stable canonical machine plus explicitly synthetic human reports.
  Known-answer/fault tests use only compact synthetic distributions. No
  empirical artifact, finding, recommendation, pilot value, or authority was
  created. The exact next safe stage is Phase 16 pre-pilot verification without
  measurement.

## Phase 16 — Pre-pilot verification

- **Objective:** Demonstrate integrated software correctness and reproducibility before any performance pilot.
- **Inputs and prerequisite decisions:** Phases 3–15 implemented to pilot-applicable scope; all pre-pilot decisions frozen; pilot plan/authority/budget.
- **Files/components:** Release candidate build, complete verification bundle, clean-room record, synthetic dry-run records, pre-pilot readiness report.
- **Tests:** Full `docs/TEST_STRATEGY.md`: schema/semantic, unit/property, queue/refinement/stress, sanitizers, generated code, timing/platform, storage/integrity, reconciliation/lifecycle, 180 cells, sealing/replacement, clean environment, synthetic end-to-end.
- **Acceptance criteria:** Every applicable check freshly passes; no unresolved correctness issue; clean build reproducible; storage/control/custody proven; synthetic results clearly non-empirical.
- **Explicitly excluded:** Pilot execution until a separate authorization decision after readiness review.
- **Rollback or failure behavior:** Classify and fix software/test/environment failures; supersede build and rerun affected then broad checks. Never waive a failed gate to collect data.
- **Status:** `COMPLETE_SOFTWARE_READY_FOR_STAND_PREFLIGHT`. ADR-0042 and the
  readiness report record fresh clean GCC/libstdc++ and Clang/libc++
  development/release matrices, all applicable ASan/UBSan and TSan matrices,
  protocol/schema/golden/provenance/static/generated-code and focused synthetic
  disposition evidence. A deterministic append-only stand-preflight bundle
  passes repeat-build identity, external/internal hashes, clean extraction, and
  nonprivileged smoke/preflight self-tests. Component timed bodies pass source
  and dual-disassembler audits. The production measurement executable and
  combined-worker audit, eligible-stand platform/control/clock/residency/storage
  evidence, and prospective calibration/pilot inputs remain explicit
  `BLOCKED_BEFORE_PILOT` gates; no platform value or scientific outcome was
  created. Clean revision `1b0a7f5` now has a byte-reproducible bundle with
  SHA-256 `e8eb9150d252d38f72b56884b0bcb5026480aee00b969c736fdc124783cb6eac`;
  its stand-side outer/internal/self-test gates and inventory pass. Detailed
  read-only topology proves `(0,1)` and `(0,26)` as static near/far candidates,
  while storage discovery finds only one mounted durable data namespace. The
  Q13/ADR-0043 now accepts the evidenced `(0,1)`/`(0,26)` pair, one `PAUSE`,
  and fail-closed static runner entry profile for implementation only. The
  strict admission/ticket/static-dispatch core, non-executing CLI, tests, and
  relax probe are added after the sealed Stage 16 bundle. Final affined
  production integration, dynamic qualification, second storage domain,
  named authority/custody, exact limits, and pilot plan remain unresolved;
  Phase 17 execution is prohibited.

## Phase 17 — Pilot execution

The current dependency-ordered roadmap for all remaining requirements is
[Stage 17 completion plan](docs/STAGE17_COMPLETION_PLAN.md). It covers runtime
integration, fresh qualification, discovery and EXT007, EXT008–010, pilot,
final freezes and validated exit. Historical EXT007 checkpoint (superseded by the current summary): **Step 2 DONE;
R1 STOPPED at its first warmup; R2 STOPPED at 10:49 UTC on 2026-11-03, D206 stand-primary custody; PC cleanup complete.**
R1 had no measurement phase or formal calibration; its MSR/cgroup restoration
was verified.
All 12 retained files (1,142,655,488 bytes) had SHA-verified two-copy custody.
Independent validation reports `FAILED_STUDY_PREFIX_RECONCILED`: five million
consumer attempts; elapsed prefix 1,472,506,585 ns; accepted and consumed both
4,199,692 including one drained event; FULL=0. Full-capture validation is
rejected for the mandatory session stop; the failed prefix is reconciled,
not a valid 36-capture study. Duration selection remains unresolved. Preserve the
[stopped-attempt evidence](docs/evidence/stage17/DISCOVERY-STOPPED-V19-20261103-01/README.md).
The owner [accepted the working-set amendment and one R2 recovery family](docs/STAGE17_EXT007_WORKING_SET_AMENDMENT_V1_ACCEPTANCE.md).
The bounded stand footprint helper confirmed capacities 512 / 65,536 / 1,048,576
under the approved nominal-cache/sharing interpretation. Exact R2 bindings are
prepared and live author-request validation passed. Isolation reapplication
passed with the same boot and required controls. Exact signature verification
passed. Fresh PC capacity was 392,758,439,936 bytes against the 388,544,851,990-byte
requirement, and its custody probe passed. **R2 STOPPED at 10:49 UTC on
2026-11-03 with exit 1**, after starting at 10:33:27 UTC under the single approved
authority. Ten controls and 75 files totaling 52,465,834,715 bytes were retained;
the restoration result reports true. The owner accepted
[D206: EXT007 stand-primary raw custody](docs/decisions/0206-stage17-ext007-stand-primary-custody.md),
with [the proposal and explicit acceptance retained](docs/evidence/stage17/STAND-CUSTODY-D206-20261103-01/owner-acceptance.json).
For EXT007 diagnostic and calibration data only, one uncompressed stand raw copy
(`m_dur=1`) replaces the second independent raw-copy requirement. Failed raw/control
evidence remains on the stand; only small results and provenance go to the PC.
There is no independent raw backup. PC raw copying is cancelled and scoped PC
cleanup completed at 11:12:37 UTC: 16 PC files totaling 7,926,030,848 bytes
were removed after stand-original verification; no stand raw file was deleted.
The [D206 cleanup and capture-9 validation evidence](docs/evidence/stage17/STAND-CUSTODY-D206-20261103-01/README.md)
records a required observation starting at 25.005774 ms and ending at
188.537605 ms, beyond the 100 ms measurement window. The observer gate correctly
stopped the session. Both retained phases reconcile: warmup accepted/consumed
9,635,880 with FULL=4,059 and actual reset verified; measurement accepted/consumed
187,535 with FULL=0. **Full capture remains invalid: `mandatory session stop`.**
Captures 0–8 remain unassessed, no selector ran, and duration selection remains
unresolved. Next gate: [ACCEPTED ADR0207](docs/decisions/0207-stage17-ext007-discovery-duration-revision.md),
36 fresh captures across 1 s/2 s/5 s, approved by the owner on 2026-11-03. Versioned implementation and qualification are complete at clean release
`a1ade11`. Both clock pairs and Q15-R/W passed; EXT001–006 are accepted at
v5-20 journal 000009. The single D207 36-capture family launched at
12:29:53 UTC on 2026-11-03 and completed all 36 captures at 13:55:31 UTC,
exit 0 with verified CPU-isolation restoration. CLI17 custody admission passed.
Independent validation rejected the native whole-plot action-log shape;
[D213](docs/decisions/0213-discovery-whole-plot-readback-validation.md) records the
checker repair and reanalysis of unchanged bytes. Duration selection remains unresolved;
no formal calibration credit. [Original completion and rejection records](docs/evidence/stage17/DISCOVERY-D207-COLLECTED-20261103-01/README.md)
retain this checkpoint.
[Qualification evidence](docs/evidence/stage17/STAND-QUALIFICATION-V20-20261103-01/README.md)
retains the new release and accepted prerequisite records. D207 permits only its bounded
conditional qualification and one new family after exact admission. No automatic retry.
The owner accepted the narrow [D211 completion-window clarification](docs/decisions/0211-stage17-q16b-completion-interval.md)
for the later Q16b numerator. Native and independent raw-decoder components are
implemented and targeted verification passes, including four sanitizer configurations.
[Verification evidence](docs/evidence/stage17/LOCAL-VERIFICATION-EXT007-D210-D213-20261103-01/README.md)
records one explicit Clang TSan allocation-hook skip. Formal integration remains required. They grant no
new experiment and do not change D207. [D212](docs/decisions/0212-stage17-q16a-demand-window.md)
is the separately owner-accepted Q16a demand-membership clarification. Its raw
trace/independent decoder and persistent mapped runtime now have targeted
software checks; the formal native input/publication boundary is implemented
and undergoing verification. [D214](docs/decisions/0214-q16a-demand-trace-contract.md),
[D215](docs/decisions/0215-caller-owned-termination-storage.md),
[D216](docs/decisions/0216-shared-native-cold-observation-storage.md), and
[D217](docs/decisions/0217-formal-native-input-contract.md) record those necessary
engineering changes. The component checkpoint passed 185 development checks and
all four sanitizer configurations (two explicit allocation-hook skips under
Clang TSan). This checkpoint does not qualify later integration edits.
[D224](docs/decisions/0224-parallel-retained-discovery-validation.md) adds bounded
parallel reanalysis of the same discovery bytes; its independent 13-test suite
passes. The corrected launcher (15 tests) and wrapper (13 tests) passed;
[stand startup](docs/evidence/stage17/DISCOVERY-D224-PARALLEL-START-20261103-01/README.md)
passed resource admission at 16:28:46 UTC. Full validation and selection are pending.
[D226](docs/decisions/0226-q16c-native-input-and-retention.md) and
[D227](docs/decisions/0227-formal-family-dispatch-boundary.md) integrate scheduled
capture publication and explicit formal-family dispatch. The integration checkpoint
passed 121 initial development checks and 120 checks under each ThreadSanitizer.
Clang ASan passed its 117 native checks plus 52 process-boundary cases using a
verified debug-stripped copy with identical allocated sections. GCC ASan passed
118 integration checks and 21 later parser/family checks; three process-boundary
checks remain blocked by instrumented worker size. This is not a full preset or
qualified-release pass. All four sanitizer configurations passed both six-case
publication bridges. [D230](docs/decisions/0230-formal-calibration-from-bound-capture-reports.md)
adds exact bound-report calibration; [D231](docs/decisions/0231-formal-admission-custody-successor.md)
and [D232](docs/decisions/0232-q16c-original-schedule-source-provenance.md)
add signed formal execution/custody and accepted schedule provenance. Targeted
Python and signed-process checks pass; successor release/policy integration is
being verified. D224 stopped at 17:29 UTC after 18/36 capture checks because its
monitor raced an exiting worker; all owned children were reaped and no duration
was selected. [D234](docs/decisions/0234-offline-analysis-exit-race-and-bounded-pool.md)
repairs that race. Its 20 supervisor tests and 13 wrapper tests pass; a bounded
16-worker revalidation of all 36 original captures passed fresh stand admission
and started at 17:45:42 UTC. At the historical 19:02:00 UTC checkpoint, 27/36 captures had validated;
D234 subsequently completed all 36 and selected 1 s at 19:32:20 UTC. The owner accepted
[D233](docs/decisions/0233-stage17-formal-lossless-archive-proposal.md): future formal
captures may use verified lossless archives under one shared 6 TB quota, with
512 GiB workspace, 256 GiB analysis scratch and 16 GiB reserve. Implementation
and qualification are in progress; historical raw remains unchanged. One qualified
complete release, feasible exact resource/retention plans, phase authority and
formal collection remain required. These components authorize no experiment.
D233 implementation checks now include exact C++ encoder/Python reconstruction
against original publisher fixtures, bounded custody and ledger failure cases,
versioned physical-storage plans with unchanged canonical output bounds, and
durable per-capture final receipts. The integrated native checkpoint/channel slice
passed 30 development checks and the same 30 under all four sanitizer configurations.
The actual executor-to-broker-to-codec handoff passed four cases, including failure
retention and deadline reaping; retained archive readback passed with nine archives
and nine independent decoder jobs. Package/profile and registered archive checks
also pass. These were the pre-release software checks. Clean `d45258f` subsequently
passed full package verification and the actual stand archive fixture;
both clocks passed on that source, followed by the pre-action Q15 preparation
failure documented above; a clean corrected successor is pending. No formal family
has started. The optional Q16c sealed-source extension is deferred under D238;
all three existing inline paths must qualify together. Future actual schedule size
and memory must fit their existing bounds before Q16c can execute.
[R2 stopped-attempt and custody record](docs/evidence/stage17/DISCOVERY-RECOVERY-STOPPED-V19-20261103-01/README.md).

The implementation/release checkpoints below retain their historical state;
their no-capture statements do not describe the current stopped attempt.

- **Q16a discovery design accepted:** the owner approved ADR-0178's separate bounded diagnostic
  pass to support duration/minimum-count selection before a new formal D-037
  plan. Its accepted candidate design still needs corrected
  capture/preparation behavior, a qualified release, exact budgets, and
  separate authority before execution. Formal runs cannot be extended or
  topped up using the diagnostic study.
  ADR-0179 now supplies the tested offline grid/selector and a retained
  resource inventory. The capture/admission implementation, fresh resource
  budgets, release, and exact diagnostic authority remain the next work.
  ADR-0180 now implements the bounded worker loop and trace-prefaulting
  component. Integrate warm-up/start/drain coordination, shared-memory
  placement verification, watchdog, raw publication, and diagnostic admission
  before attempting any stand capture; do not relabel the existing Q16a loop.
  The 66 affected C++ tests pass with GCC and restored pinned Clang/libc++;
  affected suites also pass both compiler ASan/UBSan and TSan matrices.
  Preserve this verification separately from qualified stand evidence.
  ADR-0181 retains actual queue-operation results after clock/trace failure;
  preserve these counts through the pending bounded drain integration.
  ADR-0182 now implements the bounded drain/reset primitive and exercises
  it after concurrent real-ring capture. Integrate it into the prepared
  warm-up/start coordinator while preserving every original failure.
  ADR-0183 now coordinates the same two worker threads through warm-up,
  consumer-owned drain and verified reset, then a separate measurement
  origin. Complete the real stand backend and its NUMA/integrity/custody
  path, restore a fully accepted release environment including glibc, and
  refresh stand evidence before freezing/executing the diagnostic action.
  The 2026-11-01 SSH status refresh is blocked by banner-exchange timeouts.
  The 46-case calibration suite passes both development compilers and both
  ASan/UBSan and TSan matrices; retained local evidence grants no run authority.
  ADR-0184 repairs baseline release checks; bind the repaired source in a new
  policy successor rather than rewriting the committed v54 record.
  The subsequent isolated runtime now includes accepted glibc 2.43; 20
  timing/clock-pair cases pass both compiler sanitizer matrices. Finish the
  full static check and resolve historical fixture/external-archive failures;
  retain the nonmatching D-100 reproduction separately. Current evidence is
  [recorded here](docs/evidence/stage17/LOCAL-VERIFICATION-EXT007-20261102-01/README.md).
  ADR-0185 supplies exact historical fixture context without rewriting any
  policy or preserved input. All four original checks and six preservation/
  failure cases pass through the harness. Fresh CTest integration passes all
  five entries; retain independent current-source qualification.
  ADR-0186 separates D-100's synthetic test from its external integration gate;
  the latter still fails without exact bytes. The fresh complete Clang/libc++
  suite passes 410/410. Finish current source policy/release gates and the live
  diagnostic backend; no stand execution follows from synthetic tests.
  ADR-0187 exposes the actual dequeue result independently of timing/trace
  validity. Use it for the backend's ordinary consumer action and independent
  observations. The 50-case suite passes both development compilers and both
  compiler sanitizer matrices; baseline 111-unit static analysis, the added
  unit's focused analysis, and all six strict codegen gates pass. The owner
  restored SSH on 2026-11-02; finish fresh journal validation without bypassing
  the retained CLI's schema identity rejection or reusing stopped attempts.
  ADR-0188 now supplies exact-size caller-owned ring storage, enabling dedicated
  producer-home mapping and later residency checks. Its 67 queue/calibration
  cases plus stress pass both compiler sanitizer matrices, and strict queue
  codegen/provenance checks pass. The fresh stand inventory is retained; v47
  replay also finds a missing v46 dependency. Use a complete qualified runtime
  and preserve the old context. ADR-0189 now removes the linked reset's scratch
  allocation and rejects corrupted state before mutation.
  The integrated GCC suite passes 419/419 and all six strict codegen gates pass
  after ADR-0188. After ADR-0189, both compilers pass the integrated 424-entry
  suite, supported allocation counters and all six codegen gates pass. Next
  integrate dedicated worker-local trace/order/observation mappings and actual
  consumer actions, then finish the qualified diagnostic action and its
  prospective controls.
  ADR-0190 now supplies caller-owned active event-order storage, preserving
  all three arena forms' seeded records, lookup, and checksums. Both integrated
  development suites pass 427/427, the 14 workload cases pass all four
  sanitizer configurations, and all six strict codegen gates pass. Next
  integrate caller-owned worker-local trace buffers with owner preparation
  and independent observation storage in the live session.
  ADR-0191 now supplies caller-owned worker trace state and sample buffers;
  own-worker views avoid reading peer counters while capture is active.
  Both integrated suites pass 435/435; 57 calibration cases pass all four
  sanitizer configurations, supported allocation counters and all six codegen
  gates pass. Integrate these regions with actual owner-thread preparation,
  independent event observations and checksum action, and the persistent
  warmup/drain/reset session before authoring the diagnostic action/release.
  ADR-0192 now supplies preallocated Linux residency queries; failed or partial
  observations cannot reuse a previous success. Both integrated suites pass
  442/442, 26 platform cases pass four sanitizer configurations, supported
  allocation counters and all six strict codegen gates pass. The backend must
  freeze its finite monitoring schedule, prepare the scratch, retain each raw
  snapshot, and obtain actual stand observations through the qualified action.
  ADR-0193 now captures ordinary producer/consumer rows and exact demand
  brackets together, retaining actual operations and checksum actions after
  failure. Missing clocks are explicit and pre-operation failures do not count
  as attempts. Both integrated suites pass 451/451, all 65 calibration cases
  pass four sanitizer configurations, supported allocation counters and all
  six existing codegen gates pass. Next provide caller-owned primary streams
  and integrate these captures with independent ordinals, observed drains,
  persistent worker preparation, and durable failure/snapshot publication.
  ADR-0194 now supplies caller-owned primary raw buffers with exact checked
  requirements, unchanged golden bytes and owner preparation. Compiler debug
  layouts verify unchanged stream object sizes and prior hot offsets in both
  supported ABIs. Both integrated suites pass 456/456; 20 storage cases pass
  four sanitizer configurations, supported storage allocation counters and
  all six strict codegen gates pass. Integrate independent ordinals and
  primary streams with observed drains, exact phase reconciliation, persistent
  mapped preparation and finite monitoring/publication before qualification.
  ADR-0195 now integrates the R0 phase backend: independent ordinals, ordinary
  primary streams, observed drain, no-allocation exact prefix/full joins and
  checksum replay, and no reset on failed final integrity. Failed primary
  prefixes retain real subsequent drain ordinals as separate evidence. Both
  integrated suites pass 471/471, 78 calibration and 21 storage cases pass
  four sanitizer configurations, supported allocation counters and all six
  existing codegen gates pass. Next implement the actual Linux preparation
  and monitoring provider, then durable publication/watchdog and versioned
  diagnostic admission/release with fresh dependent qualification before the
  accepted 36-key study. Finish all material formal-source work before formal
  Q16a collection.

  ADR-0196 adds the native owner-mapping lifecycle and explicit controller
  observations around discovery phases. Actual controls, affinity/CPU/thread
  and fault readbacks, one-shot preparation and cleanup are retained. Failed
  observations preserve bounded drain and exact raw integrity; warmup failure
  prohibits reset/measurement, and late measurement failure prohibits success.
  Both full compiler suites pass 487/487; 37 platform and 83 calibration cases
  pass all four sanitizer configurations; focused strict analysis of five
  translation units, global format, provenance and six existing codegen gates
  also pass. Next compose all actual owner objects,
  borrowed-stack preparation and retained all-page/control snapshots in the
  Linux provider, then finish publication/watchdog, prospective finite resource
  controls and versioned diagnostic admission/release. No hardware state or
  numeric capture/monitoring budget is inferred from software verification.

  ADR-0197 composes prepared page queries with controller hooks, retaining
  separate status/clock snapshots and rejecting late, missed, aliased or
  incomplete observations. Every declared region requires full before/after
  coverage and explicit during queries; partial during coverage grants no
  inference about unqueried pages. Both full compiler suites pass 499/499;
  94 calibration and 37 platform cases pass all four sanitizer configurations,
  supported allocation-hook cases, focused strict analysis, global format,
  provenance and six existing codegen gates pass. Compose
  the actual mapped runtime objects and worker stacks, bind the full footprint
  and finite monitoring/resource controls, then complete durable publication,
  watchdog and qualified diagnostic admission/release before any capture.

  ADR-0198 now integrates guarded caller-mapped worker stacks and pthread
  affinity into the persistent session. Actual owner readback, nonoverwriting
  writable prefault and locking gate backend preparation; partial launch
  failure cancels and joins existing workers. Both full compiler suites pass
  506/506; 41 platform and 97 calibration cases pass all four sanitizer
  configurations. Native local stack checks inject NUMA binding and do not
  establish stand placement. Next compose the mapped arena/ring, owner-local
  traces/primary streams and shared controller context, declare complete
  region/control coverage, then finish publication/watchdog and exact qualified
  diagnostic admission. Fresh SSH access again times out during banner exchange.

  ADR-0199 now composes actual owner mappings with the persistent backend:
  arena/ring, private trace and primary-stream objects/buffers, both phase
  states and bounded drain retention. Records/order are protected read-only;
  finite construction handoff and a copied plan reject peer failures and
  geometry drift. Both full compiler suites pass 513/513; 104 calibration
  cases pass all four sanitizers, focused strict analysis and global format.
  Native local mapping tests inject NUMA binding and use synthetic clocks.
  SSH is restored by a local server-only VPN bypass; retained journal head
  identity is unchanged. Next complete the shared controller/runtime/TLS
  footprint, live control monitoring, publication/watchdog and exact qualified
  diagnostic action. No empirical capture or operational resolution follows.

  ADR-0200 adds caller-owned one-shot session coordination/results and exercises
  the entire R0 session on the mapped controller and worker stacks. Native cold
  TLS snapshots retain actual owner/module addresses and loader generations;
  truncated/mismatched observations reject. Complete libc/runtime coverage,
  actual control monitoring, publication/watchdog and exact qualified action
  remain next. The owner confirms dedicated use; derive finite budgets from
  actual resources. Final precision `delta_star` remains unresolved, without
  blocking this independent engineering or the approved duration study.
  Both integrated development suites pass 519/519; 107 calibration and 44
  platform cases pass all four sanitizer configurations. No capture has run.

- **EXT007 continuation:**
  ADR-0201 adds mapped runtime composition, native thread/hardware control
  readback and the final-worker-lifetime fix. Both development suites pass
  563/563; 124 calibration and 71 platform cases pass all four sanitizers.
  Continue native publication, finite diagnostic admission, clean release and
  qualification into actual collection. Do not stop at the component commit.
  Final scientific freezes are Stage 18 prerequisites; Stage 17 completion
  follows the D-115 operational pilot/exit graph.

- **ADR-0202 integration:** native execution, bounded file observations,
  seven-artifact publication, cleanup retention and signed diagnostic v5
  admission and independent raw/control validation are connected. Both full
  suites pass 631/631; all four sanitizers pass 142 calibration, 85 platform
  and 24 targeted runner cases. The actual production worker passes all seven
  codegen gates. ADR-0203 adds caller-owned linked storage for required later
  service calibration. Follow the owner's six-step EXT-007-only priority in
  the completion plan: freeze source, release/qualify, run the approved study,
  select the duration, collect formal calibration, and admit EXT-007. The
  existing PC storage and D-033 uncompressed two-copy custody were the policy
  at that checkpoint; D206 now supersedes the raw-copy requirement for EXT007
  only. Report each completed step or changed blocker. No capture or completion
  was claimed at that checkpoint.

- **Earlier EXT007 checkpoint:** ADR-0177 integrates and locally tests the accepted
  mappings through whole-plot control, preparation, and prospective policy v54.
  Next obtain the typed D-037 duration/minimum-observation/warm-up inputs,
  implement their exact capture/residency semantics, complete the new release
  and dependent qualification, then authorize Q16a/b/c in order. The external
  journal remains unchanged; see [EXT007 readiness](docs/STAGE17_EXT007_CALIBRATION_READINESS.md).

- **2026-10-30 operational checkpoint:** the real v5-12 journal freshly validates
  EXT001-006 and two transitions, remaining at `PREFLIGHT_ACCEPTED` with
  EXT007-010 missing. Stage 17 remains incomplete. Complete the integrated
  06_3EH whole-plot/evidence path, Q16a capability and memory-preparation review,
  fresh release/authority, calibration freeze, complete plan/storage admission,
  blinded pilot, and derived exit chain in that order. ADR-0176 closes only the
  local mapping/prestate validation defect. See the
  [stand audit](docs/evidence/stage17/STAND-AUDIT-CPU-PREFETCH-V5-20261030-01/README.md).

- **Objective:** Collect treatment-blind evidence needed to freeze platform-dependent capacities, calibration outputs, horizons, environment, precision, and feasibility.
- **Inputs and prerequisite decisions:** Phase 16 accepted; D-044 through D-046
  governance accepted; D-047 physical mapping implemented and strict combined
  audit passed; ADR-0104 finite operational graph; ADR-0105 append-only state
  journal; ADR-0106 default-deny semantic predecessor; ADR-0107 fixed
  read-only plan and transition/one-shot action gate; ADR-0108 actual-clock,
  literal-OpenSSH-path, loaded-runtime, durable-marker, typed-failure, and
  global-deadline predecessor; ADR-0109 final/post-marker-clock predecessor;
  ADR-0110 policy-v6 parent-procfd OpenSSH-consumption predecessor and ADR-0111
  policy-v7 final-authority/process-lifecycle successor; verified exact
  no-authority candidate bytes and custody receipt;
  accepted preflight and exact stand
  qualification; then dependency-ready phase inputs and a phase-scoped pilot
  authorization with exact namespaces, plans, durations/repetitions, controls,
  custody, storage, and stand budget. See
  [`STAGE17_OPERATIONAL_AUTHORIZATION.md`](docs/STAGE17_OPERATIONAL_AUTHORIZATION.md).
- **Files/components:** Immutable pilot/calibration run artifacts, failure records, blinded summaries, freeze-decision inputs; no confirmatory namespace.
- **Tests:** Per-run runbook gates, manifest completeness, join/integrity, blinded covariance/tail/recovery/environment procedures, no-access and namespace audits.
- **Acceptance criteria:** Evidence is complete and treatment-blind for each required freeze; no failed correctness gate; all confirmatory decisions can be justified or the study is declared infeasible/unresolved.
- **Explicitly excluded:** Confirmatory outcomes, result-bearing claims, treatment-driven tuning, pilot substitution for Stage A.
- **Rollback or failure behavior:** Preserve all pilot artifacts/failures. Material implementation/platform change invalidates dependent pilot evidence. Do not cherry-pick or repeat for favorable effects.
- **Status:** `LOCAL_STAGE17B2_ENGINEERING_CLOSED; EXTERNAL_INPUTS_REQUIRED`;
  D-116/ADR-0116 and immutable pre.3 resolve the first-pilot warm-up cycle with
  an exact five-second pre-freeze bootstrap and preserve the later pilot-derived
  freeze. ADR-0117/policy v12 implements the durable per-run pilot session and
  independent raw decoder without authorizing Q16 or pilot execution. Q14
  accepts D-044 through D-046, D-047 closes the
  physical emitter and strict combined audit, and Q15-P0/ADR-0048 through
  ADR-0050 accept the repository-local prerequisite correction/mapping/policy.
  The v3 implementation passes the complete local compiler, sanitizer, schema,
  static-analysis, and generated-code matrix. Clean revision `693f00b` seals
  the no-authority candidate with outer SHA-256 `f94bb6922899caba24c26910bd1ba63018425d056fa5fd8282d1098415b8ace1`.
  The clean Q15-S3 component release is sealed and verified. Q15-R-P1 accepts
  D-057..D-060 for repository-local work only. ADR-0057..0060, the strict
  authorization-v2 contract, fixed 15-step controller core/no-authority CLI,
  fake failure/resource tests, dual-disassembler retry-mutant gate, and
  unapplied role/custody plan are implemented. They cannot authorize activity.
  D-052/ADR-0052 freezes the probe/collector contract. Q15-S2/ADR-0053
  implements, audits, and releases the pointer-order/integrity and
  counted-traversal slice in a clean no-authority bundle. Q15-S3/ADR-0054
  through ADR-0056 now repository-locally implement the literal same-buffer
  phase-spanning session, exact fakeable Linux acquisition seams, and all seven
  canonical collector components. Fake/no-allocation tests and strict
  traversal-plus-counter-boundary dual-disassembler audits pass. This work is
  handed off as one clean exact commit and a separate clean no-authority
  qualification-tool bundle. That clean v1 release intentionally has no
  production controller command. Clean Q15-R-P1 commit
  `a75bcdd0367d79f8ee0496c55edda74311c9ef7d` and v2 archive SHA-256
  `48c460b008790e3b73aefbda94cacddaeb3c842622ca5bac5c763e50515ae035`
  now bind the fixed controller as verified base evidence with authority
  `NONE`. Q15-R-P2 accepts D-061 through D-064 and ADR-0061 through ADR-0064.
  The fixed inherited-descriptor trust adapter, canonical receipt, fake tests,
  synchronized no-authority records, and blocked exact setup preparation are
  implemented locally. Clean commit `c8b69ab` produced and verified an
  adapter-bearing no-authority operational-release candidate. Q15-R-P3 accepts
  D-065 and selects its exact bytes without stand or execution authority;
  versioned successor preparation v2 resolves only the release
  evidence group and keeps five external inputs unresolved. Q15-R-P4-D accepts
  D-066 through D-070 as acquisition methods, implements the fixed no-authority
  prestate collector behind a fakeable executor, and prepares exact but
  unissued Q15-R-P4-R/Q15-R-P4-K records. Every literal value remains null and
  no stand was accessed. Clean commit `34da95d` now produces and verifies the
  no-authority collector-bearing v3 bundle at archive SHA-256
  `f45d25f4aa6bff56c39face088c46c4cccd21bfaf903c9c320100b561402ff3a`.
  Q15-R-P4-E accepts D-071/ADR-0071 and selects those exact bytes as
  collector-release evidence only. Versioned successor P4-R preparation v2
  resolves only the clean collector-release group. Seven P4-R and eight P4-K
  inputs remain null, all execution authority remains false, and the collector
  has not run. Q15-R-P4-F accepts D-072 through D-075/ADR-0072 through
  ADR-0075, bound to governance commit `f30036e` and the immutable v3 archive.
  It freezes exact create-exclusive staging/capture/custody paths, named
  principals, a 1,800-second SSHSIG window, and split P4-R-I identity then
  P4-R-C one-shot collection with non-deleting partial retention. The two
  successor templates remain unissued and retain six null external-input
  groups each. P4-R v2 and P4-K remain byte-preserved with seven and eight null
  inputs respectively. Q15-R-P4-K-D accepts D-076 through D-079/ADR-0076
  through ADR-0079 for repository-local policy and template preparation only.
  It selects a later separately authorized new offline ceremony, logical
  custody domain `OWNER-OFFLINE-Q15-KEY-CUSTODY`, custodian
  `cpu-prefetch-q15-custodian`, split P4-K-A/P4-K-R, and the accepted
  operator/1,800-second/JCS-I64/SSHSIG/distinct-auditor profile. The original
  P4-K preparation remains unchanged with eight null inputs. Separate P4-K-A
  and P4-K-R templates are unissued with 13 and 9 null fields; the logical
  domain is not operational evidence. No key or public artifact is read,
  generated, copied, fingerprinted, created, signed, issued, or installed. A
  fully resolved and
  separately authorized four-role/custody setup,
  the five external trust/path/prestate inputs, exact signed Q15-R argv, and
  dynamic authority remain required.
  Q15-R-P4-K-A-D accepts D-080 through D-085/ADR-0080 through ADR-0085 as
  policy only. It freezes the exact offline environment/toolchain,
  encrypted-key custody, public export, bootstrap-root, fixed-controller, and
  issuance/review contracts while retaining all seven P4-K-A external inputs
  as null. D-093 later supersedes only the unaccepted bootstrap-genesis
  proposal and specified genesis security controls. Under its explicit critical
  risk acceptance, exactly one create-exclusive development-host unencrypted
  Ed25519 root was created and its public evidence verifies. D-094 subsequently
  records the exact `CREATED` to `ACTIVE` transition without using the private
  key. D-095 subsequently authorized exactly one signature and one target-key
  attempt under a further security downgrade. The signature verifies, but a
  deterministic wrapper defect stopped before target-key generation. The
  append-only partial tree remains and D-095 is terminal. D-096/ADR-0096
  separately authorized one corrected create-exclusive `p4-k-v2` transaction;
  its bootstrap signature, target public key/fingerprint, hashes, receipt, and
  private-key metadata verify. It stopped before P4-K-R. D-097/ADR-0097 then
  authorized and completed one separate bootstrap-signed public-only review;
  hashes, fingerprint, principal/key equality, receipt, and mandatory P5 stop
  verify without private access or presence probing.
  The later owner delegation authorizes repository-local work, and ADR-0086
  implements a generic no-authority controller admission/state-machine with no
  OS backend. It requires every future external hash, active signature,
  independent review, explicit bound, and direct process contract before it
  can mint a ticket. D-087 through D-092 remain byte-preserved but are
  superseded by D-093. P4-K-A and P4-K-R are complete under their accepted
  downgrade. D-098 prepares P5 but resolves only the two D-097 public groups;
  operational release root, independent secondary custody root, and fresh
  stand prestate remain null. D-099/ADR-0099 completed the exact signed P4-R-I
  gate with four successful pinned-host read-only observations, one immutable
  local capture, one single-owner review, and a mandatory stop without stand
  mutation. D-100 through D-103 are accepted under ADR-0100 through ADR-0103
  for repository-local implementation only. The fixed D-104 executor, output
  schemas, fake full graph/failure matrix, and still-unissued preparation are
  implemented with zero action authority. Because D-099 did not identify the
  remote Python, `dd`, and tar runtime used by that implementation, the
  executor retains an explicit null runtime-acceptance gate and cannot execute.
  Clean implementation commit `dc643df` and D-099..D-108 records/evidence are
  now hash-preserved. D-105 through D-108 remain proposed/unaccepted and are no
  longer an endlessly recursive pilot gate. ADR-0104 adds the sole finite
  successor: `PREPARED -> AUTHORIZED_FOR_READ_ONLY_PREFLIGHT ->
  PREFLIGHT_ACCEPTED -> READY_FOR_STAGE17_PHASE_AUTHORIZATION`. The pilot owner
  may hold owner/operator/controller/custodian/auditor roles and one
  authorization may cover the frozen read-only preflight observation set; no
  independent-review claim is permitted. The current state remains `PREPARED`
  because the ADR-0105 genesis journal contains no resolution or transition
  records. ADR-0106 layers a predecessor-bound default-deny semantic registry
  over the immutable v1 graph/catalog/genesis: `S17-EXT-001` and `S17-EXT-006`
  have implemented semantic verifiers, while `002..005` and `007..010` remain
  explicitly `SEMANTIC_VERIFIER_NOT_IMPLEMENTED_FAIL_CLOSED`. The immutable
  ADR-0107 v3 successor removes owner-controlled commands/argv/stdin, binds a
  repository-owned six-observation plan plus exact verifier/executor/collector
  bytes, validates OpenSSH Ed25519 wire and known-hosts structure, restricts all
  outputs to one safe evidence root, and makes exact transition 1, live UTC,
  fresh bytes, and an absent create-exclusive marker mandatory for action
  readiness.
  ADR-0108 successor keeps all v1/v2/v3 bytes unchanged and makes future
  production admission use policy v4, fixed plan v2, verifier v4, and executor/
  collector v2. It checks actual system UTC instead of caller time, rejects
  OpenSSH path expansion, verifies the loaded runtime closure, renders all six
  programs before the marker, fsyncs the marker and evidence-root directory,
  emits typed post-marker failure/receipt/completion records, and applies one
  180-second monotonic action deadline. The local suite has two runtime-positive
  cases and 79 negative cases. No checked-in action or evidence values were
  created. The immutable requirement catalog therefore reports all ten
  `S17-EXT` inputs missing. The historical `S17-EXT-006` release metadata is
  preserved but cannot resolve the input until caller-supplied archive and
  sidecar bytes pass their fixed integration contract and a real custody
  receipt is recorded. The D-104 self-test is hermetic; real qualification
  archive bytes are handled only by an explicit external-artifact integration
  contract. No
  stand, P4-R-C, P5, Q15, calibration, pilot, measurement, or confirmatory
  action is authorized.
  ADR-0109 keeps every predecessor through policy v4, plan v2, executor v2,
  verifier v4, journal runtime v1, and collector v2 byte-identical. The active
  then-current policy-v5 closure used plan v3, verifier v5, executor v3, and the versioned
  journal runtime v2 while reusing collector v2. It completes slow preparation
  before the final system-UTC sample, takes a second sample after the durable
  marker immediately before first transport, rejects rollback as well as
  future/expired authority, and passes only sealed `memfd` snapshots of exact
  verified known-hosts and transport-identity bytes to child processes. The
  focused 17A.4 suite adds seven positive and five negative cases, including a
  real local child read, source replacement/mutation, both expiry boundaries,
  rollback, schema drift, legacy-v2 rejection, concurrency, and pinning setup
  failure. The operational journal remains `PREPARED` with 0/10 resolutions,
  zero transitions, `action_ready=false`, and `pilot_ready=false`.
  ADR-0110 preserves that entire v5/v3/v2 closure after a targeted real
  `/usr/bin/ssh` characterization reproduces OpenSSH fd hygiene closing or
  reusing inherited self-procfd descriptors. The active policy-v6 closure uses
  plan v4, verifier v6, executor v4, journal runtime v3, unchanged collector
  v2, and a hash-bound parent-snapshot broker. Executor-held sealed memfds are
  named through `/proc/<procfs-visible-parent>/fd/N`; no credential descriptor
  is inherited. A hermetic actual OpenSSH/sshd pipe fixture proves strict
  host-key and Ed25519 authentication from the exact snapshots after both
  owner sources are changed, with no socket, network, or stand. Eight focused
  positive and twenty focused negative 17A.5 cases cover PID namespaces,
  procfs denial, seal/size/hash/parse failure, owner-source replacement and
  mutation, expiry/rollback, capability-before-marker, concurrency, replay,
  cross-version markers, schema drift, and predecessor rejection. The current
  state and all external blockers remain unchanged.
  ADR-0111 preserves that complete policy-v6 closure and makes policy v7,
  plan v5, verifier v7, executor v5, and journal runtime v4 an immutable
  predecessor. Snapshot
  verification now precedes a final live system/monotonic authority guard
  inside the transport boundary, immediately followed by `Popen`. Every child
  starts a new process group, and bounded TERM/KILL consumes the global cleanup
  reserve. A mandatory final reap barrier prevents live-child return before
  snapshots close or typed failure is published; reserve overrun is retained
  as failure and cleanup never hides the primary reason. Six positive and twenty-five
  negative 17A.6 cases cover the characterized v4 gaps, every required
  post-`Popen` fault, real sleeping process-group cleanup, concurrency and
  markers v1-v5, plus actual local OpenSSH consumption after both in-place and
  atomic replacement of both credential source paths. No external input or
  authority was created.
  ADR-0112 makes policy v8, plan v6, verifier v8, executor v6, and journal
  runtime v5 the immutable lifecycle predecessor. A Linux subreaper observes leader exit with
  `waitid(WNOWAIT)`, holds the waitable leader PID/PGID while same-group and
  adopted descendants are terminated/reaped, and reaps the leader last. A
  surviving descendant is typed failure on zero and nonzero leader exits;
  closed pipes do not imply quiescence. New schemas independently require
  leader reap and group disappearance and provide typed fallback retention for
  a failure-publication error. The 17A.7 focused suites pass seven positive and
  fourteen negative cases without creating an external input or authority.
  ADR-0113/policy v9 is rejected and its controller refuses; ADR-0114/policy
  v10 and ADR-0115/policy v11 remain immutable incomplete predecessors.
  ADR-0116 accepts protocol pre.3; ADR-0117/policy v12 provides the durable
  pilot/handoff design. ADR-0118/policy v13 is preserved after executor v8's
  missing canonical-serializer import stopped the first T1 execution before
  marker/transport. ADR-0119/policy v14, preflight policy v11, CLI v6, journal
  v12, and executor v9 are immutable predecessors. ADR-0120 closes the
  post-preflight mismatch. ADR-0121 preserves the real D-120 pre-marker
  cardinality stop. ADR-0122 additionally preserves the real D-121 marker-only
  stop. ADR-0123 preserves the real D-122 empty-output action-revalidation
  stop and binds policy v18/preflight policy v14, journal v16, executor v12,
  controller v8, Q15 controller v6, and CLI v10 without changing action or
  scientific semantics. The durable policy-v12 design retains full clean-bundle/EXT006 verification,
  all ten input verifiers, independent trust/release contexts, supervised Q15,
  complete Q16 and durable repeated 180-cell pilot semantics, six compiled
  fixed actions, exact-byte execution, bounded independent raw decoding,
  streamed typed output admission, Stage 17 exit, and independent signed
  Phase 18 access. Predecessor controllers remain incompatible; only
  controller v8 may consume the policy-v18 journal after T2.
  The predecessor one-command hermetic bundle-root
  rehearsal runs the 10-resolution/3-transition/pilot/seal/exit flow through
  the compiled test-linked dispatcher without advancing the checked-in journal;
  it passes 12 positive and 12 negative public-workflow cases. Fresh dev,
  ASan/UBSan, and TSan matrices pass 339/339 each, with formatting, focused
  clang-tidy, and strict dual-disassembler gates also passing.
  The D-120 pre-marker transaction and D-121 post-marker transaction are both
  terminal and append-only. D-121 stopped before `Popen`; its typed blocker
  binds the attempt-v8 marker, journal, authorization, resolution, T1, and
  marker-only output inventory while denying retry. Snapshot broker v2 now
  runs the real local OpenSSH/sshd capability under a subreaper and proves all
  fixture descendants reaped before marker. Attempt v9 plus receipt v6,
  failure v7, fallback v2, and completion v6 all bind exactly the same 22
  named runtime identities. D-122 stopped before marker/transport during
  action-time terminal-schema revalidation; D-123 preserves it with a typed
  blocker and selects the current terminal schemas before any marker is
  created. The next safe external step is to build and independently verify a
  fresh policy-v18 candidate release, then issue one
  new finite S17-EXT-001 replacement transaction and execute
  only its read-only preflight from `docs/STAGE17_STAND_HANDOFF.md`; admit the
  resulting EXT002/003 and T2 before separately authorized Q15. Every earlier
  partial transaction remains terminal.
  An exhaustive real read-only search of this development environment (full
  repository git history, every non-repository filesystem location a prior
  session could have written to, and every locally present CI/hermetic-
  rehearsal artifact) found no real D-120/D-121/D-123 blocker-receipt
  evidence recoverable anywhere. ADR-0124 accepts a fourth, mutually
  exclusive `S17-EXT-001` predecessor-evidence path for exactly this case: a
  `no_predecessor_attestation` record, created only by the owner, binding
  real byte-exact search-evidence rather than inventing predecessor bytes
  that do not exist; the three-blocker-receipt path and its schemas are
  unchanged. ADR-0125 wires the authoring/admission side into a new,
  additive policy successor (v19: `stage17_operational_cli_v11.py`,
  `stage17_semantic_verifier_v19.py`, `stage17_state_journal_v17.py`,
  `stage17_read_only_preflight_semantic_verifier_v15.py`) without altering
  policy v18's accepted closure. ADR-0126 then finds and fixes the real
  remaining defect: v19's own closure still bound the unchanged read-only
  preflight executor, whose action-time call site names a function the new
  preflight verifier never defined, and would have raised `AttributeError`
  before transport; it adds `evaluate_s17_ext_001_action_readiness_v15`,
  `stage17_read_only_preflight_executor_v13.py`, a second preflight-plan
  policy successor (v15, binding the same executor/verifier/journal
  identities), and operational policy successor v20. All three ADRs are
  accepted. Two focused regression suites,
  `stage17-no-predecessor-attestation-check` and
  `stage17-executor-v13-action-readiness-check`, prove both predecessor-
  evidence branches resolve correctly through the real CLI-to-journal-to-
  executor dispatch chain, with no shortcut. A real
  `no_predecessor_attestation` record, bound to a real documented search,
  has been authored by the owner. `stage17-operational-successor-check`
  continues to report `semantic_policy=v18; preflight_policy=v14;
  controller=v8` as the accepted production chain; policy v19/v20 exist as
  fully tested, verified successors sitting alongside it, not yet promoted
  -- that promotion is a distinct, separately authorized decision this work
  does not make. A new `STAGE17-PILOT-CANDIDATE-BUNDLE-v5` profile,
  additive to `create_stand_bundle.py`/`verify_stand_bundle.py`'s unchanged
  v1-v4 behavior, seals policy v20/preflight-policy v15/executor v13 as a
  distinct candidate identity from clean revision `05035ce`; archive
  SHA-256 is `1773b5db196f54520f197af19fe6a20f643d577b880cc47a8aa3935bf6f1a3b6`.
  Clean-extraction validation (`validators/verify_stand_bundle.py`, 1136
  files) and both nonprivileged self-tests pass; its manifest continues to
  deny dynamic, pilot, confirmatory, and measurement execution authority.
  No stand, SSH, or credential access occurred at any point in this work.
  Q15-S1/ADR-0051 accepts and
  locally implements the separate tool plus Q15-R/Q15-W split; neither
  preparation record is authority. Separate
  dependency-ready scientific phase inputs and an exact phase authorization
  remain mandatory. No Stage 17 record authorizes Stage 18.

## Phase 18 — Confirmatory execution

- **Objective:** Execute the frozen common Stage A block pool and the exact H3/H1/H2 access chronology.
- **Inputs and prerequisite decisions:** All prior phases accepted; complete freeze record; final blocks/roles/seeds; matrix feasibility; stand/replacement budgets; named authorities; technical sealing.
- **Files/components:** Immutable Stage A raw/join/integrity/manifests, block/failure/replacement/access records, authorized derived analyses.
- **Tests:** Every runbook gate; continuous hash/access audit; block completeness; valid FULL/low-tail classification; replacement cap; selection/unseal/evaluation/release chronology; final provenance reconstruction.
- **Acceptance criteria:** No unauthorized access or silent protocol/build drift; all primary inputs are valid complete blocks or affected hypotheses explicitly unresolved; analyses follow frozen families and source hashes.
- **Explicitly excluded:** Outcome-dependent deletion, reseeding, narrowing, extending, tuning, repeat-until-success, Stage B/C substitution, or recommendation outside passed H3 contexts.
- **Rollback or failure behavior:** Raw evidence is never rolled back. Stop on contradiction, leakage, custody loss, cap exhaustion, or failed mandatory control; retain failures and report unresolved status. Changes require amendment and cannot erase prior records.
- **Status:** `PROHIBITED` for execution; Stage18 preparation is active. D388 owner-approved the application-independent `delta_star=ln(21/20)` selection; final treatment-blind review remains pending. D389 load/feasibility amendment is separately approved after verifying the old global zero-loss bound is impractical. Horizon/stability, repeated-block covariance, final counts, affordable resource budgets, empirical runner/analysis integration and independent trust/access authority remain prerequisites. See [the preparation plan](docs/STAGE18_PREPARATION_PLAN.md).

## Deferred future work

Stage B tagged-pointer NBLFQ and Stage C robustness ablations are not implementation phases here. They may be planned only after separate approved scope and can never repair, replace, or reinterpret Stage A cells.

Historical EXT007 step-2 checkpoint (2026-11-03): clean source `2ff7667` passed all seven
codegen gates, packaged successfully, and passed local and stand verification
of 1,732 files. The fresh v5-16 journal is `PREPARED` with no resolutions or
attempts. Before qualification, the legacy preflight executor was reproduced
resetting semantic policy 55 to 47 and rejecting current schema bindings.
A versioned compatibility repair is required before a fresh qualification;
at that checkpoint, no discovery or formal calibration had run.

Historical ADR-0204 checkpoint: the repair binds preflight policy 30
and operational policy 56. The real local author/admit/transition/readiness
regression passes. Packed page metadata retains all observations with bounded
memory: the largest 31,944,212-value check uses 298,307,584 bytes peak RSS.
The replacement clean release remains to be qualified. Historical local
evidence search needs access to owner-inaccessible old directories; no claim
of an exhaustive negative search or experimental completion has been made.

Latest EXT007 checkpoint (2026-11-03): Step 2 is complete. Repaired clean
release `ac64633` is verified locally/on the stand (1,826 files), with all seven
release gates passing. The owner-approved finite clock v2 family passed near
and far with unchanged limits. Fresh Q15-R/W completed; Q15-W reports verified
restoration. EXT001 through EXT006 are admitted at v5-19 journal 000009,
`READY_FOR_STAGE17_PHASE_AUTHORIZATION`, six resolutions and three transitions.
The initially rejected EXT005 resolution omitted required mixed evidence and
its authority summary; its drafts are preserved, and the corrected admission
uses the same actual Q15-W evidence without repeating hardware operations.
[Verified stand/PC qualification evidence](docs/evidence/stage17/STAND-QUALIFICATION-V19-20261103-01/README.md)
records this completed Step 2. Step 3's first 36-capture family stopped during
capture 0 warmup; no measurement phase or formal calibration ran. Native exit
was nonzero, partial evidence was retained, and MSR/cgroup restoration was
verified. All 12 retained files (1,142,655,488 bytes) had SHA-verified two-copy
custody. Independent validation reports `FAILED_STUDY_PREFIX_RECONCILED`:
five million consumer attempts; elapsed prefix 1,472,506,585 ns; accepted and
consumed both 4,199,692 including one drained event; FULL=0. Full-capture
validation is rejected for the mandatory session stop. This reconciles the
failed prefix, not the 36-capture study; duration selection is unresolved and
formal runs contributed remain zero. See the
[stopped-attempt evidence](docs/evidence/stage17/DISCOVERY-STOPPED-V19-20261103-01/README.md).
The owner [accepted the working-set amendment and one R2 recovery family](docs/STAGE17_EXT007_WORKING_SET_AMENDMENT_V1_ACCEPTANCE.md).
The bounded stand footprint helper confirmed capacities 512 / 65,536 / 1,048,576
under the approved nominal-cache/sharing interpretation. Exact R2 bindings are
prepared and live author-request validation passed. Isolation reapplication
passed with the same boot and required controls. Exact signature verification
passed. Fresh PC capacity was 392,758,439,936 bytes against the 388,544,851,990-byte
requirement, and its custody probe passed. **R2 STOPPED at 10:49 UTC on
2026-11-03 with exit 1**, after starting at 10:33:27 UTC under the single approved
authority. Ten controls and 75 files totaling 52,465,834,715 bytes were retained;
the restoration result reports true. The owner accepted
[D206: EXT007 stand-primary raw custody](docs/decisions/0206-stage17-ext007-stand-primary-custody.md),
with [the proposal and explicit acceptance retained](docs/evidence/stage17/STAND-CUSTODY-D206-20261103-01/owner-acceptance.json).
For EXT007 diagnostic and calibration data only, one uncompressed stand raw copy
(`m_dur=1`) replaces the second independent raw-copy requirement. Failed raw/control
evidence remains on the stand; only small results and provenance go to the PC.
There is no independent raw backup. PC raw copying is cancelled and scoped PC
cleanup completed at 11:12:37 UTC: 16 PC files totaling 7,926,030,848 bytes
were removed after stand-original verification; no stand raw file was deleted.
The [D206 cleanup and capture-9 validation evidence](docs/evidence/stage17/STAND-CUSTODY-D206-20261103-01/README.md)
records a required observation starting at 25.005774 ms and ending at
188.537605 ms, beyond the 100 ms measurement window. The observer gate correctly
stopped the session. Both retained phases reconcile: warmup accepted/consumed
9,635,880 with FULL=4,059 and actual reset verified; measurement accepted/consumed
187,535 with FULL=0. **Full capture remains invalid: `mandatory session stop`.**
Captures 0–8 remain unassessed, no selector ran, and duration selection remains
unresolved. Next gate: [ACCEPTED ADR0207](docs/decisions/0207-stage17-ext007-discovery-duration-revision.md),
36 fresh captures across 1 s/2 s/5 s, approved by the owner on 2026-11-03. Versioned implementation and qualification are complete at clean release
`a1ade11`. Both clock pairs and Q15-R/W passed; EXT001–006 are accepted at
v5-20 journal 000009. The single D207 36-capture family launched at
12:29:53 UTC on 2026-11-03 and completed all 36 captures at 13:55:31 UTC,
exit 0 with verified CPU-isolation restoration. CLI17 custody admission passed.
Independent validation rejected the native whole-plot action-log shape;
[D213](docs/decisions/0213-discovery-whole-plot-readback-validation.md) records the
checker repair and reanalysis of unchanged bytes. Duration selection remains unresolved;
no formal calibration credit. [Original completion and rejection records](docs/evidence/stage17/DISCOVERY-D207-COLLECTED-20261103-01/README.md)
retain this checkpoint.
[Qualification evidence](docs/evidence/stage17/STAND-QUALIFICATION-V20-20261103-01/README.md)
retains the new release and accepted prerequisite records. D207 permits only its bounded
conditional qualification and one new family after exact admission. No automatic retry.
EXT007 and Stage 17 remain incomplete.
