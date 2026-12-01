# D447 working-copy release and credits

The fixed release mechanics and restart accounting pass all13 software cases
normally (143.42s) and with Python debug allocation (174.38s). All40 version1
storage cases and14 original-analysis/retention cases also pass. Formatting,
protocol/schema fixtures and canonical checks pass, covering490 implementation
schemas. Emitted scope2, intent, completion receipt and live snapshot validate
against the strict schema, including authority-flip rejection.

A separate scope2 owns release-intent, hold and receipt directories. Version1's
format/behavior remain append-only; scope1 data is not adopted for release.
Shared base hooks retain its existing ordering and accounting. The D444 bridge
accepts only the two exact owned Store types, never an arbitrary subclass.

The sequence rehashes seven originals, closes readers, checks both live processes,
fsyncs intent, atomically moves each exact file without overwrite, fsyncs both
directories, verifies the moved inode/mtime/full hash, closes its reader, rechecks
aliases and unlinks/fsyncs hold. It then fsyncs original/hold directories and
publishes completion. Workspace credit follows durable completion only; archive,
BE dependencies and the original-derived analysis record stay retained. Held
plaintext is conservatively charged to archive quota; rename free-space checks
reserve directory metadata without requiring another payload-sized allocation.

Tests cover completed release and both-backend reconstruction of all seven
deleted fixture originals, preserved analysis, exact credit/reopen agreement,
JSON/constructor rejection, changed-original hashing, native descriptor aliases,
rename refusal, protected hold names, unlink refusal, completion-write failure,
repeated release rejection, reappeared original names, out-of-order lexical
transaction IDs and a fresh later-original charge. A deadline expiring during
hold reservation causes no rename. Incomplete intent/hold states get no credit
and block reopening; no repair or retry is provided.

All inputs and deletion targets are constructed software fixtures in owned
temporary directories on this PC. Tests explicitly construct the private
admission capability; **no public production admission issuer exists here**.
The later fixed issuer must establish actual namespace/code/codec/resource,
physical/readiness and authenticated native-checkpoint gates before minting one.
A hash in saved JSON is not such a capability. This packet establishes mechanics
and recorded consistency, not production admission, checkpoint blocking, ACK,
scientific validity, native exit or a new Stage18 run. The native codec sources
are unchanged; Python debug checks cover the new Python/ctypes/filesystem path.

Stage17 remains complete. Stage18 remains unlaunched and BLOCKED. D442 removes
the independent-reviewer requirement. Next: connect the live release completion
to the v2 checkpoint acknowledgement and native backend, implement the exact
admission issuer and final family/exit custody, and qualify complete stand
source/layout/resources/runtime/clock/Q15/control/masked-access and clean release.
Persistent Store ownership also needs bounded per-capture deadlines before its
reopen/pinning costs can be treated as qualified. No stand command, research
measurement, source generation or stand-data deletion occurred in this step.
