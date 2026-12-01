# D447 — Working-copy release and durable workspace credits

Implement D441's conditional release mechanics in a separate version2 store
scope, preserving version1's append-only behavior and historical stores. Share
the unchanged primary transforms and complete native/reference verification;
add fixed release-intent, hold and receipt directories. Scope2 is never adopted
from an existing scope1 store.

An actual D444 encoded capture, D445 live observer and opaque exact-admission
capability must refer to the same Store, original root/inodes, native process,
checkpoint and unchanged deadline. The capability has no public issuer here.
Only the later fixed exact-admission owner may construct it after actual
namespace, code/codec, resource/physical/readiness and authenticated checkpoint
checks. Software tests explicitly use the private constructor on their newly
owned temporary fixtures; they establish no production admission or permission
to delete stand research files. No runtime software-mode override is introduced.

Rehash every exact original and close all readers, observe both processes, then
durably publish intent. Move each of the seven original files atomically without
overwrite into same-device hold, fsync both directories, verify the moved inode,
mtime and complete original hash, close the reader and recheck all aliases before
unlink and hold-directory fsync. No path, inode, scope, outcome or deadline may be
substituted. Preserve the analysis record and all archive/dependency data. Failed
or low-effective-count scientific outcomes do not justify deleting observations;
the complete original bytes remain in verified archives.

Only after all seven unlinks and directory fsyncs publish a durable completion
receipt and apply workspace credit. Missing names alone never grant credit.
Intent without completion is explicitly uncertain, blocks reopening/continuation
and receives no credit. No automatic retry, recovery, repair or overwrite is
implemented. Held plaintext counts conservatively against the archive quota;
the same-device rename itself requires directory reserve rather than free space
for a second payload copy. Whole-pilot admission must include this transient hold.

Replay completed receipts in capture order when checking historical accounting.
Later capture publication requires the prior capture's release completion;
released original pathnames cannot be reused. Restore only recorded consistency
and credits, never a new live release/ACK capability from JSON. A returned live
completion rechecks its actual archived metadata, receipt, absent original names,
held namespace, process identity and alias state before consumption.

This changes no measurement design, source selection, counting rule, loss/effective
count gate, numerical method, recovery or storage quota. Actual production release,
v2 ACK, native dispatch and full lifecycle/stand qualification remain unadmitted.
