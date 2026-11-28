# D387: audit retained pilot metadata for Stage18 preparation

Status: ACCEPTED ENGINEERING SCOPE under the owner's instruction to continue
CPU research after Stage17. This records an implementation decision, not owner
approval of a scientific margin, horizon, design, experiment or protocol amendment.

The signed D386 descriptive exit completes the scoped Stage17 pilot. It does
not establish the scientific freezes required for confirmatory Stage18. The
family report records non-PASS effective-count gates without distinguishing
FAIL from UNRESOLVED in its aggregate ordinal list. Inspect the original
per-capture summaries to make that distinction, retaining every capture.

`tools/stage18_pilot_audit_v1.py` reads only fixed JSON metadata names on the
stand. The caller supplies the digest of the already independently verified
scoped exit. Verify exit-to-handoff-to-plan/family and each of the180 original
publication-to-validation/numerical bindings. Validate exact ordinal/cell/run
identities, D346 method identity, rational effective-count thresholds and
phase reconciliation against the signed family totals. Reject modified,
duplicate-field, nonfinite, unprotected, aliased, oversized or late metadata.
The audit does not perform signature verification itself; it reports that
limitation explicitly. It neither opens raw payloads nor changes stand state.

For diagnosis only, report `ceil(pilot_ns * 200000 / pilot_N_eff)`, bounded
below by the original duration, using exact rational arithmetic. This assumes
unchanged effective-event rate and autocorrelation. It is not a validated
prediction, a chosen measurement horizon, evidence of stability, a repeat
request or a duration guarantee. Undefined effective counts stay undefined.
No quantile effects, treatment rankings, covariance or final repetitions are
estimated. A one-capture-per-setting pilot cannot provide repeated-block
covariance. The protocol's20-block/3600-capture floor is labeled a floor only.

The output is a separate planning artifact, never an issued Phase18 readiness
record or a legacy Stage17CompletionContext. Its authority and freeze fields
remain false. Original protocol snapshots, admission tools, completed
calibrations, signed pilot results and frozen native AE221 are unchanged.

The owner directed a search of repository Markdown and `main.pdf` and said to
record none if no application requirement exists. The current immutable paper
is `protocol/2.0.0-pre.3/main.pdf`; its practical-bound paragraph explicitly
states no application budget or authorized engineering decision exists.
The implementation specification10.2 and freeze checklist agree. Therefore
record application budget **none found** and `delta_star` **unresolved**.
`log(1.05)` remains sensitivity-only. Choosing an application-free scientific
objective requires a versioned scientific amendment; this ADR makes none.

Verification: nine focused tests pass directly with Python development checks
and through the registered CTest entry. They exercise complete real JSON file
graphs, retained FULL/undefined outcomes, exact fractional boundaries, tamper,
false PASS, duplicate cells, forbidden raw references, symlinks, write modes,
byte bounds, deadline, duplicate keys and nonfinite values. Existing protocol,
schema-fixture, canonical and format checks pass. The actual stand audit
verifies544 JSON bindings/7474386bytes and180 captures, with zero raw bytes read
and zero source mutation. Python-only metadata processing adds no native
measurement behavior; native sanitizer/codegen reruns are not needed.

See the [evidence report](../evidence/stage18/PILOT-PREPARATION-D387-20261129-01/REPORT.md)
and [Stage18 preparation plan](../STAGE18_PREPARATION_PLAN.md).
