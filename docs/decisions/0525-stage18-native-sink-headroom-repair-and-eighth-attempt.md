# D525 — Complete native entry headroom; one requested runtime08

The owner requests "fix it and start new run" after runtime07 stopped before
native waiting entry with `Stage18 complete native sink budget differs`.
The exact admitted plan reserves32KiB beyond session output while the qualified
native worker requires64KiB. Python admission incorrectly permitted32KiB.
This engineering contradiction is not a new scientific design decision.

Require the existing native64KiB entry ceiling in prospective Python admission
before creating a Window or replaying sources. The new runtime08 plan increases
only sink total bytes by32768, retaining session output, disk reserves and the
5TB archive quota. Test old32KiB and64KiB-minus-one rejection and inclusive64KiB
acceptance, and compose the actual qualified worker's no-start-grant boundary
with the current plan's complete numeric budgets. Do not change native production
bytes, clocks, requested hardware state, observations or measurement loops.
Normal/debug Python checks and actual native-process integration are relevant;
existing native sanitizer/generated-code qualifications remain attached to their
unchanged image hashes. A software waiting entry grants no measurements.

Authorize one prospective runtime08 after verified repair, clean operator source,
stand software checks, protected exact admission and a complete prelaunch ETA.
Preserve attempts01–07, both diagnostics and D524's recorded root custody transfer.
Verify runtime07's stopped original invocation, signed admission, absent native
output/start grant, successful restoration and selected clock/Q15 history without
adopting any closed physical owner. Reuse all72 original runtime04 source bytes,
freshly replayed under new reservation/Window/Q15/physical ownership. No automatic
retry or campaign reset follows another failure.

Retain CLOCK-QUAL-LMRV3-DEMO-ONLY and original strict verdicts; all180 settings,
two balanced blocks/360 captures,5s warmup/1s measurement, original offered rates,
correctness/loss/control/custody gates and stand-only lossless raw storage remain.
The complete planning range remains40–60h after launch, not a guarantee. Keep
323120s finite service allocation,96h operational cap and9December21:00UTC article
target. Stop and restore at first failure. No top-up, source redraw, low-count
repeat, Stage17 rerun, OS tuning, reboot or formal confirmatory claim is added.
