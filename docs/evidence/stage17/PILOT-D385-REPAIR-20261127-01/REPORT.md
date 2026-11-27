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
