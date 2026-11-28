# D390: prototype a reversible cold-storage timestamp predictor

Status: ACCEPTED ENGINEERING WORK under the owner's Stage18 preparation and
archive-optimization instructions. No scientific criterion or experiment is
changed. This is an **experimental transform, not an admitted archive codec**.

The owner approved D388/D389 and the shortest feasible multi-day campaign
using existing storage. The D387 horizon projections are diagnostic only.
Straight extrapolation of the existing archive and permanent joined outputs
does not establish an affordable confirmatory plan. Test a bounded reversible
representation before proposing further data collection or deleting evidence.

`tools/stage18_archive_predictor_v1.py` operates only on a cold primary block,
at most8192 rows/4MiB. Worker-specific logical layouts come from the existing
S180 primary format:15 producer words with five absolute/relative clock pairs,
or10 consumer words with four pairs, after an opaque retained row prefix.
The existing independent raw join checks the nanosecond/picosecond relation
using the exact factor1000; no hardware conversion factor is invented here.

Infer one uint64 prediction origin from the first raw/relative pair. This is
codec metadata, **not a measured or verified clock/platform state**. Replace
each relative clock word with its XOR residual against the predicted converted
value. Represent later absolute clocks as modular uint64 differences from
the first clock in that row. Reverse these operations exactly during decoding.
All original fields, arbitrary residuals, invalid bytes, flags, prefixes and
FULL sentinel values survive. The method requires no assumption that input
clock pairs are physically consistent. Inconsistent data must never be repaired.

For the feasibility probe only, apply the existing column/moddelta transform
after the new predictor and use the same installed zstd1.5.7 library and
explicit frame flags/window. Count8 bytes of new per-frame origin metadata
in comparisons. No old header/schema/profile/encoder changes, archive writes,
original data deletions, stand service changes or measurement-code edits occur.
The origin must be authenticated in any future versioned archive format;
canonical size/hash checks remain mandatory after complete reconstruction.

Nine tests cover independent producer/consumer goldens, opaque prefixes,
inconsistent clocks, FULL sentinels, arbitrary bytes, uint64 wraps, maximum
block size, geometry/metadata rejection and determinism. All pass directly
under Python development checks and through registered CTest. The existing
pilot metadata audit also passes. No native implementation changed, so native
sanitizer/codegen reruns are not applicable to this prototype.

The actual bounded stand probe samples two blocks for each of the four
phase/worker pairs. The current level3 baseline reproduces all original frame
bytes exactly. Every candidate reconstructs the original canonical block hash.
At level3, new compressed size including metadata falls51.57%; at level19,
62.08%. This is a small selected frame sample, not a whole-capture compression
guarantee. Python preprocessing cost is material; compression-call timings
alone are not end-to-end archive timing or evidence of a faster campaign.

Before any use: test full retained captures with source/hash provenance and
resource limits; design/version the complete decoder, frame/header and
implementation profile; verify full durable inverse and release behavior;
measure the native/cold cost and quota/workspace/scratch model; preserve all
old compatibility rejections. The existing qualified level3 encoder and
frozen native AE221 remain in use for their original scope. The prototype
grants no readiness, qualification, pilot or Stage18 execution authority.

Permanent joined output is a separate storage obstacle. The original pilot
retains216445449840bytes of joined data,240bytes per accepted event across
both phases. A future design must explicitly qualify its retention or
byte-exact reconstruction strategy before any working copy may be released.
No existing joined data is deleted by this work.

See the [actual frame probe and tests](../evidence/stage18/STORAGE-PROBE-D390-20261129-01/REPORT.md)
and [Stage18 preparation plan](../STAGE18_PREPARATION_PLAN.md).
