# D385 cold Q15 diagnostic repair

D384 stopped before Q15-R published a result. Its native message discarded the
underlying Result error. The repair preserves that rule/message at the session
boundary and retains both probes' measured fault/CPU values and original
residency/content/cycle verdicts when validation rejects them. The exact original
acceptance expression is extracted unchanged into a tested cold validator.

Six native cases pass normally and under ASan/UBSan. The regression mutates each
original fault, affinity, CPU, residency, content and cycle condition and checks
that it remains rejected with useful measured diagnostics. A valid observation
remains accepted. No counted traversal or instrumentation boundary changed.

The original D384 physical rejection is unresolved because its specific error
was discarded; this repair must not be described as fixing an unobserved errno
or making a failed qualification valid. One fresh qualification will determine
whether the new invocation passes; it stops on any failure. Release/generated-
code verification, exact retained-history guards, stand preflight and deployment
remain pending. No new operational window or measurement has started.


Clean native revision ae221043cdfa04804e41c103a9abe76513142355 produces the
6,148,496-byte optimized worker, SHA256
 e7caeb22079ad82e686953ea7cccd52e192be94bdc4b6f32b3b0b2e5dfacd7eb.
All nine strict generated-code gates pass under both disassemblers, including
the exact Q15 counter boundary and all20 pilot/42 formal workers plus mutants.
The nine reviewed static libraries are byte-identical to55f4065; only the two
cold diagnostic native source files differ. Both actual cold runtime identity
queries passed on the stand with source_dirty=false. No qualification was run.

Versioned restart/history/reservation guards preserve seven historical families:
five empty, the recovered attempted D383 sixth, and the empty unadmitted D384
seventh. The real seven-family fixture preserves every old byte and permits
exactly one new eighth, rejecting old adoption, altered lineage and unknown
outputs. Eleven new guard/classifier/reservation cases pass. The old historical
parsers retain their old image binding. New cold identity inspection explicitly
requires fresh Q15, rather than relabeling historical qualification.

The final integration batch passed16 of17 suites; its remaining two failures
were obsolete test fixtures expecting the old historical image to qualify a
new release. Those expectations were replaced by rejection checks and an
explicit current-image software qualification boundary double for the signed
chain. All four affected caller suites then passed, including that18-case
plan-admission suite; thus all17 affected suite targets have passing evidence.
An earlier integration pass also exposed one stale production native resource
binding; it was corrected before the final batch. No acceptance gate was relaxed.
Protocol/schema/canonical/format checks pass. The initial test-registration and
missing synthetic admission-fixture errors were corrected before these passing
checks; no stand experiment was involved.

The source and release were installed separately under the ae22104 paths; the
old packages are unchanged. Source manifest/source inventory, native hash,
release metadata, library identities, reviewed source delta and all generated-
code reports are retained here. The source-only snapshot is clean. Stand cold
preflight and the one deployment/start remain pending. Stage17 is incomplete;
Stage18 remains deferred. The D384 physical rejection remains unresolved and
will not be accepted if it recurs; the new diagnostic will identify its gate.
