# D497 — Make the resident control-node quota an explicit engineering input

Keep all87 monitoring sources, all requested sample groups and observations,
the frozen360-capture demo declaration and scientific controls unchanged.
No observation may be clipped to fit a parser. No current run, source bank or
physical qualification is started or changed by this decision.

The retained D495 control capacities permit18,407,616 environment raw-byte values
across the requested sample groups, before keys, read records and other resident
metadata. The parser's implicit10,000,000-node ceiling is therefore smaller than
that declared worst case. This is a capacity mismatch, not an observed hardware
size, memory sufficiency proof or reason to reduce monitoring.

Add the positive explicit `resident_nodes` quota to the existing frozen Limits
value. Preserve the legacy10,000,000 default and all existing positional calls.
Use the chosen quota at the resident-node check. Existing byte/hash/depth/text,
deadline, scratch and page-array checks remain enforced. Preserve original wire
bytes, usage-report fields, source ownership and provisional-array semantics.
Disk-backed page values continue to consume their separate scratch quota and
must not be charged as resident objects. Exceeding any quota fails the complete
control; it never yields a partial document.

This adds no admission or automatic quota increase. The fixed qualified launcher
must select and freeze its actual parser/node/process limits from the complete
resource model before collection. Existing immutable Limits and their full
`vars()` binding in the demo controller keep that choice in its prospective
analysis seal. The whole memory/time budget remains unqualified here.

All11 reader cases pass normally and with Python debug allocation. All three
registered reader/control/final-archive compatibility checks pass. No C++
measurement behavior changes; the independent native component build remains
on its clean D496 source revision.

[Verification](../evidence/stage18/DEMO-CONTROL-QUOTA-D497-20261202-01/REPORT.md).
