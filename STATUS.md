# Repository Status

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

Earlier EXT007 checkpoints (superseded by the current summary):

Current Stage 17 completion roadmap:
[all remaining requirements and exit gates](docs/STAGE17_COMPLETION_PLAN.md).
Stage 17 is incomplete. The current owner priority is EXT007 only. The stand
is dedicated to these experiments; under D206, the PC retains small results
and provenance, while authoritative EXT007 raw data stays on the stand. **Step 2 is DONE; R1 STOPPED at its first warmup; R2 STOPPED at
10:49 UTC on 2026-11-03, D206 stand-primary custody; PC cleanup complete.** R1 had no measurement phase or formal calibration;
its MSR and cgroup restoration was verified. All 12 files (1,142,655,488 bytes) had SHA-verified
two-copy custody. Independent validation reports `FAILED_STUDY_PREFIX_RECONCILED`:
five million consumer attempts; elapsed prefix 1,472,506,585 ns; accepted and
consumed both 4,199,692 including one drained event; FULL=0. Full-capture
validation is rejected for the mandatory session stop. The failed prefix is
reconciled, not a valid 36-capture study; duration selection remains unresolved.
The [stopped-attempt evidence](docs/evidence/stage17/DISCOVERY-STOPPED-V19-20261103-01/README.md)
retains the failure.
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
The Stage 18 primary practical-effect bound does not block EXT007.
[R2 stopped-attempt and custody record](docs/evidence/stage17/DISCOVERY-RECOVERY-STOPPED-V19-20261103-01/README.md).

Q16a parameter discovery: `R1_STOPPED_FIRST_WARMUP; R2_INVALID_PHASES_RECONCILED_D207_R3_COLLECTED_D213_REANALYSIS_PENDING; SELECTION_UNRESOLVED`.
ADR-0178's accepted design remains distinct from authority for another study.
A separate finite diagnostic study can support prospective parameter selection; it does
not permit adaptive formal calibration or resolve EXT007. No scientific
formal duration or execution authority has been frozen by that approval.
ADR-0179 implements the offline design and count-only selector (13 synthetic
tests pass). The implementation checkpoints below are historical: their
no-capture and open-integration statements describe those earlier checkpoints,
not the current stopped attempt. At the ADR-0179 checkpoint a read-only stand
resource inventory was retained, with no capture, resource-budget freeze,
operational resolution, or measurement yet performed.
ADR-0180 implements the fixed-deadline C++ discovery worker and trace
prefaulting component. It has no standalone action endpoint; live discovery
and formal calibration remain blocked on integration and qualification.
The 66 affected C++ tests pass under development GCC and restored pinned
Clang/libc++; the affected suites also pass both compiler ASan/UBSan and
TSan matrices. These checks contribute no experimental observations.
ADR-0181 corrects failure-path accounting: completed queue operations remain
counted even when demand timing fails. The capture still stops as invalid.
ADR-0182 supplies time/attempt-bounded consumer drain with exact count and
empty-state checks before optional ring reset. ADR-0183 adds persistent
warm-up/reset/measurement coordination with eleven real-ring tests using
synthetic time. The live backend, NUMA checks, watchdog, persistence, and
operational admission remain open.
The calibration suite now passes 46/46 under both development compilers and
both ASan/UBSan and TSan matrices. See the
[fresh software evidence](docs/evidence/stage17/LOCAL-VERIFICATION-EXT007-20261101-01/README.md).

2026-11-01 development recovery: accepted compiler/build/test dependencies
are restored in `build/ext007-toolchain-20261101/`. Host glibc 2.44 remains
outside the accepted release matrix; no clean release is qualified by this
recovery. Fresh stand status attempts fail during SSH banner exchange.
The six-resolution operational state below was last validated on 2026-10-30.
ADR-0184 repairs the reproduced baseline format/static diagnostics. The
committed prospective policy v54 remains unchanged and is now stale against
the repaired runner source; successor policy/release work remains required.
The [2026-11-02 isolated runtime evidence](docs/evidence/stage17/LOCAL-VERIFICATION-EXT007-20261102-01/README.md)
records accepted glibc 2.43 and tool versions, with no host-system changes.
Timing/clock-pair cases pass 20/20 in both compiler sanitizer matrices.
Full-suite historical fixture/external-archive failures remain; full static
analysis is pending. The latest read-only SSH refresh still times out before
the banner. No qualified release, capture, or external resolution is claimed.
ADR-0185 adds an exact-snapshot fixture harness for four policy-18 historical
regressions. All four original checks and six preservation/failure cases pass. The
harness rejects current preserved-record drift before replay; it grants no
current qualification and leaves the external archive requirement unchanged.
ADR-0186 separates the D-100 hermetic proposal check from the unchanged default
external integration gate. Nineteen proposal mutants and two boundary cases
pass; the default still rejects the absent archive/sidecar. The fresh integrated
Clang/libc++ CTest suite passes 410/410 in the accepted runtime. This supplies
software verification, not current policy/release or stand qualification.
ADR-0187 adds discovery dequeue-result retention for the ordinary consumer
action, including after timing/trace failure. All 50 calibration cases pass
both development compilers and both compiler sanitizer matrices. The prior
111-unit static check completed successfully; the new unit passes strict
focused analysis. All six dual-disassembler release codegen gates pass.
SSH was restored by the owner on 2026-11-02. Existing journal hashes are
unchanged, but its temporary wrapper disappeared after reboot and the retained
CLI rejects a schema identity mismatch. Fresh journal validation is pending;
no capture, operational resolution, or release authority is claimed.
ADR-0188 supplies caller-owned ring storage for dedicated producer-home maps;
constructor success is not residency verification. The 67 queue/calibration
cases and queue stress pass both compiler sanitizer matrices. Fresh strict
queue codegen and provenance checks pass with unchanged operation evidence.
[The fresh stand audit](docs/evidence/stage17/STAND-AUDIT-CPU-PREFETCH-V5-20261102-01/README.md)
retains nine journal-file and six artifact hashes. The latest journal and all
six artifacts match the prior audit. Retained v47 replay additionally fails
on a missing v46 dependency; no check was bypassed. That review found linked
reset scratch allocation; ADR-0189 now repairs that lifecycle prerequisite.
After ADR-0188, the integrated GCC CTest suite passes 419/419 and all six strict
dual-disassembler codegen gates pass. No experimental observations follow.
After ADR-0189, both development compilers pass 424/424 CTest entries. Reset
preserves the frozen cycle without allocation and rejects corruption before
mutation. All six strict codegen gates and supported allocation-counter checks
pass; Clang TSan passes functional queue/reset coverage without conflicting
allocator hooks. Live backend integration and current qualification remain open.
ADR-0190 supplies caller-owned active event-order storage without changing
seeded lookup or the ordinary consumer action. Both integrated development
suites pass 427/427; all 14 workload cases pass all four sanitizer
configurations, supported allocation-counter checks pass, and all six strict
codegen gates pass. Actual mapping preparation/residency and the live capture
backend remain open; no experimental capture occurred.
ADR-0191 adds caller-owned sample buffers and separately placed mutable trace
state, with nonoverlap checks before buffer preparation and own-worker views.
Both integrated development suites pass 435/435, all 57 calibration cases
pass all four sanitizer configurations, six supported allocation-hook cases
and all six strict codegen gates pass. This does not supply observed page
residency, the live backend, a qualified release, or experimental results.
ADR-0192 supplies an allocation-free Linux residency-query path with exact
caller-owned scratch and retained syscall/page failures. Both integrated
development suites pass 442/442; 26 platform cases pass all four sanitizer
configurations, seven allocation-hook cases pass supported matrices, and all
six strict codegen gates pass. The new query has not supplied stand placement
evidence; live integration and current release qualification remain open.
ADR-0193 adds joint event/demand capture with actual partial readings and
ordinary primary rows. It preserves completed queue operations/checksum
actions after failure and prevents counting a pre-operation failure as an
attempt. Unobserved clock statuses are optional facts. Both integrated suites
pass 451/451; all 65 calibration cases pass all four sanitizer configurations,
eight allocation-hook cases pass supported matrices, strict focused analysis
and all six existing codegen gates pass. This is not a complete live backend
or a qualification of the new exact clock-boundary sequence; no experiment ran.
ADR-0194 adds exact-size caller-owned primary stream storage and byte
requirements without changing the codec. Both supported compiler layouts
preserve the original 192-byte stream objects and prior hot offsets. Both
integrated suites pass 456/456; 20 storage cases pass all four sanitizer
configurations, two storage allocation-hook cases pass supported matrices,
and strict analysis plus all six codegen gates pass. Live worker preparation,
observed drain/reconciliation and qualified execution remain open.
ADR-0195 now composes those primitives into a real R0 phase backend. It joins
independent primary sequences and replays the checksum without allocation,
captures real drain boundaries, and refuses reset after failed final integrity.
Failure prefixes and later drain ordinals remain distinct. Both integrated
suites pass 471/471; 78 calibration and 21 storage cases pass four sanitizer
configurations, three storage allocation-hook cases pass supported matrices,
focused strict analysis and all six existing codegen gates pass. Tests use a
software-only preparation provider. The actual Linux owner/mapping/monitoring
provider, durable publication, watchdog/admission and qualification remain open.

ADR-0196 adds explicit Linux owner mapping controls/readbacks and one-shot
prefault/lock/cleanup, retaining actual failures separately from requested
placement. Controller observations gate both phases and preserve bounded drain
after failure. Late failures still prevent completion; complete raw integrity
is retained separately. Both integrated suites pass 487/487; 37 platform and
83 calibration cases pass all four sanitizer configurations. Five affected
translation units, global format, provenance and six existing codegen gates
pass. These are local software checks. Full mapped object/stack preparation and retained live
residency/control monitoring still require integration before publication,
watchdog/admission and qualified stand execution. No capture has run.

ADR-0197 now retains planned residency observations through the controller
hooks, with raw page status, syscall/errno and actual clock brackets. Full
before/after coverage and explicit during-range coverage remain distinct;
late/missed queries and worker completion invalidate observations. Both full
compiler suites pass 499/499; 94 calibration and 37 platform cases pass all
four sanitizer configurations. Four supported allocation-hook cases and strict
analysis, global format, provenance and six existing codegen gates pass.
No actual stand page query, new qualification or capture is
claimed. Complete owner object/stack composition, other live controls,
publication/watchdog and source-bound admission/release remain open.

ADR-0198 integrates guarded caller-mapped pthread stacks with session
preparation admission. Failed stack preparation cannot release warmup; a
partial launch cancels and joins the existing worker. Actual local affinity,
stack geometry, guard and live-frame preservation checks pass. NUMA binding
is injected in tests and is not stand evidence. Both full compiler suites
pass 506/506; 41 platform and 97 calibration cases pass all four sanitizer
configurations. Complete mapped runtime objects, remaining live controls,
publication/watchdog and qualified diagnostic admission/release remain open.
Fresh SSH access again times out during banner exchange; the earlier retained
stand observations are not a current operational replay.

ADR-0199 integrates mapped arena/ring, owner-local trace/primary objects and
buffers, phase state and drain retention with the persistent mapped workers.
Producer construction protects records/order read-only. Bounded handoff and
frozen geometry reject failed/missing peers and caller plan mutation. Both
full compiler suites pass 513/513; 104 calibration cases pass all four
sanitizer configurations. Focused strict analysis and global format pass.
Injected binding and synthetic time grant no stand placement or run authority.
The development PC's server-only VPN bypass restored SSH. A fresh read-only
check finds the same boot ID and nine operational journals with unchanged
head hash. This is not a fresh semantic replay. Complete controller/runtime
footprint, live controls, publication/watchdog and qualified diagnostic
admission remain open; no experimental capture has run.

ADR-0200 adds one-shot caller-owned controller coordination/results and a
complete mapped-controller/mapped-worker R0 integration test. Native cold TLS
inventory retains actual per-thread payload ranges, FS base, loader generation
and failures; truncated or mismatched snapshots cannot pass. This does not
complete libc/runtime coverage or live qualification. The owner confirms
exclusive stand use for these experiments; no extra deadline/storage cap was
specified. `delta_star` remains unresolved for final precision sizing, without
blocking independent engineering or the approved duration study. The latest
read-only stand inventory again retains the same boot and operational journal
head. No new semantic replay or capture is claimed.
Both full development suites pass 519/519; all 107 calibration and 44 platform
cases pass GCC and Clang/libc++ ASan/UBSan and TSan. These are local software
checks, with no release or exact discovery-boundary qualification claim.

Historical EXT007 checkpoint: `LOCAL_ENGINEERING_PROGRESS; EXECUTION_BLOCKED`.
ADR-0201 integrates mapped runtime composition and native thread/hardware
control readback. A reproduced producer-exit race is fixed: both workers remain
alive through final observations. Both development suites pass 563/563; 124
calibration and 71 platform cases pass all four sanitizers. Native publication
and the separately authorized finite diagnostic action are being connected.
No discovery capture has executed. D-115's operational Stage 17 exit remains
the target; final scientific freezes, including `delta_star`, belong to the
separate Stage 18 readiness gate.

ADR-0202's two full development suites pass 631/631; all four sanitizers pass
142 calibration, 85 platform and 24 targeted runner cases. Independent retained
data validation and the C++ publisher bridge are implemented and tested, including
deadline-crossing and capacity-limited in-flight consumer actions. Seven strict
codegen gates pass against the current verification build. ADR-0203 adds tested
caller-owned linked storage, with the allocation hook explicitly skipped only
under Clang TSan. Clean release, current stand qualification and the finite
36-capture plan remain before execution. No discovery capture has started.
The owner now prioritizes EXT-007 only, requests an update after each of its
six steps, and at that checkpoint selected the existing PC for the second
uncompressed durable copy. D206 now supersedes that requirement for EXT007 only.

ADR-0177 adds tested mapping-aware control/capability/admission successors;
prospective policy v54 is not promoted or released. Missing D-037 prospective
inputs and capture warm-up/duration/residency implementation still block
Q16a. The [EXT007 readiness record](docs/STAGE17_EXT007_CALIBRATION_READINESS.md)
records the exact open work. No new external resolution or stand run occurred.

Operational update, 2026-10-30: `cpu-prefetch-v5`'s retained v5-12 journal
freshly replays as `PREFLIGHT_ACCEPTED`, six resolutions (EXT001-006), two
transitions, missing EXT007-010, `pilot_ready=false`. Stage 17 is incomplete.
The [read-only stand audit](docs/evidence/stage17/STAND-AUDIT-CPU-PREFETCH-V5-20261030-01/README.md)
records hashes and remaining whole-plot, software-prefetch, memory-preparation,
and release blockers. ADR-0176 fixes only local mapping/prestate validation;
it is not released or deployed. Historical zero-resolution claims below refer
to checked-in genesis and earlier verification, not the external v5-12 journal.

Protocol snapshot: **`2.0.0-pre.3`**; immutable predecessors
**`2.0.0-pre.1`** and **`2.0.0-pre.2`** retained

Repository state: **`STAGE17B2_LOCAL_ENGINEERING_CLOSED_EXTERNAL_INPUTS_REQUIRED`**

Readiness verdict: **`PREPARED`**; **`NOT_READY_FOR_STAGE17_PILOT_EXECUTION`**;
**`BLOCKED_BEFORE_CONFIRMATORY_EXECUTION`**

## Readiness by area

| Area | State | Evidence or blocker |
|---|---|---|
| Stage 1 import/traceability | `COMPLETE_REVERIFIED` | Immutable `2.0.0-pre.1` and `2.0.0-pre.2` are unchanged; D-116-authorized `2.0.0-pre.3` has a complete 18-artifact import manifest. All three snapshots pass all 54 sizes/SHA-256 values, exact inventories, 12 authoritative hashes, and 21 imported Draft 2020-12 schema checks. |
| Stage 2/16 implementation-decision record | `COMPLETE`; D-116 accepted | ADR-0001 through ADR-0123 are recorded. ADR-0113/policy v9 is `REJECTED_FAIL_OPEN_PREDECESSOR`; ADR-0114/policy v10 and ADR-0115/policy v11 are immutable incomplete predecessors. ADR-0116 accepts the pre-freeze warm-up bootstrap in protocol pre.3; ADR-0117/policy v12 remains the durable-pilot predecessor. ADR-0118 through ADR-0122 preserve earlier runtime/transaction boundaries. ADR-0123 prospectively fixes only the D-122 action-time terminal-schema binding defect and issues no authority. D-099..D-108 decision/evidence bytes remain hash-preserved. |
| Stage 3 build/CI foundation | `COMPLETE_REVERIFIED` | ADR-0022, constrained offline inputs, dual compiler/library development/release presets, lint, sanitizer, metadata, package, and pinned self-hosted CI foundations freshly pass Stage 16. |
| Stage 4 protocol/configuration model | `COMPLETE_LOCAL` | ADR-0023 typed records now read all three immutable versions, emit `2.0.0-pre.3`, require the D-031 field from pre.2 onward, reject mixed graphs, preserve `JCS-I64-v1`, and expose the Stage 12/14 semantic seam. |
| Queue implementation | `COMPLETE_LOCAL` | ADR-0024 fixes distinct independent ring and linked/recycler adapters, exact release/acquire, fixed-arena refinement, source-hashed provenance, layout/lock-free probes, and correctness suites. GNU Binutils 2.46 and LLVM 22.1.6 release disassembly/mutant checks pass and both instruction views were reviewed. |
| Workload construction | `COMPLETE_LOCAL` | ADR-0025 through ADR-0028 fix the deterministic stream, unbiased permutations, payload/mixer/integrity grammars, event/node layouts, and five package mechanisms. Known-answer/property/corruption/no-allocation and dual-disassembler checks pass. |
| Schedule generation | `COMPLETE_LOCAL` | ADR-0029's offline Decimal80/Philox suite, external u64be artifact, imported envelope, derivation record, immutable C++ decoder, namespace/common-family validation, and failure/golden/corruption matrices pass. |
| Timing system | `COMPLETE_SOFTWARE`; platform gate open | `cpu_prefetch_timing` implements D-009's selected reader, exact conversion, producer/consumer boundary capture, offline equations, qualification evaluators, no-correction diagnostics, and dual-disassembler/mutant audit. Q13 selects pair inputs, but no full pair-specific dynamic qualification or before-block evidence exists. |
| Platform layer | `Q15_R_OPERATIONAL_RELEASE_SELECTED_NO_AUTHORITY`; operational stand gate open | Q15-R-P3/ADR-0065 selects clean commit `c8b69ab` and archive SHA-256 `8e8ad6d781b2bffadcfc10cf3b12d5666c7a1d4c7d7e291d7318a19503e6ab01` as release evidence only. The successor resolves that group; actual trust anchor/roles/custody/signatures/prestate and every real PMU/affinity/NUMA/MSR operation remain open. |
| Lifecycle/controller | `Q15_R_FIXED_GRAPH_IMPLEMENTED_LOCAL_NO_AUTHORITY` | ADR-0048 preserves unbounded scientific worker polling. ADR-0057/0059 add a separate 15-step qualification graph, u64-max pre-start poll limits, 60-second independent start-watchdog requirement, finite resource bounds, first-failure stop, partial-prefix retention, and no retry. Fake failure injection and GNU/LLVM retry-mutant audits pass; no controller ticket can be minted from the no-authority CLI. |
| Raw storage/integrity | `COMPLETE_LOCAL`; operational gate open | `cpu_prefetch_storage` implements the accepted codec, bounded private streams, immutable envelopes/integrity records, checked budgeting, no-replace two-copy local publication, recovery-only reopening, and partial finalization. Real domains/custody, run-plan capacity, residency, and recovery evidence remain Phase 16 gates. |
| Reconciliation/run gates | `COMPLETE_LOCAL`; concrete evidence open | `cpu_prefetch_reconciliation` performs exact run-level reconciliation/gates, while `Stage14CrossRecordSemanticValidator` resolves seed catalogs, active complete-block pool, precision counts, access chronology, replacement lineage, and budget. Final acceptance still requires concrete frozen inputs and both passes. |
| Stage 13 calibration framework | `COMPLETE_LOCAL_SYNTHETIC`; stand gate open | Exact service/ring evaluators, preallocated acquire tracing, the guarded offline matrix estimator, five schemas, append-only records, invalidation, and synthetic C++/Python/schema tests pass. No duration, run plan, capacity, seed, exposure, stand evidence, authority, `mu_ref`, load, `d2`, feasibility freeze, or platform output was supplied or invented. |
| Stage 14 block/access orchestration | `COMPLETE_LOCAL_SYNTHETIC`; freeze/custody inputs open | `cpu_prefetch_orchestration` proves/generates exact 180-cell blocks and pools, pins 7/20/270/540/54 families and count equations, validates role-aware sealing/amendments, and authorizes only full role-preserving replacements within budget. No final count, seed, namespace, authority, budget, stand plan, access, or outcome was created. |
| Stage 15 offline analysis | `COMPLETE_LOCAL_SYNTHETIC`; production adapter/evidence open | `cpu_prefetch_analysis` admits only validated immutable synthetic-profile artifacts, independently verifies reconciliation and gates, forms complete blocks, implements exact inverse-ECDF estimands and separate complete-block max-T families, enforces H3 access chronology, and emits zero-self-hashed canonical plus human reports marked `SYNTHETIC_KNOWN_ANSWER_ONLY` and explicitly containing no empirical findings. No production input or empirical outcome was consumed. |
| Measurement system | `V3_LOCAL_NOT_EXECUTION_AUTHORIZED` | `cpu_prefetch_runner_core` implements strict 21-kind v3 admission and corrected wait/drain semantics. The sealed measurement candidate remains immutable and unprivileged. Q15-S1 adds only a separate fixed-scope qualification executable; it is not in the candidate and grants no authority. |
| Q15-P0 local verification | `COMPLETE` | GCC and Clang/libc++ development and release matrices pass 216/216 each; both ASan/UBSan matrices and GCC TSan pass 216/216; Clang/libc++ TSan passes its applicable 214/214. Full 73-file static analysis, formatting, schemas, immutable protocol hashes, release policy, dependency/license, CI, and all dual-disassembler generated-code gates pass. No stand or MSR operation occurred. |
| Q15-P0 candidate release | `COMPLETE_NO_AUTHORITY` | Clean revision `693f00b3878ed027dc09aea7916f149874fb12a1` produced `STAGE17-PILOT-CANDIDATE-BUNDLE-v1`; archive SHA-256 is `f94bb6922899caba24c26910bd1ba63018425d056fa5fd8282d1098415b8ace1`. Outer/internal hashes, 94-file clean extraction, and both nonprivileged self-tests pass. Its manifest denies dynamic, pilot, confirmatory, and measurement execution authority. |
| Exact Q15 preparation | `D104_LOCAL_EXECUTOR_PREPARED_NO_ACTION_AUTHORITY` | D-099 evidence remains the immutable identity predecessor. The fixed P4-R-C executor separates collection and result review, validates exact custody/release/hash inputs, uses create-exclusive outputs, retains bounded partial failure evidence, and has no target-private-key path. No stand mutation occurred. D-098 still retains three null P5 inputs. |
| P4-R-C predecessor decisions | `D104_HISTORICAL_NO_AUTHORITY; D105_D108_PRESERVED_PROPOSED_NOT_ACTIVE_PILOT_GATE` | Clean commit `dc643df` binds historical executor SHA `0b7e2f1c...`; the current hermetic successor is separately hash-bound by ADR-0104. D-099 did not capture remote Python/`dd`/tar runtime identity, so the old action still rejects. D-105..D-108 SHA `6d753cee...` remains unchanged with all selections/action inputs null and is not silently accepted. |
| Stage 17 operational authorization | `D120_D121_D122_STOPS_PRESERVED; D123_SOFTWARE_REQUIRES_FRESH_RELEASE_AND_AUTHORITY; EXTERNAL_INPUTS_REQUIRED` | D-120 remains the typed pre-marker cardinality stop. D-121 remains the marker-only post-marker stop. D-122 reached T1 but stopped before marker/transport when action-time revalidation selected an inherited receipt schema binding. ADR-0123 preserves that empty-output transaction with a typed no-retry blocker and binds preflight policy v14/attempt v10/executor v12 plus operational policy v18/journal v16/controller v8/CLI v10. The D-123 regression persists and reloads T1, proves current terminal schemas v10/v7/v8/v3/v7, and creates no marker or transport. A fresh clean release and separately issued finite S17-EXT-001 are required; no D-120/D-121/D-122 transaction may be retried. Q15/Q16/pilot still require ordered real evidence and separate authority. Checked-in state remains 0 resolutions, 0 transitions, ten missing, `action_ready=false`, `pilot_ready=false`, `stand=NOT_ACCESSED`. An exhaustive real search of this development environment found no recoverable D-120/D-121/D-123 blocker-receipt evidence anywhere. ADR-0124 (accepted) adds a fourth, mutually exclusive `no_predecessor_attestation` predecessor-evidence path binding real search-evidence bytes rather than inventing missing predecessor bytes; the three-blocker path is unchanged. ADR-0125 (accepted) wires this additively into policy successor v19 (`cli_v11`, `semantic_verifier_v19`, `state_journal_v17`, preflight `semantic_verifier_v15`) without touching policy v18's accepted closure. ADR-0126 (accepted) finds and fixes the real remaining gap -- v19's closure still bound the unchanged executor, whose action-time call site named a function the new preflight verifier never defined -- adding `evaluate_s17_ext_001_action_readiness_v15`, executor `v13`, a second preflight-plan policy successor (v15), and operational policy successor v20. `stage17-no-predecessor-attestation-check` and `stage17-executor-v13-action-readiness-check` prove both branches resolve through the real CLI-to-journal-to-executor chain. A real owner-authored `no_predecessor_attestation` record exists, bound to a real documented search. `stage17-operational-successor-check` still reports `semantic_policy=v18; preflight_policy=v14; controller=v8` as current; v19/v20 are tested successors, not yet promoted -- a separate decision. A new `STAGE17-PILOT-CANDIDATE-BUNDLE-v5` profile (additive; v1-v4 unchanged) seals policy v20/preflight-policy v15/executor v13 from clean revision `05035ce`; archive SHA-256 `1773b5db196f54520f197af19fe6a20f643d577b880cc47a8aa3935bf6f1a3b6`; clean-extraction validation (1136 files) and both nonprivileged self-tests pass; its manifest denies dynamic, pilot, confirmatory, and measurement execution authority. No stand, SSH, or credential access occurred. |
| Stage 16 software verification | `COMPLETE` | Both compiler/library development and release matrices pass 187/187; sanitizer matrices pass 187/187, 187/187, 187/187, and applicable 185/185; strict component codegen, static/format/schema/provenance/dependency/CI checks, synthetic dispositions, reproducible bundle, clean extraction, and nonprivileged self-tests pass. ADR-0042 and the readiness report bind the evidence boundary. |
| Stand preflight | `COMPLETE_INVENTORY_ONLY_NOT_QUALIFIED` | The exact bundle and 72-file internal inventory passed on `xeon-cpu-fetch`; smoke, self-test, and the collector ran as `nobody:nogroup`. Snapshot `STAND-PREFLIGHT-XEON-CPU-FETCH-20260822-01` observes two packages/two NUMA nodes and retains seven blockers. Inventory SHA-256 is `f3bb301c77918c0287c8a287e3915f5d68929684eece660464c69f62770ac94b`; the sidecar-publication failure and recovered checksum are preserved. |
| Pilot | `BLOCKED_EXTERNAL_INPUTS_REQUIRED` | D-116/ADR-0116 and protocol pre.3 resolve the first-pilot warm-up cycle without authorizing execution. The authoritative catalog retains ten unresolved operational inputs, including real release/custody bytes, qualification, calibration, plan, storage, and authority evidence. Production pilot admission remains fail-closed until they are admitted in order. |
| Confirmatory execution | `PROHIBITED` | Pilot outputs and later freeze records, budgets, authorities, and sealing proof are absent. |

## Stage 4 products

- `cpu_prefetch_protocol`, with exact-value JSON, opaque IDs, typed hashes,
  all registered enums, and typed schedule/raw/join/integrity/manifest/block/
  failure/freeze/amendment/platform record families;
- `ScientificConfiguration`, which is immutable after validated construction;
- `Stage4SemanticValidator` for record-local arithmetic, lifecycle, factorial,
  access-record, and requested/verified-state rules;
- `CrossRecordSemanticValidator`, with the run-level Stage 12 implementation
  complete and the Stage 14 block/replacement/access implementation consumes the
  same versioned seam;
- imported-schema validation for all seven Draft 2020-12 schemas, with 17
  positive and 15 negative fixtures;
- C++ unit/property tests for exact rates and integers, stable error paths and
  categories, partial failures, valid `FULL`, low `N_eff`, accepted ordinals,
  joined timestamps/equations, exact 180-cell original/replacement blocks, all
  six H3 contexts, unseal evidence, version/enum rejection, and round trips;
- shared C++/Python `JCS-I64-v1` fixtures for integer boundaries, RFC binary64
  forms, escaping, and UTF-16 key order;
- ADR-0023 and synchronized architecture, data-flow, model, test, risk,
  traceability, plan, README, package, and CI records.

Stage 4 introduced no queue behavior. The Stage 5 operations below execute only
in correctness tests; no performance measurement or placeholder scientific
result is emitted.

## Stage 5 products

- `cpu_prefetch_queue`, with direct final ring and linked/recycler adapters;
- contiguous ABI-pointer-width atomic ring slots and separate modulo cursor
  ownership lines;
- exactly `C+1` linked nodes, supplied permutation, release/acquire successor
  publication, and a separate bounded SPSC atomic-pointer recycler;
- explicit `QueueCapacity` and `CacheLineBytes` inputs with no platform default,
  compile/runtime pointer-width/lock-free rejection, and runtime layout reports;
- machine-readable provenance records binding paper/version, official-artifact
  status, no source reuse, no-license status, source SHA-256 values,
  adaptations, atomic mapping, claims, refinement, and codegen status;
- abstract FIFO, boundary, wrap, rollover-assumption, exact node-cycle,
  one-attempt, phase-suspension, fault-detection, RapidCheck, and concurrent
  stress tests;
- ADR-0024 and the written happens-before/linearization/fixed-arena refinement
  record in `docs/QUEUE_CORRECTNESS.md`.

No queue operation records time/rate or consumes a schedule. No measurement
loop, platform control, platform prefetch instruction, or empirical output
exists.

## Stage 6 products

- `cpu_prefetch_workload`, with independent Philox4x32-10, OpenSSL 3
  HMAC-SHA-256 derivation, and explicit purpose domains;
- base-page-aligned, fully touched one-line event storage with immutable index,
  payload, and padding, strong record/logical-sequence/accepted-ordinal types,
  and no pointer identity serialization;
- unbiased cyclic event order, deterministic complete `C+1` node order,
  within-arena closure deltas, and exact content/order/delta SHA-256 inputs;
- exact footprint calculation and three protocol working-set selectors over
  explicit cache facts and candidates, with no host fallback;
- five concrete static package policies `R0`, `R1`, `R2`, `L0`, and `L1`, exact
  fake-emitter target tests, and no default platform encoding or `d2`;
- fixed branch-free private consumer mixer, a 10,000-cycle post-preparation
  allocation hook, and GNU/LLVM workload generated-code checks/mutant;
- ADR-0025 through ADR-0028 and
  [`docs/WORKLOAD_CONSTRUCTION.md`](docs/WORKLOAD_CONSTRUCTION.md).

## Stage 7 products

- `tools/generate_schedule.py`, a standalone Python 3.14 generator for the
  exact ADR-0029 Decimal80/Philox suite with no implicit scientific inputs;
- append-only external `SCHEDULE-ABS-U64BE-v1` bytes, imported-schema schedule
  envelope, and immutable implementation-owned derivation record;
- `cpu_prefetch_schedule`, whose decoder validates the complete suite,
  derivation/runtime binding, byte/count/order/horizon invariants, and all
  artifact/decoded/envelope/derivation hashes before exposing immutable ticks;
- explicit warm-up, calibration, pilot, H3 training, H3 validation, H1/H2
  supplemental, and diagnostic roles with disjoint child namespaces and exact
  common-schedule-family matching;
- direct and integrated Philox/decimal goldens, C `decimal` versus `_pydecimal`
  parity, byte-for-byte reproduction, schema/canonical round trips,
  malformed/overflow/publication negatives, and an API-level outcome-
  independence test;
- [`docs/SCHEDULE_GENERATION.md`](docs/SCHEDULE_GENERATION.md) and the
  implementation-owned derivation schema under `config/schemas/`.

## Stage 8 products

- `cpu_prefetch_timing`, with the compiler-fenced vDSO
  `CLOCK_MONOTONIC_RAW` reader, checked absolute-nanosecond construction, exact
  relative-picosecond conversion, and raw-plus-derived in-memory samples;
- static producer and consumer capture for `a,b,c,u,p,r^e,v,q,r^d,f`, with
  accepted-only `p`/ordinal, no row for empty dequeue, and fail-closed partial
  observation handling;
- ring and linked queue boundary observers that place `p` immediately before
  release publication and `q` immediately after successful acquire observation
  and before L1 prefetch/reuse/action;
- offline identity/order validation and exact joined-record equations, with
  additive end-to-end components separated from nested diagnostics;
- exact static, per-core, and bidirectional three-window D-009 qualification
  evaluators whose accepted counts cannot be satisfied by short diagnostics;
- explicit uncorrected overhead summaries and no corrected output surface;
- GNU/LLVM reader and all-five-package generated-code checks with moved-p,
  moved-q, missing compiler fence, hardware fence, wrong clock, and forced
  syscall source mutants;
- [`docs/TIMING.md`](docs/TIMING.md), which records exact semantics and the
  remaining explicit-pair/platform gate.

## Stage 9 products

- `cpu_prefetch_platform`, with separate inventory, capability, request
  validation, apply, independent verify, restoration, and manifest operations;
- a Linux read-only provider for logical CPU/core/package/SMT/NUMA/cache and PCI
  locality plus CPU, page, kernel, microcode, firmware, power/environment,
  compiler, and standard-library observations;
- strict explicit `NEAR`/`FAR` non-SMT pair validation, producer-home shared
  storage, worker-local private buffers, and exact base-page rules, with Stage C
  placement/page choices rejected;
- typed requested controls for affinity/actual CPU, memory/residency/pages,
  governor/frequency/turbo/C-state/SMT/interrupt/isolation, HW prefetch,
  clocksource, and build/platform provenance;
- dry-run that never invokes an actuator, injected external actuation only,
  mandatory pre-state, fresh independently identified exact readback, stale
  snapshot/epoch rejection, and reverse-order restoration with retained partial
  failures;
- deterministic `LINUX-PLATFORM-EVIDENCE-v1` rich manifests and a separate
  exact `platform.schema.json` projection, both with explicit content identity;
- 12 platform tests covering topology, placement, sibling/NUMA/policy faults,
  capability/authority, dry-run/apply/readback disagreement, stale evidence,
  partial restoration, manifest completeness/partial failure/schema loading,
  and safe development-host inventory;
- [`docs/PLATFORM_CONTROL.md`](docs/PLATFORM_CONTROL.md) and an expanded
  read-only [`docs/STAND_RUNBOOK.md`](docs/STAND_RUNBOOK.md).

No privileged command, MSR access, service change, boot change, affinity
change, NUMA binding, governor/frequency change, or hardware-prefetch change
was executed on the current host.

## Stage 10 products

- `cpu_prefetch_lifecycle`, with a 16-phase internal graph projected onto the
  unchanged eight-value imported lifecycle enum and an exhaustive legal-edge
  table;
- transition records carrying monotonic sequence/time, actor, reason, exact
  protocol projection, and explicit append/retain/absence consequences;
- deterministic preparation and warm-up evidence with distinct typed schedule
  and namespace IDs, complete preallocation/verification, stopped arrivals,
  drain, barrier, and no ambiguous continuation;
- a replaceable logical-reset backend plus exact ring/linked reset verifier
  that preserves allocation, mapping, data home, permutation, and payload;
- a two-worker start barrier publishing one explicit origin, checked deadline
  arithmetic, exactly one producer backend attempt per due arrival, continuous
  consumer polling, and no outcome-derived schedule/retry path;
- `ARRIVALS-FINISHED-U32-RELEASE-ACQUIRE-v1`, with explicit cache-line input,
  compile/runtime lock-free evidence, producer release publication, consumer
  acquire observation, and drain-to-empty;
- explicit start/measurement/drain watchdog and cancellation failures with
  actual partial counts, plus recovery records only after finalization;
- 24 focused tests covering all state pairs/failure phases, early/partial
  artifacts, warm-start faults, empty/`FULL`/partial execution, start and
  publication races, backlog drain, causal failure attribution, watchdogs, and
  100 deterministic varied-scheduling histories; and
- [ADR-0031](docs/decisions/0031-stage10-lifecycle-and-termination-mapping.md)
  plus [`docs/LIFECYCLE.md`](docs/LIFECYCLE.md).

No scientific queue run, latency/throughput comparison, platform mutation, or
pilot was performed. Fake schedules, clocks, queues, storage, and scheduling
are software-correctness evidence only.

## Stage 11 products

- `cpu_prefetch_storage`, with 64-byte-aligned producer-private and
  consumer-private fixed-capacity streams whose owning worker explicitly
  initializes and first-touches every reserved byte before release;
- exact `RAW-OBS-U64LE-LP-RUNID-v1` producer, consumer, and compatibility-only
  joined codecs with literal UTF-8 run IDs, zero padding, little-endian u64
  words, raw nanoseconds, relative picoseconds, strict flags, and fail-closed
  external decoding into Stage 4 logical rows;
- a static `CapturingObservationBackend` connecting Stage 8 captures to Stage
  10 one-attempt calls, with row commit before success and sticky overflow as
  measurement failure;
- canonical phase/integrity reports and imported raw envelopes plus a separate
  versioned copy ledger carrying exact algorithm IDs, hashes, counts,
  completeness, domains, URIs, and independent readback results;
- checked per-run and plan-wide budgets for actual/conservative hot bytes,
  page-rounded mappings, one temporary copy, two durable raw copies, two
  joined-derived copies, metadata, and explicit reserve/available capacity;
- a Linux local append-only correctness backend using unique run directories,
  exclusive staging, checked writes/sync, streaming SHA-256 rereads, atomic
  no-replace publication, two explicit domain IDs/roots, and a fresh-process
  recovery-only mode that cannot publish new objects;
- crash-aware finalization that publishes only streams actually present,
  retains partial evidence, never emits joined data, and never upgrades
  storage completeness into scientific validity; and
- format/golden/corruption/boundary/no-allocation/concurrency/large-stream,
  store/fault/recovery/finalization, schema, sanitizer, static-analysis, and
  dual-disassembler tests documented in [`docs/STORAGE.md`](docs/STORAGE.md).

Stage 11 itself performs no reconciliation or gate evaluation; Stage 12 now
consumes its immutable outputs offline. No performance measurement or
benchmark result was implemented.

## Stage 12 products

- immutable `2.0.0-pre.2` protocol import and ADR-0034, with pre.1 unchanged;
- version-aware typed manifests with required exhaustive blocker arrays,
  `BLOCKED_MULTIPLE`, legacy readability, and mixed-graph rejection;
- `cpu_prefetch_reconciliation`, exact producer logical/accepted sequence and
  k-th consumer join, Stage 6 mapping checks, and all-or-nothing Stage 8 interval
  derivation;
- canonical `cpu-prefetch-join-audit/1` passed/failed documents and Draft
  2020-12 schema;
- independent lifecycle, validity, join, count, zero-loss, effective-tail,
  block-completeness, access, and estimability evaluation with mandatory
  invalidating failure evidence;
- run-level cross-record resolution for hashes, sources, raw/joined equality,
  schedule/count consistency, failure links/evidence, exact regenerated audit
  bytes, duplicate identities, and phase/integrity checks;
- deterministic unit/fault/property coverage for loss at every position,
  duplication, reordering, malformed ordinals, repeating indices, mapping and
  timestamp corruption, `FULL`, low `N_eff`, pending external evidence, and
  all five simultaneous blockers; and
- [`docs/RECONCILIATION.md`](docs/RECONCILIATION.md).

All fixtures are synthetic and produce no empirical performance claim.

## Stage 13 products

- `cpu_prefetch_calibration`, with exact checked rational throughput,
  prospective service/ring plans, immutable run-evidence relationships,
  mandatory owner/authority/budget evidence, complete 60-cell/six-context
  validation, per-run validity/source decisions, conservative minima/tails,
  and explicit `NOT_EVALUATED`/`INELIGIBLE` results;
- a calibration-only ring observer immediately around the existing acquire
  load, plus explicit-capacity preallocated demand/issue traces in which FULL
  and empty remain retained but never advance issue cadence;
- `tools/calibration_statistics.py`, with exact run-cluster weights, accepted
  `180*5` Hoeffding allocation, guarded upward Decimal arithmetic, complete
  prospective-run/exposure and candidate-bound global-ladder validation,
  per-probe source decisions, canonical zero-self hashing, append-only
  publication, and material-identity invalidation;
- five implementation-owned Draft 2020-12 schemas for plans, service results,
  ring results, feasibility results, and freezes;
- ADR-0039 and [`docs/CALIBRATION.md`](docs/CALIBRATION.md), which record the
  concrete profile and external-input boundary; and
- synthetic/fake exact-answer, direct/reference-vector, fault, schema,
  canonical, and overwrite tests. No stand calibration artifact exists.

## Stage 14 products

- `cpu_prefetch_orchestration`, with a typed role namespace registry,
  immutable seed catalog, deterministic two-level Stage A block generator,
  exact factorial/ordinal/whole-plot/pool validator, and canonical block ID/hash
  profile;
- fixed H1/H2/H3 registries and a checked prospective precision evaluator for
  `R_H1`, `R_H2`, `R12`, `Rtrain`, `Rval`, `Rtotal`, and `Nruns`, with no
  outcome-based sizing input;
- an append-only access ledger for the exact imported chronology, six stable
  H3 contexts, complete role block sets, the complete `TRAINING_OPEN`
  family/count/input freeze, predecessor/source hashes, block roles/namespaces,
  authority segregation/evidenced overlap, state-preserving amendments, and
  fail-closed outcome-access decisions; selection payloads and replacement
  budgets are bound by exact hashes;
- a full-block replacement decision requiring retained invalid run/failure,
  exact authorization/budget lineage, new identity/ordinal/subspace/order, role
  preservation, and explicit unresolved stop at `R_replacement_max`;
- `Stage14CrossRecordSemanticValidator` for active-pool, precision, access,
  replacement, and budget graphs behind the Stage 4 seam;
- ADR-0040 and [`docs/ORCHESTRATION.md`](docs/ORCHESTRATION.md); and
- synthetic deterministic/property/fault/schema tests. No block was executed,
  no sealed artifact was opened, and no final freeze input was invented.

## Stage 15 products

- `cpu_prefetch_analysis`, with immutable artifact/config hashing, strict
  protocol/schema/format admission, exact or previously proven Stage 12
  reconciliation, independent validity/zero-loss/tail gates, and a deliberate
  synthetic-only Stage 15 input profile;
- exact weighted inverse-ECDF p50/p90/p99/p999 and conditional p9999
  estimands, run diagnostics, the 40-column balanced Stage A model, and direct
  algebraically equivalent forms of all registered H1/H2/H3 contrasts;
- complete-temporal-block Philox bootstrap with sample covariance,
  studentization, separate two-sided H1 seven-contrast and H2 twenty-contrast
  max-T families, and one-sided H3 validation over the pre-sized 540 family;
- deterministic H3 selection over all 270 training differences in six stable
  contexts, fixed tie order, immutable zero-self-hashed selection freeze, and
  exactly 54 reported selected-minus-alternative validation comparisons after
  an authorized Stage 14 unseal;
- strict rejection of mixed versions, bad hashes, invalid joins, incomplete
  evidence, incomplete active blocks, cell repair, undocumented filtering,
  unauthorized outcomes, and over-budget replacement graphs; valid `FULL` and
  genuine low-tail runs are retained as blocked rather than invalidated;
- canonical machine and human reports containing software/config/source/output
  identities, binary64 bit encodings, versioned 14-stage receipts, the machine
  label `SYNTHETIC_KNOWN_ANSWER_ONLY`, and explicit human no-empirical-findings
  language; and
- ADR-0041 and [`docs/ANALYSIS.md`](docs/ANALYSIS.md). Synthetic fixtures are
  correctness evidence only. Stage 15 created no calibration, pilot,
  confirmatory, or empirical artifact.

## Q15-P0 fresh local verification

| Check | Result |
|---|---|
| GCC 16/libstdc++ development and release matrices | `PASS`: 216/216 tests in each |
| Clang 22/libc++ development and release matrices | `PASS`: 216/216 tests in each |
| GCC and Clang ASan/UBSan | `PASS`: 216/216 tests in each; zero findings; LeakSanitizer remains disabled under the managed ptrace boundary |
| GCC TSan | `PASS`: 216/216 tests; explicit queue concurrency stress passes; zero findings |
| Clang/libc++ TSan | `PASS`: 214/214 applicable tests; zero findings; the two documented allocator-hook tests pass in every applicable matrix |
| Formatting and static analysis | `PASS`: full formatting inventory and all 73 C++ translation units; the qualification CLI exception boundary was corrected during review |
| Protocol/schema/policy checks | `PASS`: two immutable snapshots, 36 artifacts, eight authoritative hashes, 14 imported plus 19 implementation schemas after the D-052 contract schema; runner v1/v2/v3, Q15-P0, split Q15, and contract mutation fixtures pass; no authority issued |
| Release generated code | `PASS`: queue, workload, timing, storage, exact-one-`PAUSE`, and ten-operation combined runner pass GNU/LLVM rules and registered mutants |
| Candidate fail-closed gate | `PASS_EXPECTED_REFUSAL`: every strict generated-code prerequisite passes, then `pilot-candidate-bundle` rejects the uncommitted tree because it is not an exact clean revision |

This matrix is repository-local correctness evidence. It contains no stand
access, MSR operation, dynamic qualification, calibration, pilot, or empirical
result.

## Q15-S1 fresh local verification

| Check | Result |
|---|---|
| GCC development integration | `PASS`: 227/227 tests after D-052 |
| Q15 fixed-adapter/tool/split-record/bundle/contract label | `PASS`: 11/11 under development/release GCC, development/release Clang/libc++, both ASan/UBSan matrices, and both TSan matrices |
| Split authorization policy | `PASS`: one historical record plus four current execution positives, one superseded omnibus-Q15 negative, nine general negatives; two Q15 positive fixtures, ten negatives, and two blocked non-authorizing preparations |
| Protocol/schema/canonical/document/dependency/CI/format checks | `PASS`: immutable protocol hashes unchanged; 19 implementation schemas; 122 Markdown files/246 local links; 22 dependency records; four pinned CI uses |
| Static analysis | `PASS` for the three new Q15 translation units; the full repository aggregate remained silent and did not terminate during the bounded fresh run, so it is explicitly `INCONCLUSIVE`, not passed |
| Qualification-tool bundle policy/seal | `PASS`: one synthetic positive and 24 negative profile cases; D-052 contract passes one positive and 18 negative cases; the clean no-authority seal is authorized only after the single commit; no authority is created |

This verification used fake file operations and pure self-tests only. It made no
stand connection, device open, MSR read/write, dynamic qualification,
calibration, pilot, or confirmatory observation.

## Q15-S2 fresh local verification

| Check | Result |
|---|---|
| GCC development integration | `PASS`: 235/235 tests |
| Q15 focused matrix | `PASS`: 19/19 under GCC/libstdc++ and Clang/libc++ development, both ASan/UBSan presets, and both TSan presets; zero findings |
| D-053 deterministic/integrity tests | `PASS`: seven C++ tests pin key `2a805cfaa4038e43`, eight-line order, 512-byte buffer SHA-256, exact cycle/closure, corruption rejection, and H0/H1/fault/multiplex classification |
| Contract/profile policy | `PASS`: D-052 remains one positive/18 negative; D-053 is one positive/10 negative; no authority flag is enabled; the future no-authority bundle profile is one positive/28 negative |
| Release generated code | `PASS`: GCC and Clang each pass GNU Binutils 2.46 and LLVM 22.1.6; each accepted counted body has one static demand-load site and no call/prefetch/fence/system operation; extra-load and prefetch mutants are detected |
| Protocol/schema/document/format/static checks | `PASS`: immutable snapshots remain 36/36 artifacts with eight authoritative hashes; 14 imported plus 20 implementation schemas; 123 Markdown files/248 local links; full C++ formatting and static-analysis inventories pass |
| Release/bundle/authority | `COMPLETE_NO_AUTHORITY`: one clean exact D-053 commit and a clean Q15 qualification-tool bundle are the local handoff; the bundle manifest and sidecar bind their exact identities. No executable command authorization, Q15-R/Q15-W, stand access, or dynamic evidence was created. |

All Q15-S2 tests are local/synthetic correctness evidence. No stand connection,
PMU/perf event, MSR read/write, privileged control, calibration, pilot, or
confirmatory operation occurred.

## Q15-S3 fresh local verification

| Check | Result |
|---|---|
| GCC and Clang/libc++ development Q15 suites | `PASS`: 37/37 focused tests under each finalized interface |
| GCC and Clang ASan/UBSan final Q15 suites | `PASS`: 36/36 each; zero findings; the unchanged long clock case had already passed both full sanitizer matrices |
| GCC TSan final Q15 suite | `PASS`: 36/36; zero findings; the unchanged long clock case had already passed the full matrix |
| Clang/libc++ TSan final applicable Q15 suite | `PASS`: 35/35; zero findings; the unchanged long clock case had already passed, and the global-allocation-override no-allocation executable is inapplicable because it conflicts with Clang TSan allocator interceptors |
| Fake/session/collector/no-allocation coverage | `PASS`: exact PMU request and lifecycle, memory-preparation order, same-buffer state transitions, peer/hash/expiry/disconnect failures, bounded framing, seven distinct observation-derived collectors, and zero counted-region allocation |
| Release generated code | `PASS`: GCC and Clang each pass GNU Binutils 2.46 plus LLVM 22.1.6 traversal and counter-boundary audits; registered extra-work mutants are rejected |
| Static analysis and formatting | `PASS`: all ten changed Q15 translation units/tests/probes have no user-code diagnostics; full formatting inventory passes |
| Protocol/schema/document/profile policy | `PASS`: 2 immutable snapshots/36 artifacts/8 authoritative hashes; 14 imported plus 108 implementation schemas; 193 documents/431 links; dynamic profile has 7 collectors/4 negative mutations; future bundle profile has 1 synthetic positive/33 negatives |
| Release/bundle/authority | `COMPLETE_NO_AUTHORITY`: one clean exact Q15-S3 commit and a clean qualification-tool bundle are the local handoff; Git and the bundle manifest/sidecar bind their exact identities. No stand, PMU, affinity/NUMA, MSR, dynamic qualification, Q15-R/Q15-W, calibration, pilot, measurement, or confirmatory authority exists. |

All Q15-S3 and Q15-R-P1 evidence is local or synthetic. The fixed controller
is implemented and cleanly released as no-authority base evidence but is not
operationally enabled. Q15-R-P2 subsequently accepted D-061 through D-064 and
implemented only the repository-local trust-adapter seam and blocked setup
preparation. Q15-R-P3 now accepts the exact clean adapter-bearing no-authority
release as evidence only; actual stand setup/evidence and later exact signed
Q15-R approval remain separate gates. Q15-R is unauthorized.

## Q15-R decision/input preparation verification

| Check | Result |
|---|---|
| Decision/input record | `PASS`: D-057 through D-060 are accepted by Q15-R-P1 for repository-local implementation only; JSON SHA-256 `b99f6d07294c7505fba0cfee79bc425553e398be742280d71e3b467ee80739eb` |
| Protocol and schema | `PASS`: 2 immutable snapshots, 36 artifacts, 8 authoritative hashes, 14 imported and 27 implementation Draft 2020-12 schemas |
| Semantic negatives | `PASS`: authority escalation, role overlap, missing pointer probe, zero watchdog, and missing later issuance approval are rejected |
| Split preparation records | `PASS`: Q15-R/Q15-W records hash-bind the decision input, remain blocked, and cannot validate as authorization |
| Document integrity | `PASS`: 134 Markdown files and 272 local links |
| Authority | `NONE`: ADRs and local controller/setup artifacts exist, but no stand/account/key/PMU/MSR/dynamic/pilot/measurement authorization was created |

## Q15-R-P1 repository-local implementation verification

| Check | Result |
|---|---|
| Fixed controller | `PASS`: exact 15-step graph, one operation per step, first-failure stop, no retry/fallback, retained partial prefix, artifact/hash/count/frame/wall/session/CPU bounds, and exact authorization-core/detached-signature/verification-receipt trust binding |
| Fake and negative tests | `PASS`: admission, graph/role/custody/limit drift, independent signature, all 15 injected failures, malformed/duplicate/incomplete evidence, and output/resource bounds |
| Authorization/profile schemas | `PASS`: one synthetic authorization-v2 plus 12 negatives; controller and unapplied setup profiles plus 8 negatives; setup fields remain false/null/`NOT_EXECUTED` |
| CLI authority boundary | `PASS`: self-test and scope commands are pure; production-shaped entry refuses before opening authorization/signature paths |
| Generated code | `PASS`: GCC release function has 15 frozen source steps and one virtual operation call site under GNU Binutils 2.46 and LLVM 22.1.6; the two-call retry mutant is rejected by both |
| Primary/secondary development tests | `PASS`: 12/12 focused controller, CLI, authorization-v2, and profile tests under GCC/libstdc++ and Clang/libc++ |
| Sanitizers | `PASS`: 7/7 controller tests under GCC and Clang ASan/UBSan and TSan; zero findings |
| Full primary regression | `PASS`: clean-prefix GCC build and 266/266 CTest tests |
| Formatting/static analysis | `PASS`: complete formatting inventory and focused clang-tidy over all five changed C++ translation units/probes/tests; no user-code diagnostics |
| Protocol/schema/document/profile checks | `PASS`: immutable protocol hashes; 35 positive/32 negative protocol fixtures; 5 decision, 12 authorization-v2, 8 controller/setup-profile, and 43 no-authority-bundle negative cases; 22 dependency records; 134 documents/272 links |
| Release state | `SUPERSEDED_BY_VERIFIED_NO_AUTHORITY_RELEASE`: clean commit `a75bcdd0367d79f8ee0496c55edda74311c9ef7d` and v2 archive SHA-256 `48c460b008790e3b73aefbda94cacddaeb3c842622ca5bac5c763e50515ae035` now exist; no execution authority exists |

## Q15-R-P2 operational-prerequisite implementation

| Check | Result |
|---|---|
| Release binding | `PASS`: exact clean commit/archive/sidecar, 118-file internal inventory, manifest, SBOM, source, controller/tool binaries, and controller-codegen report are hash-bound |
| Decision state | `ACCEPTED_REPOSITORY_LOCAL_ONLY`: the proposal remains immutable; Q15-R-P2 acceptance and ADR-0061 through ADR-0064 freeze the selected options without granting a later phase |
| Trust boundary | `IMPLEMENTED_LOCAL_FAKEABLE_NO_AUTHORITY`: offline Ed25519 key policy, auditor-owned `0640` allowed-signers file, canonical independent receipt, fixed bounded FDs 3/4/5, no shell/setuid/root/arbitrary selector/OS backend |
| Setup commands | `PREPARED_NOT_EXECUTED`: 20 literal argv templates; three typed artifact tokens remain mandatory blockers; no package/network/delete/device/Q15 command exists |
| Access matrix | `PASS_STATIC`: all four roles by six targets, 24 stable probes and exactly 18 mandatory denials; real OS execution remains unauthorized |
| Rollback | `ACCEPTED_POLICY_NOT_EXECUTED`: ten non-deleting lock/chmod argv templates applicable only to the completed prefix, evidence retained, no full-prestate-restoration claim |
| Semantic negatives | `PASS`: acceptance widening, authority escalation, release/profile drift, stand private key, deletion, access widening, missing/reordered transaction IDs, and fabricated input resolution are rejected |
| Adapter functional tests | `PASS`: all 59 Q15-labelled GCC tests and all five focused Clang/libc++ adapter tests; descriptor failure, malformed snapshots, receipt/binding drift, and raw-hash drift fail closed |
| Sanitizers | `PASS`: all five focused adapter tests under GCC ASan/UBSan and GCC TSan |
| Formatting/static analysis | `PASS`: full format inventory and focused changed-unit Clang-Tidy; the bounded whole-repository static-analysis rerun was interrupted without a diagnostic and is not claimed as fresh P2 evidence |
| Documentation | `PASS`: 140 Markdown files and 296 local links after final consistency edits |
| Setup preparation | `BLOCKED_INPUTS_REQUIRED_NO_AUTHORITY`: exact 20/24/10 transaction identity is bound; all six operational input groups and every issuance/signature field remain null/unresolved |
| Authority | `NONE`: no stand access, account/key/path change, transfer/install, access probe, Q15-R/Q15-W, dynamic, calibration, pilot, measurement, or confirmatory authority |

## Q15-R-P3 operational-release selection and successor preparation

| Check | Result |
|---|---|
| Clean release | `PASS_NO_AUTHORITY`: commit `c8b69abf0c6aec7b740efe78d998a93545302a94`; archive SHA-256 `8e8ad6d781b2bffadcfc10cf3b12d5666c7a1d4c7d7e291d7318a19503e6ab01`; 4356358 bytes |
| Clean extraction | `PASS`: outer sidecar, 133-file internal inventory, exact manifest/SBOM/source/binary/library/report hashes, and five non-authorizing self-tests |
| Decision state | `D065_ACCEPTED_NO_STAND_OR_EXECUTION_AUTHORITY`: acceptance record SHA-256 `8b90ed2e6bf865b7df2b05aef7e18a8c7aeacac953b79baa7fb2ed7ea03dd167`; ADR-0065 records the byte-exact selection |
| Successor rule | `VERSIONED_RESOLVED_RELEASE_ONLY`: predecessor SHA-256 `a671fad5b45823a617140d9ee1f684235812daede0048fb67e1255ce74ecb057` remains immutable; successor SHA-256 `25ab86661f2a0ea1c92237aea06585e585bea9303f9309678e110978c7bd5338` resolves only release evidence |
| Remaining inputs | `FIVE_UNRESOLVED`: allowed-signers source, operational-release root, secondary-custody root, fresh stand-prestate artifact/hash, and actual allowed-signers artifact/hash/fingerprint |
| Semantic negatives | `PASS`: P3 acceptance has four negatives; successor has seven negatives covering authority, lineage, release drift, fabricated/missing inputs, transaction loss, and silent issuance |
| Repository checks | `PASS`: 14 imported plus 34 implementation schemas; 142 Markdown files/306 local links; formatting and diff checks clean |
| Authority | `NONE`: acceptance/successor preparation performs no stand, transfer/install, account/key, access-probe, Q15-R/Q15-W, PMU/MSR/affinity/NUMA, calibration, pilot, measurement, or confirmatory operation |

## Q15-R-P4-D acquisition-method implementation

| Check | Result |
|---|---|
| Decision state | `D066_D070_ACCEPTED_METHODS_LOCAL_NO_AUTHORITY`: ADR-0066 through ADR-0070 accepted; all five literal values remain null |
| Collector contract | `Q15-R-STAND-PRESTATE-COLLECTOR-CONTRACT-v1`: 25 exact absolute argv, fixed C/UTC environment, 30-second command timeout, 900-second external watchdog, bounded output/artifact, zero retries, stop-first partial preservation; packaging advances to v3 while v1/v2 verification remains compatible |
| Artifact integrity | Canonical `JCS-I64-v1`, complete raw stdout/stderr as lowercase hex, exact observation prefix, source/release/authorization/contract/binary/stand bindings, zero-self SHA-256 |
| Local evidence | Fake executor/clock only: GCC and Clang/libc++ release pass 14/14 each; GCC and Clang/libc++ ASan/UBSan and TSan pass 13/13 each; compiled commands exactly match the accepted JSON; complete, partial, absence, timeout/signal/spawn/output-limit, deterministic/canonical/hash, forged-state, and corruption cases pass; system collector not executed |
| Repository checks | `PASS`: 2 snapshots/36 immutable protocol artifacts/43 implementation schemas; 35 positive/32 negative schema fixtures; 52 no-authority bundle-profile negatives; 151 Markdown files/333 links; 22 dependency/license entries; format, full 97-translation-unit static analysis, and diff checks clean |
| Packaging state | `Q15-QUALIFICATION-TOOL-BUNDLE-v3 CLEAN_VERIFIED_NO_AUTHORITY`: commit `34da95d002e912069c959bfef8e88a23b4880cea`; archive SHA-256 `f45d25f4aa6bff56c39face088c46c4cccd21bfaf903c9c320100b561402ff3a`; 4642298 bytes; sidecar, 154-file internal inventory, clean extraction, manifest/SBOM/source/binary/library/codegen bindings, full 97-file static analysis, smoke, and preflight self-test pass |
| Future records | Exact P4-R and P4-K preparations are `BLOCKED...`, retain eight null inputs each, and are `NOT_ISSUED` |
| Authority | `NONE`: no stand/network/key/path/setup/access-probe/Q15-R/Q15-W/platform-control/calibration/pilot/measurement/confirmatory action |

## Accepted D-071 collector-release selection

| Check | Result |
|---|---|
| Decision state | `D071_ACCEPTED_NO_STAND_OR_EXECUTION_AUTHORITY`: proposal SHA-256 `89092ce9...`; Q15-R-P4-E acceptance SHA-256 `b4eec39a...`; ADR-0071 records the byte-exact selection |
| Successor effect | P4-R preparation v2 SHA-256 `f8c63d1f...` resolves only `CLEAN_COLLECTOR_SOURCE_COMMIT_ARCHIVE_MANIFEST_SBOM_BINARY_AND_CONTRACT_HASHES`; seven P4-R inputs remain null and P4-K remains unchanged with eight null inputs |
| Lineage | Predecessor P4-R SHA-256 `1925d9e8...` and P4-K SHA-256 `c56ae3dc...` remain immutable, unissued, and byte-preserved |
| Authority | `NONE`: D-071/Q15-R-P4-E authorizes no stand/path/transfer/install/collector/key/signature/Q15/platform/calibration/pilot/measurement action |

## Accepted D-072 through D-075 P4-R template contract

| Check | Result |
|---|---|
| Decision state | `ACCEPTED_REPOSITORY_LOCAL_TEMPLATE_FREEZE_NO_STAND_AUTHORITY`: immutable proposal SHA-256 `18c29f6f3710b061bcf593ad6615589a6b50c4bf28ebceb4bee3714702389604`; Q15-R-P4-F acceptance SHA-256 `ae879bd113939ee06fd3673c0f14d054d92d6c30c0162ffa6727d2a42973cb8c`; ADR-0072 through ADR-0075 accepted |
| Binding | Governance commit `f30036e31acc8ae036f2f31086d493eeb30db9d7`; immutable v3 archive SHA-256 `f45d25f4aa6bff56c39face088c46c4cccd21bfaf903c9c320100b561402ff3a`; P4-E/P4-R-v2/P4-K and reference inventory hashes preserved |
| Frozen literals | One create-exclusive non-operational stand staging tree; fixed capture ID; exact stdout/stderr/sidecar/receipt/review paths in `DEVELOPMENT-REPOSITORY-Q15-CUSTODY`; selected for unissued templates only and no path is created |
| Authority policy | Named operator, distinct custodian/auditor, root as bootstrap transport only, nonrenewable 1,800-second UTC window, accepted SSHSIG profile; all actual instants/key/fingerprint/signature/review hashes remain null |
| Execution graph | `Q15-R-P4-R-I` fresh read-only identity and mandatory stop/review, then later separate `Q15-R-P4-R-C` create-exclusive staging and one collector attempt. The original templates are hash-bound (`38223ea7...`, `22d4aa6f...`); D-099 separately completed P4-R-I, while P4-R-C remains unissued. |
| Failure behavior | Zero retry; 13 ordered transfer/verification actions; eleven stop groups; preserve complete/partial bytes; no delete, overwrite, reuse, cleanup, activation, or operational-root mutation |
| Verification | Proposal: Draft schema plus 15 negative mutations and optional local archive audit. Acceptance: 7 negative mutations. Split successor templates: Draft schemas, immutable hash/ADR bindings, exact commands/paths/graph/limits/rollback, and 12 negative mutations |
| Remaining inputs | D-099 supplies completed P4-R-I authorization/signature/transport/identity/review evidence only. A current P4-R-C successor has not been prepared or issued; P4-K predecessor remains byte-preserved. |
| Authority | D-072..D-075 grant `NONE`. D-099's consumed authority covered only four read-only observations and local capture/review. No path creation on the stand, transfer/extraction, stand self-test, collector execution, P4-R-C/P5/Q15-R/Q15-W, platform control, calibration, pilot, measurement, or confirmatory authority exists. |

## Completed D-099 P4-R-I identity gate

| Check | Result |
|---|---|
| Decision state | `COMPLETE_VALID_READ_ONLY_IDENTITY_REVIEWED_STOPPED_BEFORE_P4_R_C`; ADR-0099 accepted the explicit single-owner downgrade and one exact action |
| Authorization | Canonical 1,800-second authorization SHA-256 `def07da5...`; target-key SSHSIG SHA-256 `09a75c9...`; target fingerprint `SHA256:bOmXmBSxD0rBKid1AKOXQ25jIUjCOrijbM5sN18qLGM` |
| Observation evidence | Exactly four pinned-host commands returned zero with empty stderr; capture SHA-256 `774aca6...`; review SHA-256 `f01e143...`; complete evidence SHA-256 `afc31fc...` |
| Verification | Four Draft 2020-12 schemas, canonical hashes/sidecars/manifest, external public/signature evidence, semantic identity checks, executor self-test, and eight negative mutations pass |
| Boundary | No stand filesystem mutation, transfer, extraction, collector, platform control, or scientific action occurred. P4-R-C is a new exact gate and remains blocked. |

## Accepted Q15-R-P4-K-D policy and unissued templates

| Check | Result |
|---|---|
| Decision state | `ACCEPTED_REPOSITORY_LOCAL_POLICY_AND_UNISSUED_TEMPLATE_PREPARATION_ONLY`; D-076 through D-079 are recorded by ADR-0076 through ADR-0079 |
| Immutable lineage | Proposal SHA-256 `cf05bbfd...`; acceptance SHA-256 `11b9c357...`; predecessor P4-K SHA-256 `c56ae3dc...` remains unchanged with eight null inputs |
| Selected policy | New offline Ed25519 ceremony under later exact authority; logical domain `OWNER-OFFLINE-Q15-KEY-CUSTODY`; custodian `cpu-prefetch-q15-custodian`; split one-shot P4-K-A then independent P4-K-R; operator/1,800-second/JCS-I64/SSHSIG/distinct-auditor profile |
| Evidence boundary | The domain and custodian are logical identities only. Operational existence/control, ceremony tools/argv, custody evidence, bootstrap signer/trust, public paths/bytes/hashes/fingerprint, UTC instants, signatures, and reviews remain absent |
| Unissued templates | P4-K-A SHA-256 `7669a2f6...` retains 13 null input/output fields; P4-K-R SHA-256 `ae71ce73...` retains 9; neither is signed, issued, executable, or self-authorizing |
| Verification contract | Proposal 12 negatives; acceptance 10 negatives; successor templates 14 negatives; exact hashes, roles, split gates, one attempt/zero retry, bootstrap boundary, all-false operational authority |
| Fresh local verification | Focused targets and 2 CTests pass; aggregate qualification, 51 implementation-schema, 14 imported-schema/36-artifact protocol-integrity, 35-positive/32-negative fixture, canonical, 161-file/357-link document, and formatting checks pass; full development regression passes 302/302 |
| Authority | `NONE`: preparation does not authorize key/artifact/path/stand/signature/issuance/setup/Q15/calibration/pilot/measurement/confirmatory work |

## Accepted Q15-R-P4-K-A policy; bootstrap trust blocked

| Check | Result |
|---|---|
| Decision state | `ACCEPTED_POLICY_BLOCKED_NO_QUALIFYING_BOOTSTRAP_SIGNER`; ADR-0080 through ADR-0085 record the selected recommendations and fail-closed Q4 disposition |
| Immutable records | Proposal SHA-256 `8acfebfb...`; acceptance `config/q15/q15-r-p4-k-a-d-acceptance-v1.json` SHA-256 `c68e1b94...`; P4-K-A/P4-K-R templates remain byte-preserved and unissued |
| Accepted contracts | Dedicated exact offline environment/toolchain; encrypted OpenSSH key with uncaptured interactive secret; unique public export root; separate bootstrap governance root; fixed no-authority controller policy; exact 1,800-second issuance/review/partial-evidence stop policy |
| Critical blocker | `P4KA-Q4=NO_QUALIFYING_BOOTSTRAP_SIGNER_REMAIN_BLOCKED`; establish a bootstrap governance root under a separate prospective bundle before returning to P4-K-A |
| Preserved absence | Seven external inputs remain null; no environment, KDF, custody evidence, public path, signer/trust, UTC, authorization, signature, or review value is inferred |
| Verification contract | Draft 2020-12 acceptance schema; exact proposal/template/ADR hashes; exact six selections and five responses; 19 negative implementation/authority/evidence/self-authorization/unblock/scope mutations |
| Generic controller | ADR-0086/profile `0ceafd80...` implements a ten-step typed admission state machine with direct-process/secret boundaries, active 1,800-second authorization, explicit limits, one attempt, zero retry, partial retention, and mandatory P4-K-R stop; it has no OS backend |
| Next governance input | D-087 through D-092 proposal SHA-256 `065d8a6d...` retains eight null external inputs and six open questions for genesis identity, roles/custody, offline environment, protection/recovery, public trust, and lifecycle governance |
| Fresh local verification | `PASS`: final focused controller/profile/governance suite 7/7; full development regression 311/311; GCC and Clang/libc++ ASan+UBSan and TSan controller matrices 5/5 each; 99-file warnings-as-errors clang-tidy, formatting, 56 implementation-schema/14 imported-schema protocol integrity, 35-positive/32-negative fixtures, canonicalization, 170-file/380-link documentation, and all aggregate qualification checks pass. Static analysis prompted and verified an explicit fail-closed expiry guard plus removal of unnecessary test copies. |
| Authority | Repository-local generic controller/schema/test/documentation only. Every genesis/offline/key/trust/path/signature/issuance/stand/Q15/experiment action remains inadmissible until exact external evidence and later signed authorization exist |

## Fresh local verification through Stage 16

| Check | Result |
|---|---|
| GCC 16.1.1/libstdc++ configure, full build, 186 CTest tests | `PASS`; exact approved RapidCheck revision and Draft validator prefix used |
| Clang 22.1.6/libc++ 22.1.6 configure, full build, 186 CTest tests | `PASS`; ABI-compatible approved GoogleTest/RapidCheck prefixes used |
| Stage 15 estimand/bootstrap/access/report suite | `PASS`: 13 C++ known-answer/property/end-to-end/prohibited-input tests; 20 active synthetic blocks, 3,600 active runs, and replacement fixtures; no empirical input |
| GCC and Clang Stage 15 ASan+UBSan analysis matrices | `PASS`: all 13 analysis-label tests on each toolchain, followed by the final replacement-source provenance retest on each; zero findings; LeakSanitizer disabled under managed ptrace |
| GCC and Clang Stage 15 TSan analysis matrices | `PASS`: all 13 analysis-label tests on each toolchain, followed by the final replacement-source provenance retest on each; zero findings |
| Stage 14 factorial/precision/access/replacement suite | `PASS`: 13 C++ unit/property/integration tests plus 9 positive/10 negative imported-schema fixtures; synthetic inputs only |
| GCC and Clang Stage 14 ASan+UBSan orchestration matrices | `PASS`: all 14 orchestration-label tests on each toolchain; zero findings; LeakSanitizer disabled under managed ptrace |
| GCC and Clang Stage 14 TSan orchestration matrices | `PASS`: all 14 orchestration-label tests on each toolchain; zero findings |
| Stage 13 exact service/ring/matrix/record/schema suite | `PASS`: 10 C++ tests, 11 Python cases, and 6 positive/16 negative Draft 2020-12 cases; synthetic/fake inputs only |
| GCC and Clang Stage 13 ASan+UBSan calibration matrices | `PASS`: all 12 calibration-label tests on each toolchain; zero findings; LeakSanitizer disabled under managed ptrace |
| GCC and Clang Stage 13 TSan calibration matrices | `PASS`: all 12 calibration-label tests on each toolchain; zero findings |
| GCC and Clang Stage 12 ASan+UBSan reconciliation matrices | `PASS`: 17 focused unit/integration/schema/property tests each; zero findings; LeakSanitizer disabled under managed ptrace |
| GCC and Clang Stage 12 TSan reconciliation matrices | `PASS`: 17 focused tests each; zero findings; the known unrelated Clang global-allocation-hook exclusion remains |
| Stage 12 exact reconciliation, join-audit schema, and generated property suite | `PASS`: 15 C++ unit/fault/integration tests, 2 schema positives, 5 schema negatives, and deterministic RapidCheck histories |
| GCC and Clang Stage 11 ASan+UBSan storage matrices | `PASS`: 21 focused/compatibility/stress tests each; zero findings; LeakSanitizer disabled under managed ptrace |
| GCC Stage 11 TSan storage matrix | `PASS`: 21 tests; zero findings |
| Clang Stage 11 TSan storage matrix | `PASS`: 20 applicable tests; zero findings; only the known global-allocation-hook test is excluded |
| Stage 11 exact codec, golden vectors, independent decoder, and Draft schemas | `PASS`: 4 physical streams, 3 imported envelopes, 2 canonical implementation records; 2 schema positives and 4 negatives |
| Stage 11 large synthetic storage smoke | `PASS`: 200,000 producer and consumer rows; correctness-only output with no timing or performance claim |
| GCC and Clang Stage 10 ASan+UBSan lifecycle matrices | `PASS`: 24 focused tests each; zero findings; LeakSanitizer disabled under managed ptrace |
| GCC and Clang Stage 10 TSan lifecycle matrices | `PASS`: 24 focused tests each; zero findings |
| GCC Release Stage 10 fake-specialization source/symbol/disassembly audit | `PASS_LIMITED`: concrete backend has no vtable; termination access is inline; worker bodies have no allocation/I/O/logging/sleep; injected fixture `sched_yield` remains visible and is not a production relax mapping |
| GCC and Clang Stage 9 ASan+UBSan platform matrices | `PASS`: 12 focused tests each; zero findings; LeakSanitizer disabled under managed ptrace |
| GCC and Clang Stage 9 TSan platform matrices | `PASS`: 12 focused tests each; zero findings |
| Imported Draft 2020-12 fixtures | `PASS`: 7 schemas, 17 positive, 15 negative |
| C++ and independent Python canonical fixtures | `PASS`: 3 shared cases; exact round trip |
| Schedule direct/integrated goldens, schema/codec, boundary, namespace, hash, publication, and outcome-independence checks | `PASS`: 8 focused CTest cases; 8 Python cases; C `decimal`/`_pydecimal`/C++ parity |
| GCC and Clang ASan+UBSan Stage 8 timing matrices | `PASS`: 12 focused tests each; zero findings; LeakSanitizer disabled under managed ptrace |
| GCC and Clang TSan Stage 8 timing matrices | `PASS`: 12 focused tests each; zero findings |
| Queue-focused model/property/stress/phase tests | `PASS`; 14 focused checks plus full regression matrices |
| Workload known-answer/property/boundary/corruption/package/no-allocation tests | `PASS`; 12 focused CTest cases plus full regression matrices |
| clang-format over the full C++ inventory | `PASS` |
| clang-tidy over all 63 repository C++/test/tool translation units plus final changed analysis units | `PASS`; no user-code diagnostics; whole-tree run suppressed 3,012 dependency/system warnings and two documented intentional parameter-order annotations |
| Protocol/import integrity | `PASS`: 2 immutable snapshots, 36 artifacts, 8 authoritative hashes, 14 imported and 9 implementation Draft 2020-12 schemas |
| Documentation links, dependency/license inventory, and CI policy | `PASS` |
| Queue provenance/source/license check | `PASS`: two independent no-source-reuse records |
| GNU queue generated-code rules and negative mutant | `PASS`: Binutils 2.46; four operations and mutant reviewed |
| LLVM queue generated-code rules and negative mutant | `PASS`: LLVM 22.1.6; four operations and mutant reviewed |
| GNU and LLVM workload generated-code rules and negative mutant | `PASS`: six operations and mutant reviewed |
| GNU and LLVM timing generated-code rules and negative mutants under GCC and Clang release builds | `PASS`: reader plus ten package operations; six source and three machine mutants rejected |
| GNU and LLVM storage generated-code rules under GCC and Clang release builds | `PASS`: source/binary/rules/disassembly hashes bound; both private append bodies accepted and deliberate call mutant rejected |
| GCC Release unsafe-flag check, metadata, and package generation | `PASS`; 63 compile commands, reproducible dirty-tree fields inspected, Stage 15 library/header/`ANALYSIS.md` and prior components present; package SHA-256 `220ebdff2899c79f905bedbd9a41fb8257756a0c7296c00415de6818a0080fa3` |

LeakSanitizer remains explicitly disabled in ASan presets because it cannot run
under the managed ptrace boundary; AddressSanitizer and UndefinedBehaviorSanitizer
remain enabled. All applicable Stage 11 storage tests, all 24 Stage 10
lifecycle tests, all 12 Stage 9 platform tests, and all 12 Stage 8 timing tests
pass both GCC and Clang TSan. All 12 Stage 13 calibration-label tests pass the
GCC/Clang ASan+UBSan and TSan matrices. All 14 Stage 14
orchestration-label tests pass the same four sanitizer matrices. The
13 Stage 15 analysis-label tests pass all four sanitizer matrices as well. The
pre-existing Clang-TSan/global-allocation-hook collision remains a precisely
documented limitation of the separate Stage 6 no-allocation target and is not
reclassified by this focused run. The external self-hosted CI workflow was
inspected but cannot be executed from this workspace. Coverage remains
unconfigured because no coverage gate was accepted. These development-machine
checks establish software correctness only and are not empirical performance
evidence.

## Deferred concrete-evidence blockers

Stage 12 resolves run-level immutable references, exact joins, counts,
timestamps, integrity, failure evidence, and conditional joined output.

Stage 14 implements replacement lineage/budget/authority, common-pool/namespace,
predecessor-hash, access-chronology, and authority-segregation validation. It
does not supply the concrete counts, namespaces, seeds, platform/build,
authorities, budget, invalid-run evidence, or custody enforcement. A synthetic
or structurally valid graph is not a final freeze, and the applicable Stage
12 and Stage 14 cross-record validators must both pass concrete evidence.

Stage 15 integrates those software gates for its deliberately synthetic input
profile and proves deterministic analysis/report behavior. It does not create
the production artifact adapter or supply concrete blocks, calibration,
precision, access, stand, storage-domain, custody, or release evidence. Stage
16 must requalify the exact production adapter and invoke every applicable
Stage 12/14/15 gate over immutable concrete evidence before pilot readiness.

## License and dependency state

ADR-0021 records no repository license grant. There is no `LICENSE` file. The
package carries `docs/NO_LICENSE_GRANT.md`; all 22 third-party build/runtime/test
inputs retain their separately recorded sources, version rules, hashes where
applicable, licenses, purposes, and scopes. Stage 6 adds OpenSSL 3 and its
runtime closure to that inventory. Stage 5 closure records GNU Binutils as the
already-required primary disassembly tool; it added no queue runtime dependency
and no third-party queue source. The current FastFlow project is
recorded only as an official-project search result; exact 2010 artifact/license
mapping remains unresolved and no implementation text was used.

## Stage 16 products

- [ADR-0042](docs/decisions/0042-stage16-verification-and-stand-bundle-profile.md)
  and [`docs/PRE_PILOT_READINESS_REPORT.md`](docs/PRE_PILOT_READINESS_REPORT.md),
  with a requirement-by-requirement fresh-evidence matrix and explicit
  `READY_FOR_STAND_PREFLIGHT`, `BLOCKED_BEFORE_PILOT`, and
  `BLOCKED_BEFORE_CONFIRMATORY_EXECUTION` states;
- clean GCC 16/libstdc++ and Clang 22/libc++ development and release builds,
  each passing 187/187 tests, plus GCC/Clang ASan/UBSan and TSan matrices with
  no sanitizer findings in their applicable 187/187, 187/187, 187/187, and
  185/185 test sets;
- fresh protocol/schema/canonical, format/static-analysis, dependency/license,
  pinned-CI, schedule golden, queue provenance/stress, storage large-stream,
  calibration, reconciliation, orchestration, analysis, release-policy, and
  dual-disassembler queue/workload/timing/storage evidence;
- focused synthetic success, valid `FULL`, low-`N_eff`, partial failure,
  invalid join, 180-cell plan/sealing, and complete-block replacement flows;
- the read-only `cpu_prefetch_preflight` executable, whose self-test and
  inventory document always retain the inventory-only/not-qualified boundary;
- a deterministic append-only `STAGE16-STAND-BUNDLE-v1` generator and internal
  verifier, exact source archive, release smoke/preflight binaries and static
  libraries, protocol/schemas, null-valued nonauthoritative input example,
  build provenance, licenses/dependency inventory, SPDX 2.3 SBOM, hashes,
  validators, runbook, and readiness report; and
- clean-extraction checksum verification plus nonprivileged smoke/preflight
  self-tests. Three implementation defects found by the independent pass were
  fixed: JSON string/bool construction, fail-closed preflight exception
  handling, and nondeterministic loader addresses in bundle provenance.
- returned read-only stand snapshot
  [`STAND-PREFLIGHT-XEON-CPU-FETCH-20260822-01`](docs/evidence/stage16/STAND-PREFLIGHT-XEON-CPU-FETCH-20260822-01/README.md),
  whose bundle/internal/self-test gates pass and whose two-package/two-NUMA
  topology remains inventory-only pending exact worker-pair qualification.
- clean revision `1b0a7f54db7e1ff699331e9ae05a97f409f01ad4` and its
  byte-reproducible stand bundle, whose outer SHA-256 is
  `e8eb9150d252d38f72b56884b0bcb5026480aee00b969c736fdc124783cb6eac`;
- returned clean-release inventory
  [`STAND-PREFLIGHT-XEON-CPU-FETCH-20260822-02`](docs/evidence/stage16/STAND-PREFLIGHT-XEON-CPU-FETCH-20260822-02/README.md),
  which again passes the inventory-only boundary and binds the observed stand
  to the clean revision; and
- hashed read-only
  [topology](docs/evidence/stage16/STAND-TOPOLOGY-XEON-CPU-FETCH-20260822-01/README.md)
  and
  [storage](docs/evidence/stage16/STAND-STORAGE-XEON-CPU-FETCH-20260822-01/README.md)
  discovery. The former proves `(0,1)` as a static `NEAR` candidate and
  `(0,26)` as a static `FAR` candidate without selecting them. The latter
  observes only one mounted durable data namespace, so D-020 remains blocked.

This does not close the timed-path gate for a production run. All implemented
component bodies pass their source and GNU/LLVM assembly audits, and Q13 adds
the runner admission/static-dispatch core and relax probe. Q14 later adds
affined owner preparation and a combined-operation audit, but the unresolved
physical emitter prevents a strict release pass. No execution command exists.
No platform value was frozen and no stand, calibration, pilot, or confirmatory
execution occurred.

## Q13 runner-entry products and verification

- ADR-0043 and D-043 bind `(0,1)` `NEAR`, `(0,26)` `FAR`, the five static
  package branches, and exactly one x86 `PAUSE` at each relax site;
- `cpu_prefetch_runner_core` requires all 20 evidence kinds, current nonempty
  identities, a clean exact source/binary/stand/binding trust anchor, regular
  non-symlink files, and matching SHA-256 bytes before it can mint the private
  execution ticket;
- `cpu_prefetch_runner` exposes only self-test and admission validation, so the
  accepted implementation authority cannot start worker threads;
- the fresh GCC development suite passes 198/198; GCC and Clang release runner
  suites pass 11/11; each of GCC ASan/UBSan, GCC TSan, Clang/libc++ ASan/UBSan,
  and Clang/libc++ TSan passes the same 11/11 runner checks, including a
  simultaneous four-preset run;
- both GCC and Clang release builds pass the GNU Binutils 2.46 plus LLVM 22.1.6
  exact-one-`PAUSE` audit and deliberate two-`PAUSE`/scheduler-call mutant;
- the 69-file warnings-as-errors static analysis, formatting, Draft 2020-12
  runner schema, imported protocol hashes/schemas, document links, and safe
  release-policy/CI-command-parity checks pass; and
- review fixed an empty-identity/binary-hash admission edge, a static-analysis
  width diagnostic, cross-preset temporary-directory interference in the
  evidence-file tests, and a tail-call blind spot in the negative codegen
  mutant.

These are local software/correctness results. They supply no pair
qualification, calibration result, platform-control evidence, or execution
authority.

## Q14 local closure products and verification

- ADR-0044 through ADR-0046 record the accepted v2 runner/candidate profile,
  exact future stand-qualification envelope, and dependency-ready phase-
  authority rule without granting any of those authorities;
- the v2 admission registry requires 21 distinct immutable evidence kinds,
  including separate hardware and software prefetch mappings and an exact
  phase authorization;
- owner threads verify singleton affinity, actual CPU, and PRFCHW capability
  before first-touching their private bounded streams and before entering the
  start barrier;
- five typed qualification artifact builders emit canonical selected-pair
  clock, runtime atomic/layout, actual-CPU/migration, and address-residency
  evidence plus the D-047 mapping/capability record from supplied observations;
  the CLI cannot collect them;
- the authorization schema passes five synthetic positives and nine negative
  governance cases without issuing authority;
- GCC and Clang/libc++ each pass 208/208 development tests; the complete
  ASan/UBSan matrices each pass 208/208, GCC TSan passes 208/208, Clang/libc++
  TSan passes its applicable 206/206, and all 45 runner/lifecycle tests pass in
  every sanitizer preset;
- format, warnings-as-errors static analysis, imported protocol integrity,
  schema, dependency/license, document, CI-parity, and release-policy checks
  pass; and
- D-047/ADR-0047 maps ring-producer write intent to `PREFETCHW` and ring/linked
  retaining reads to `PREFETCHT0`; both release compilers pass the strict
  two-disassembler ten-operation audit and wrong-intent, duplicate, and
  forbidden-work mutants.

## Immediate gate

Stage 16 software verification, clean source/bundle sealing, repeated
nonprivileged inventory, and detailed read-only topology/storage discovery are
complete under ADR-0042. The
[Stage 17 entry implementation bundle](docs/STAGE17_ENTRY_DECISION_BUNDLE.md)
and ADR-0043 now accept explicit `(0,1)` `NEAR` and `(0,26)` `FAR` pairs, one
x86 `PAUSE` per relax site, and the fail-closed statically specialized runner
entry profile. The admission/ticket/static-dispatch core and non-executing CLI
are implemented; this is not pair qualification or execution authority. Do
not run privileged controls, calibration, pilot, or confirmatory work.

The
[pre-Stage-17 blocker-closure and pilot-authorization bundle](docs/STAGE17_PILOT_AUTHORIZATION_DECISION_BUNDLE.md)
is accepted as Q14/ADR-0044 through ADR-0046. Its repository-local framework is
implemented and freshly verified. D-047/ADR-0047 closes the physical mapping
and strict combined audit. The exact source revision must be clean when the
no-authority candidate archive is emitted; the archive and hash are release
evidence rather than source-controlled authority. Q15 stand qualification and
Q16a through Q16d Stage 17
phase execution are not approval-ready and cannot be inferred from Q14, SSH
access, or root access.

The clean Q15-R-P1 v2 base release remains verified without authority. The
[`Q15-R operational-prerequisite decision bundle`](docs/Q15_R_OPERATIONAL_PREREQUISITE_DECISION_BUNDLE.md)
is accepted by Q15-R-P2. The repository-local adapter and blocked setup
preparation are implemented. Q15-R-P3/ADR-0065 selects the clean adapter-bearing
release with authority `NONE`, and versioned successor preparation v2 resolves
only that evidence group. The next safe gate is collection and owner review of
the five remaining literal setup input groups, followed by a separately
approved setup authorization. Stand setup cannot be inferred from Q15-R-P3,
SSH access, or root access.

Q15-R-P4-E/ADR-0071 separately selects the exact clean collector-bearing v3
release as P4-R evidence only. P4-R preparation v2 resolves only that release
group; seven P4-R inputs remain null. Q15-R-P4-F/
ADR-0072 through ADR-0075 now freeze the exact staging/capture/custody literals,
roles/validity/signature policy, and split P4-R-I/P4-R-C graph in separate
still-unissued templates. Each successor retains six null prerequisite groups.
Q15-R-P4-K-D/ADR-0076 through ADR-0079 separately freeze the new-offline-
ceremony source mode, logical custody identities, split P4-K-A/P4-K-R graph,
and authority policy. The original P4-K remains unchanged with eight nulls;
the separate unissued templates retain 13/9 null fields. Q15-R-P4-K-A-D/
ADR-0080 through ADR-0085 accepts the exact P4-K-A operational contracts as
policy while retaining all seven external values null. D-093 subsequently
supersedes only the unaccepted bootstrap-genesis proposal and the specified
genesis controls. Exactly one development-host unencrypted Ed25519 root was
created create-exclusively; its public evidence passes and its private contents
were not read or hashed. D-094 records the exact `CREATED` to `ACTIVE`
transition without private-key use. D-095 later authorized one signature and
one target-key attempt under an additional security downgrade. The transaction
stopped terminally on a wrapper defect before target-key generation and remains
preserved. D-096/ADR-0096 then authorized one distinct corrected `p4-k-v2`
transaction. Its authorization, bootstrap signature, public key/fingerprint,
public manifest, receipt, and metadata-only private-key evidence verify; it
stopped before P4-K-R. D-097/ADR-0097 separately authorized one public-only
review. Its bootstrap signature, six public output artifacts, public key,
fingerprint, allowed-signers equality, and D-095/D-096 lineage verify. It
performed one attempt, zero retries, no private access/probe, no installation,
and stopped before P5. D-098 preparation resolves only the two reviewed public
groups and retains three null P5 inputs. D-099/ADR-0099 then completed the
separately signed read-only P4-R-I identity capture and public review, with
four successful observations and no stand mutation. P4-R-C and P5 remain
blocked and unissued. No Q15, calibration, pilot, measurement, or confirmatory
work is authorized.

ADR-0104 prospectively supersedes ADR-0045/0046/0050 only for the pilot
operational role/authorization boundary. It replaces the decision-only
D-105..D-108 continuation path with one finite graph without changing those
predecessor bytes. ADR-0105 preserves the successor/checklist v1 files as
immutable templates and places operational status in an append-only
resolution/transition journal. ADR-0106 requires a predecessor-bound
default-deny semantic verifier after structural and real-byte checks; generic
JSON/receipts and synthetic placeholders cannot resolve inputs. At that
predecessor boundary, S17-EXT-001 and S17-EXT-006 had implemented verifiers;
the other eight were explicitly blocked. ADR-0107 policy v3 remains the
immutable fixed-command predecessor.
ADR-0108 policy v4 and fixed plan v2 additionally remove caller-controlled
production time, reject OpenSSH expansion paths, bind the actually loaded
runtime closure, validate all six programs before a marker, pin the evidence
root by directory FD, fsync marker plus parent before transport, retain typed
post-marker failure evidence, and enforce one 180-second monotonic action
deadline. ADR-0109 preserves that complete predecessor. ADR-0110 makes policy
v6 the immutable parent-procfd predecessor after real `/usr/bin/ssh` characterization
proved that inherited self-procfd descriptors are closed or reused before
credential consumption. Executor v4 finishes semantic/schema/runtime checks,
six-program render/compile, exact source pinning, snapshot verification, and a
real local OpenSSH/sshd pipe capability before the final UTC sample; it samples
again after durable marker immediately before first transport and rejects
expiry, future authority, and rollback without opening transport. OpenSSH
reopens sealed memfds through `/proc/<procfs-visible-parent>/fd/N`; no
credential FD is inherited and the mutable owner path is never reused.
Journal runtime v3 and the broker are explicitly policy-hash-bound. ADR-0111
then makes policy v7, plan v5, verifier v7, executor v5, and journal runtime v4
an immutable predecessor without changing any earlier identity. Executor v5 moves both snapshot
verifications before the final post-marker authority guard. The guard runs
inside the transport boundary immediately before `Popen` and jointly checks
live UTC/nonrollback, the monotonic authorization deadline, and the global
deadline. Every child starts a new process group; after any post-`Popen`
exception, timeout, or cancellation, bounded TERM/KILL consumes the cleanup
reserve and a mandatory final reap barrier completes before snapshots close or
typed failure publication. A reserve overrun is failure evidence, never
permission to return with a live child. Cleanup preserves the primary error.
ADR-0112 makes policy v8, plan v6, verifier v8, executor v6, and journal runtime
v5 the immutable lifecycle predecessor. Its Linux subreaper holds a waitable exited leader with
`waitid(WNOWAIT)` until process-group and adopted-child scans prove quiescence,
then reaps adopted children and the leader. A leader exit never substitutes
for group proof, all signals precede leader reap, and typed records distinguish
`leader_reaped` from `process_group_gone`. Every terminal cleanup result is
schema-representable; a separate typed create-exclusive record retains the
primary and retention errors if full failure publication fails.
ADR-0113/policy v9 cannot execute; ADR-0114/policy v10 and ADR-0115/policy v11
remain immutable incomplete predecessors. ADR-0116 accepts the pre.3 warm-up
bootstrap. ADR-0117/policy v12 closes all ten semantic verifier contracts,
full-bundle/EXT006 release binding, the compiled six-action worker, Q15
recovery, durable complete pilot sessions, independent raw decoding,
exact-byte controller, streamed typed outputs, Stage 17 exit, and separate
Phase 18 access locally. ADR-0118/policy v13 and executor v8 are immutable
predecessors after the missing canonical serializer stopped the first T1
execution before marker/transport. ADR-0119/policy v14 supplies the versioned
preflight-policy-v11/executor-v9 correction; no action authority is embedded. The bundle-root handoff
suite is synthetic-only; no
checked-in resolution, transition, authorization, or stand evidence was added.
Canonical replay of the checked-in genesis is
`PREPARED`, 0/10 resolved, 0 transitions, `action_ready=false`, and
`pilot_ready=false`. Repository
evidence requires actual nonsymlink regular-file bytes; external evidence
requires actual locator bytes and a custody/integration receipt. The hermetic
D-104 self-test reads only synthetic transfer bytes, while real qualification
and pilot-candidate archives are checked only by explicit integration commands.
Pilot role collapse never applies to Stage 18 sealing or access.

Pilot remains blocked on the selected pair/layout/atomic,
requested-versus-verified controls/restoration, exact
watchdogs, clock, address residency, second durable storage domain/custody/
capacity, and prospective calibration/pilot inputs are proven. Confirmatory
execution additionally requires every pilot-derived and owner-supplied freeze
record.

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
