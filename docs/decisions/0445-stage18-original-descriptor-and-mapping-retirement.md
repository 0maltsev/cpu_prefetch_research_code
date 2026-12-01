# D445 — Original descriptor and mapping retirement

D441 requires original guards and descriptor/mapping aliases to retire before
working-copy release. D444 proves its own readers close, but that does not prove
the controller and native process have no other aliases. Add a bounded live
procfs observer bound to an actual same-owner encoded capture and pinned native
child. This changes no scientific choice or existing checkpoint protocol.

Inspect all open descriptors by device/inode and all file-backed mapping records
in both live processes, including mappings whose original descriptor has closed.
Keep the observer's own descriptor enumeration alive while inspecting self/fd.
Bracket the observations with exact process/start/task/child identities, check
the descriptor census again, and retain actual counts and hashes. Bound map bytes,
FD entries and the original deadline explicitly. Fail on races, unreadable state,
unexpected threads/children, changed ownership/bindings or clock regression;
do not retry. Rechecking an owned observer performs a new actual census.

The caller still owns the authenticated checkpoint handshake and must hold native
blocked through consumption. Procfs task state does not establish that handshake.
This observer covers the two qualified processes, not arbitrary privileged actors.
It neither rehashes originals nor proves exit, admission, release or ACK. It can
be used again after a later quarantine move because its targets remain physical
identities rather than mutable pathnames. Release must separately authenticate
the moved bytes, close its readers, recheck aliases and durably complete its ledger.

Verification uses temporary software observations and real Linux child/FD/mmap
operations, including an independently isolated mapping-only alias. Actual pilot
release and continuation remain blocked by exact admission and later integration.
