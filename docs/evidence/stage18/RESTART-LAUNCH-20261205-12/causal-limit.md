# Scope of the D529 clock diagnosis

The SOFTWARE diagnostic deliberately leaves the libc/vDSO clock path cold.
Production calls CLOCK_MONOTONIC through steady_clock before Q15, in the same
process/thread call chain, so the diagnostic does not establish that its cold
libc/vvar-page condition existed in runtime11. The exact RAW adapter and
runner-specific lazy-binding path can still lack explicit preparation. D529
prepares that exact existing RAW reader and preserves both original recorded
clock reads, fault snapshots, conservative bracket and zero-fault gate.

Eight old/new SOFTWARE stand traces and native regression/sanitizer checks
establish this preparation repair, not runtime11's precise faulting instruction
or page. That physical fault remains unlocated. No passing hardware qualification
is guaranteed and no failed qualification may be accepted or automatically retried.
The live path is stage17_fixed_action.cpp:5205; the path at5352 is a test worker.

This limitation was independently reviewed before runtime12 launch. It calls for
accurate causal wording, not a threshold change, another implementation change,
extra probe, extra measurement or adoption of historical qualification authority.
