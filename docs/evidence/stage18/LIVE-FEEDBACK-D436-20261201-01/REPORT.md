# D436 — Stop on original-derived continuation feedback

The native controller now gets the primary effective-count gate from the
post-capture retention/live-analysis callback. Native capture supplies only its
completion and producer counts; independently reconciled raw counts must agree
with them before continuation. Missing/invalid analysis is a stop, distinct from
a genuine numerical UNRESOLVED result; a passing gate cannot override native
failure, invalid counts or failed retention. FULL still stops independently.
See [D436](../../../decisions/0436-stage18-live-analysis-feedback-before-continuation.md).

The regression fails against the old interface: a low effective count discovered
at ordinal3 still completed all1440 scripted captures. The repaired case retains
four attempts and stops before ordinal4. The full24-case controller suite covers
late low count, missing/invalid feedback, unretained feedback, FULL with absent
feedback, terminal missing analysis, native failure, clock/deadline faults and
the original stop/cleanup/order cases. All24 controller plus38 D435
hardware/recovery cases pass normally and under ASan/UBSan. Changed-translation-
unit static analysis passes. The scripted native tests collect no research data.

Two nonblocking controller-suite coverage limits remain: no dedicated native
combination of FULL with genuine UNRESOLVED feedback, and no new explicit analyzed/unresolved-counter
assertions on the existing invalid-count and thrown-capture cases. Source review
found no actionable defect; this is coding review, not treatment-blind scientific
review. [Verification, commands and scope](verification.json).

Integration has a separate lifecycle constraint: full D429 capture validation
requires actual eventual shared-context cleanup, while those contexts must stay
alive for later captures. Therefore, live continuation analysis must use the
original raw/arena/lifecycle route, without claiming final cleanup/custody or
inventing future observations. D429/D430 remain required after actual cleanup.
The new `stage18_session_archive_v1` adapter derives live arena inputs from the
original checkpoint/control and all six publication receipts. It reconciles both
phases against the original source and native counts, then returns the true primary
measurement gate separately from the combined FULL/estimability summary. All15
cases pass normally and under Python development/debug allocation. They cover
original UNRESOLVED and FULL data, incomplete/uncertain checkpoints, hash/count/
source/identity/quota errors, output aliases and late original/candidate mutation.

Its `validated_capture` context keeps original hashes/inodes, joined candidates,
source/replay state and sealed result metadata guarded through a caller's pending
retention operation. The parent must withhold continuation acknowledgment until
successful context exit. Tests also reject corruption or result-metadata mutation
inside that context. `analyze_capture` returns a snapshot whose guards expire on
return. Neither API proves durability, full capture/family validity, final cleanup,
Q15/native qualification or process exit; those claim fields remain false.

The controller contract and guarded original-file live adapter are implemented.
The fixed native parent/worker/source bridge and durable retention/feedback/family/
exit path remain incomplete.

A read-only default-route SSH observation succeeds on `cpu-prefetch-v5`, with no
active research services, about5.97TB root-filesystem space free and about243GiB
available memory. It is an observation, not qualified resource admission or an
ETA. No hardware controls, source generation, qualification or collection ran.
The previous connection refusal is no longer the current blocker.

Stage17 remains complete. Stage18 is unlaunched and readiness BLOCKED. After the
remaining integration, qualify restricted reviewer access/review, actual stand
sources/native/clock/Q15 and complete storage/memory/runtime budgets, then admit
the exact clean release/plan and give the measured total estimate before launch.
No operational window was started or reset, and completed Stage17 data is unchanged.
