# D525 complete native sink headroom repair

Runtime07 correctly stopped before native waiting entry/start grant. Its admitted
sink allowed output+32768 bytes while the unchanged qualified native worker
requires output+65536. The Python service-plan validator now requires the existing
64KiB native entry ceiling before source replay. The new runtime08 prospective
plan adds only32768 sink bytes; session output, archive quota/reserves, full matrix,
rates, clocks and scientific interpretation remain unchanged. Historical plan07,
clock schemas and all prior outcomes remain preserved.

Focused regression originally accepts the invalid32KiB and64KiB-minus-one cases,
then rejects both after repair and accepts inclusive64KiB. A separate adjacent
file-bound test confirms3241 rejection and3242 acceptance; its initial fixture
message expectation and old-plan headroom error are retained. The corrected
prospective plan passes15 checks. Five affected suites report196 cases across
normal/debug modes; namespace's final08 observer route additionally passes13 cases
in each mode. All524 implementation schemas pass. These are SOFTWARE checks only.

The actual qualified production worker's no-start-grant integration remains
for the stand, using the current plan's complete numeric budgets and195120-second native runtime, requiring old32KiB and
one-byte-short rejection and exact64KiB waiting-entry acceptance. Local execution stops before native launch at managed credential/procfs boundaries;
failed logs and the final frozen source hash remain. No hardware
qualification, accepted source generation, operational Window or measurement is
permitted in that software fixture. Native production bytes and their existing
sanitizer/generated-code qualifications remain unchanged; Python debug allocation
is the relevant additional memory check for this Python-only repair.

Runtime08 uses fresh package/recovery/Window/Q15 carrier9/source reservation8.
Original72 sources stay under runtime04 byte authority and require fresh replay.
Runtime07's exact10 control records plus reservation are separately preserved;
39 total historical epochs guard prior attempts and D521 restoration. The new
history gate rejects changed records, native output, Store transactions and wrong
invocations without adopting closed qualification owners. Five targeted tests pass.

One fresh run remains conditional on clean operator source,37 complete root stand
SOFTWARE checks including actual native prestart, protected installation and actual
no-Window admission, and disclosure of a complete calendar ETA. Planning remains
40–60h, total finite allocation323120s,96h hard cap,9December21:00UTC article target,
first-failure stopping and no automatic retry. No runtime08 experiment is claimed
by this preparation packet. Stage17 remains historically complete; Stage18 incomplete.
