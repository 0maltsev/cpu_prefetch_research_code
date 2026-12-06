# D522 — Proposed exploratory per-core upper-tail criterion

Status: PROPOSED, NOT ACCEPTED. This document changes no active policy and
authorizes no measurements. AGENTS.md requires a versioned amendment for a
missing scientific decision; the owner has requested a repair/new run, not this
specific threshold change.

Runtime06 correctly rejects near per-core p99.99911.791/11.969us against10us,
with accepted counts and no regressions. Cross-core checks pass. D521's two
bounded diagnostics retain the same current collector, counts, CPU placement,
descriptor transport and private runtime, comparing compaction1 then0. Both
pass at2.396–2.959us, with zero sampling faults/switches and zero gaps above10us.
They do not reproduce the failed campaign, preceding replay workload or all
code-layout effects. No cause or demonstrated repair is established. Source
inspection and independent review find no rank/unit/threshold implementation
error; generated code retains the buffer initialization before sampling.

For a future explicitly selected exploratory demo only, propose a separate
`CLOCK-QUAL-LMRV3-DEMO-ONLY` policy with per-core p99.999<=20000000ps (20us).
Keep per-core p99.9<=1000000ps (1us), counts100000 prime/10000000 deltas, zero
call/format failures and regressions, at most10 ties, CPU identity/affinity and
all sample retention. Keep D518 cross-core width500ns, containment±250ns and
midpoint range100ns. No correction, sample deletion or adaptive retry applies.

Retain the original strict per-core10us and original strict cross-core outcomes
from exactly the same observations, alongside selected outcomes and actual
tail statistics. A selected PASS is not a strict PASS, a repaired clock or a
continuous20us timestamp-error guarantee. This is a deliberately coarser,
outcome-informed research criterion, not an application/deployment assurance.
It may still fail. Final article/analysis metadata must disclose the original
failures, new limits and limitations.

Before use, acceptance must activate a separately versioned demo amendment and
machine contract. Native evaluation/CLI/raw evidence, Python independent numeric
validation, protected plan/profile/admission/Q15 chain and final report must all
bind the exact new policy; strict defaults remain unchanged. Preserve all180
settings/two blocks/360 captures,5s warmup/1s measurement, original72 source
realizations/offered rates,96h operational cap, approved lossless stand-only
custody and correctness/loss/control gates. One previously requested successor
may launch only after implementation verification, clean exact image release,
fresh qualification/admission and disclosure of a complete budget/ETA. Stop on
the first failure without automatic retry, top-up or low-count repetition.

Alternatively retain the original10us criterion and continue diagnosing the
stand/acquisition environment. No passing diagnostic can substitute for live
campaign qualification, and an unchanged campaign is not restarted until it
happens to pass.
