# D529 — Prepare the Q15 diagnostic clock path and one requested runtime12

Owner instruction: “fix it and start new run”, after runtime11 stopped in Q15.
Authorize a demonstrated software repair, exact clean qualification and one fresh
runtime12; preserve failed evidence and first-failure stopping without retries.

Runtime11 passes72 source replays and selected CLOCKv3 near/far gates, then reports
one H0 regular-stream minor fault and zero pointer-dependent faults. It never
reaches Q15-R handoff, execution admission or collection. Root restoration passes.
The same9fc6e444 runner passed Q15 in runtime10. Runtime11 has no sampled fault
address or instruction: its precise physical fault remains unknown.

A separate hardware-free SOFTWARE diagnostic links the actual clean9fc6e444 Q15
runtime/traversals. It scripts PMU and placement, uses real Linux fault snapshots,
clock and CPU observations, and invokes ioctl only with invalid fd-1. It never
opens a PMU event, binds affinity/NUMA or changes MSRs. On the stand, all-fault
perf tracing (`page-faults:u`, period1, CLOCK_MONOTONIC) locates two first-pass
faults strictly inside its recorded fault bracket: first `clock_gettime` text,
then a vDSO read from `[vvar]`. Both are within the first CLOCK_MONOTONIC_RAW
observation. Its regular pass counts two minor faults; pointer pass counts zero.
This establishes a first-use clock preparation defect, without claiming those
are the unknown runtime11 fault addresses or empirical performance observations.

After the existing single counter open/reset and before the first fault snapshot,
perform one discarded CLOCK_MONOTONIC_RAW observation through the existing
platform interface. Reject a failed preparation observation and close exactly
once. Keep the two original recorded diagnostic times, both original thread-fault
snapshots and conservative CPU/time bracket around enable/traversal/disable.
Do not subtract faults, move a counted observation out of the bracket, change
zero-fault acceptance, prime a probe again, create/enable an extra event, run an
extra traversal, change samples or retry. This is cold setup for an existing
observation path, not a change to the probe or scientific acceptance method.
Targeted tests must prove first-use clock faults precede the bracket while faults
in recorded clock/enable/disable observations remain retained and rejectable.
Verify preparation/pre-enable errors close once without enabling; an end-clock
error after counting must close once with no additional enable or retry.
Repeat the bounded SOFTWARE diagnostic against the repaired library, retaining
all before/after traces; SOFTWARE success grants no hardware qualification.

Qualify only the changed native runner and its SOFTWARE fixture from clean sealed
source with normal/ASan-UBSan/TSan tests, strict generated-code checks and actual
ELF audits. Retain the qualified e203ea50 publication worker,5f7b1e85 clock helper
and eleven aaac33b7 components. Profile5 binds each lineage separately; no guessed
hash or closed qualification owner may create authority. Retain D528's540s parent
checkpoint composition and all original absolute deadlines unchanged.

Preserve attempts01–11 and all failed raw data on the stand. Runtime11 has nine
pinned history capsules and one reservation (ten new epochs,106 total), existing
empty native directory, absent controller/exit/final/execution admission and seven
empty Store transaction directories. Fresh namespace12, authority13 and source
permission12 require fresh source copying/independent replay of the original72
sources, Window, clocks, Q15, execution admission and grant.

Keep all180 settings/two blocks/360 captures,5s warmup/1s measurement, original
rates, CLOCKv3 with original strict verdicts, integrity/control/loss/custody gates,
5TB stand-only archive quota/reserves,321920s Window/323120s finite service budget
inside96h,9 December21:00UTC target, and no low-count extension/repetition. Exact
stand SOFTWARE checks, protected admission, actual no-Window check, arming and
complete calendar ETA precede one RUN. No Stage17 rerun or automatic restart.
