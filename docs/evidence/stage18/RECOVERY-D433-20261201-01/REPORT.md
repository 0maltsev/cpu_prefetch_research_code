# D433 — Reviewable recovery/application order proposal

The next native begin-plot integration needs a frozen application/recovery order.
Inspection of the immutable paper/specification and accepted D402/D406 method finds
a separately frozen recovery requirement and60seconds before every plot, without
placing state application relative to that interval. D425, D427, D431 and D432
explicitly defer the choice. This is a missing scientific schedule decision, not a
software failure or a reason to repeat any existing experiment.

[AGENTS.md](../../../../AGENTS.md) controls this boundary: “A contradiction or missing
scientific decision blocks the affected implementation and requires a versioned
protocol amendment.” Unchanged ownership/numerical/custody implementations retain
their existing software-verification scope; the affected native chronology is blocked.

The [machine proposal](../../../../config/stage18/proposals/d433-recovery-order-v1.json),
[D433 decision](../../../decisions/0433-stage18-prospective-recovery-order-proposal.md)
and [draft amendment](../../../protocol-amendments/proposals/AMEND-2.0.0-pre.3-STAGE18-RECOVERY-ORDER-v1.md)
fully specify both selectable profiles:

- **A / BASELINE_H0_THEN_APPLY, recommended:** full restored H0 →60s controlled
  idle at H0 → H0/window recheck → target application/readback → existing warmup.
- **B / APPLY_THEN_RECOVER_TARGET:** full restored H0 → target application/readback
  →60s controlled idle in that target state → target/window recheck → existing warmup.

The existing S180 inter-plot code uses restore → recover → enter. That supports A's
prospective rationale but grants no Stage18 permission and establishes no superiority
or carryover adequacy. B gives the next H1 state an additional recovery interval of
active H1 prehistory. Both retain identical nominal durations and matrices, and the
original recovery order-effect diagnostic remains mandatory. Neither is selected.
The recommendation was not derived from new pilot or treatment-outcome analysis.

Both profiles include the first of16 plots, keep setup/archive work outside the
controlled idle interval, require the existing raw-clock recovery observation and
separate original monotonic-window checks, retain overshoot/failures and forbid
automatic retries or a fresh window. The common terms change no D402/D406 count,
seed, order, horizon,5s warmup/reset/cohort, loss/effective-count gate, diagnostic,
bootstrap/covariance family or7-day cap. No main-study regime or final count is frozen.

No native source or behavior changes. The accepted selector/contract/amendment,
Stage17 evidence and immutable scientific snapshots remain unchanged and hash-bound
in the source ledger. The packet verifier checks all proposal links/hashes, both
exact profile sequences, common terms, preserved original design and false authority
flags. Repository protocol/schema/fixture/canonical checks are recorded separately.
No native test or sanitizer rerun is claimed for this metadata-only proposal.

```sh
python3 -B docs/evidence/stage18/RECOVERY-D433-20261201-01/verify_packet.py
```

The manuscript excerpt is a bounded local text extraction from the hash-bound PDF;
it is source evidence, not an instruction file or new scientific result. No raw
research samples, accepted arrival generation, hardware/clock/MSR operation, stand
command, source transfer/deletion or operational-window start occurs. Existing
failed prefixes and all retained Stage17 evidence stay untouched. The six changed
documents and draft amendment are checked for missing local links; historical
missing-link results are recorded without changing unrelated documents.

**Pending:** one explicit owner profile selection, followed by a separate accepted
amendment/selector binding the exact proposal/profile/reply. Only then implement and
software-qualify that native order. Acceptance does not launch anything. Independent
treatment-blind review/access, physical/native/source qualification, whole resource/
time budgets and exact release/readiness plus separate execution authority remain
required.26h41m20s remains a fixed-window/recovery floor, not an ETA.

Stage17 is complete. Stage18 is unlaunched and readiness BLOCKED.
