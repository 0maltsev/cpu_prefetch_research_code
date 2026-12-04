# D527 — Q15 counter setup and one requested runtime10

Owner instruction: “fix it and start new run”, after runtime09 stopped in Q15.
This authorizes repairing and verifying the demonstrated software defect,
qualifying exact clean bytes, prospective admission and one fresh runtime10.
No automatic retry, failed evidence deletion or acceptance-rule relaxation.

Runtime09 passes independent replay of72 original sources and selected near/far
CLOCKv3 gates. H0 regular-stream evidence then reports one minor fault, zero major
faults, correctCPU/node/residency/content/cycle; the pointer pass has zero faults.
The worker exits1 before Q15-R handoff and collection. Root restoration passes.
The precise page/address responsible for the minor fault is not established.
A setup first-touch fault is a hypothesis, not a proven attribution of that page.

A separate reproducible implementation defect is visible in
`run_q15_probe_pass`: its fault snapshot precedes `perf_event_open` and reset.
D055's accepted detailed source, `docs/Q15_DYNAMIC_IMPLEMENTATION_DECISION_BUNDLE.md`,
explicitly states “Faults: getrusage(RUSAGE_THREAD) snapshots conservatively bracket
counter enable/traversal/disable.” D052 permits no fault in the counted traversal.
The current implementation additionally counts cold counter-creation/reset setup.
This can reject a clean counted pass for a setup fault and does not implement the
specified boundary. The contract, frozen profiles and immutable protocol remain.

Move the existing single open and single reset before the first fault/time/CPU
snapshot. Preserve the unchanged enable/traversal/disable path, second fault/time/
CPU snapshot and counter read/close. Close the opened descriptor exactly once if
pre-count observation fails. Keep error categories, no retry/fallback, event,
request, affinity, priming, same-buffer H0/H1, counts and zero-fault gate. No
extra probe pass, extra prime, correction, omitted counted fault or tuned threshold
is permitted. Tests must distinguish setup faults from enable/disable/traversal
faults and verify cleanup if a pre-count observation fails. SOFTWARE results make
no empirical hardware claim and cannot guarantee that runtime10 will qualify.

Only the native Q15 runner requires new clean source/image qualification. Keep
the independently qualified e203ea50 publication worker,5f7b1e85 clock helper,
and eleven aaac33b7 production components. A new profile5 carries runner_revision,
worker_revision, native_revision and clock_revision separately. Q15 uses the new
runner revision; collection retains the qualified publication worker revision.
A separate runner manifest and SOFTWARE fixture bind exact clean Release bytes.

Keep attempts01–09 immutable. In particular09 has nine pinned failure/history
capsules plus source reservation (ten new history epochs,70 total), an existing
empty native directory, no controller/execution-admission/final, and no Store
transactions. Reuse the original72 runtime04 sources only with fresh copying,
independent replay, Window, clocks, Q15, admission and namespace10. Never promote
historical source/clock success or a closed qualification owner to live authority.

Keep all180 settings/two blocks/360 captures,5s warmup/1s measurement, original
rates, CLOCKv3 plus original strict verdicts, integrity/control/loss/custody rules,
stand-only raw storage,5TB quota/reserves,321920s Window/323120s finite service
allocation inside96h, and9 December21:00UTC target. Qualify SOFTWARE, install,
complete actual no-Window admission and disclose complete calendar ETA before
one RUN. Stop and restore on first failure; never extend/repeat for low counts.
