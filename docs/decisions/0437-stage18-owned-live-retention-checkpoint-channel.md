# D437 — Owned live-retention checkpoint channel

Date: 1 December 2026 (Europe/Moscow).

Stage18 needs a separate cold parent/native channel. S180's existing protocol
binds180 captures, an old blueprint and final `ARCHIVED_AND_RELEASED` custody;
extending it would silently weaken those contracts. Its implementation remains
unchanged.

The new channel binds the session, declaration, exact request, program scope,
source bank, original seven-day window, ordinal, phase run identities,
prospective-capture digest and original checkpoint digest. Requests and replies
are bounded canonical JSON over credential-checked AF_UNIX/SOCK_SEQPACKET. No
descriptor-bearing reply, unknown field, stale deadline, different binding,
implicit gate or retry is accepted. Ordinals advance only once per acknowledged
capture; failure permanently stops that channel. Valid FULL or a primary FAIL
is retained and returned as data, then stops further exchanges. Genuine
UNRESOLVED remains separate from absent or failed analysis.

The parent retains its original source owner/pair in the creating process/thread.
D436's guarded live analysis remains active through pending publication. A fixed
local-retention component pins and fsyncs the seven original files and their
directory, durably publishes the bounded analysis and a separate immutable
receipt, and returns a live owned handle. Before ACK the parent checks that
handle, exact pending identity, independently reconciled counts and the parked
owned native process. A historical receipt alone cannot supply this live handle
or attest process exit. No callback, executable, codec or scientific method is
selected by a packet.

Local fsync evidence proves only the recorded filesystem operations. It supplies
no storage-policy exception, independent backup, compression/release permission,
full D429/D430 validation, final shared-context cleanup, native/controller exit,
physical qualification or experiment authority. Global storage, resources,
review/access and exact launch admission remain prerequisites outside this
component. All partial records and failed originals remain retained; there is no
automatic retry or deletion. Synchronous deadlines cannot preempt arbitrary
blocking filesystem calls; the actual supervisor/watchdog remains required.

This is an engineering implementation of D402/D433/D436, with no change to
scientific counts, horizons, sources, seeds, gates, recovery, storage policy,
analysis conventions or the original operational cap. Source-descriptor transfer,
the full native session/dispatcher and final family/custody/exit integration still
need their own verified connection before launch. No experiment is started.
