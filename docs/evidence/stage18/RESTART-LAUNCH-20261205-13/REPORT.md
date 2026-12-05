# Runtime13 launch on 5 December 2026

The Stage 18 exploratory demo service started at 14:47:42 Moscow. Its campaign window opened at 14:48:38. At 14:48:57 systemd reported the original invocation `efde84cab7c64f18bfd9da9aea93319b` active with PID 663517. The service copied all 216 files from the 72 original sources and entered independent source verification. Accepted captures were 0/360. Hardware qualification, Q15, the first live checkpoint and final custody are pending.

The clean operator release is `12692f73c444c0cba9b90fb83ec8b07c531e5654`. Its checkpoint writer and reader use the same 8 MiB limit. Full control validation now uses the finalizer's existing 64 MiB limit. Offline checks on the retained first capture verified the control snapshot and both primary streams in each phase. Full-control size and operational deadlines remain finite for later captures. [Repair and verification](../RETENTION-D531-20261205-01/REPORT.md).

All 43 stand software checks passed, including the end-to-end finalization case in normal and debug modes. The suite reported 788 Python cases with two optional skips and 60 native cases. Installation verified 132 bindings to prior evidence. The admission check completed before the run was armed. The duplicate 71,921,012-byte PC transport was removed after installation verification. All failed raw evidence remains on the stand.

The prelaunch estimate for both blocks and all 360 captures is 40–60 hours, approximately 7 December 06:47 to 8 December 02:47 Moscow. The service has a 323,120-second allocation inside the four-day operational cap. The first failure stops the run and triggers restoration. This launch record is a point-in-time observation.
