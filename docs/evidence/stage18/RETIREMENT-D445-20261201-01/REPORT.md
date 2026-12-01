# D445 live original alias observations

Stage17 remains complete. Stage18 is unlaunched; D442 removes the independent
reviewer requirement. The new owned observer closes one release precondition:
actual file-descriptor and file-backed mapping censuses in the controller and
its pinned native child, bound to the exact D444 encoded capture.

All10 cases pass normally (42.79s) and with Python debug allocation (50.42s).
They cover parent/native descriptor aliases, mapping aliases after the original
descriptor closes, a mapping-only parent alias with no retained duplicate FD,
unexpected threads/children, changed process identity, explicit FD/map/deadline
bounds, unreadable/racing procfs state, combined read/close failure, foreign-thread
access, historical JSON rejection and latched failure after an actual native
alias. Real D444 custody supplies the integration handle; its original files
remain byte-identical. A temporary software-file rename verifies physical identity
tracking through a quarantine-style move. The emitted observation passes its
strict schema, including authority-flip rejection. All489 implementation schemas,
formatting, protocol/schema fixtures and canonical checks pass.

Descriptor enumeration keeps its own directory iterator alive while statting
self/fd entries, avoiding a false disappearance caused by closing the iterator.
The recorded parent FD count includes observation descriptors. Mapping records
are checked by device/inode, independently of names. Process/start/task/child
identities and repeated descriptor censuses bracket each read; the owned observer
rechecks the actual kernel on every call. No automatic retry is implemented.

All captures are constructed software fixtures. The stand was not accessed.
This verifies the two-process observation mechanism, not checkpoint blocking,
original-content rehash, process exit, scientific validity, admission or release.
The qualified caller must retain the authenticated checkpoint handshake through
consumption. No raw-copy unlink, production working-space credit or checkpoint
ACK is supplied here. Next: connect the observed retirement to the admitted
quarantine/hash/release transaction and durable ledger before native v2 ACK.
No research measurement, source generation, data deletion or window start occurred.
