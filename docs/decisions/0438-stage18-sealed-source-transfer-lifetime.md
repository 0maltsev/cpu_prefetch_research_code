# D438 — Sealed source transfer and release ordering

Date: 1 December 2026 (Europe/Moscow).

The original source owner allows one active pair and checks local descriptor
aliases on release. Passing its descriptors to another process adds a remote
lifetime that those local checks cannot attest. Native capture must not start
merely because descriptor transfer or a metadata reply succeeded.

Use a separate fixed source channel, preserving D437's descriptor-free checkpoint
reply contract. Enable SO_PASSCRED on the native receiver and require exactly
one kernel SCM_CREDENTIALS matching the controller PID/UID/GID on every offer
and release; SO_PEERCRED authenticates endpoint creation, not the current sender.
Bind the full original scope/window, ordinal, phase identities,
prospective capture, source-bank report, source coordinates, finite vector budget
and original loading deadline. The parent acquires the exact verified original
pair and sends two read-only fully sealed BE descriptors. Native receives them
with CLOEXEC, checks all bindings/identities/offsets and loads through the existing
D414/D415 fixed source/capture implementation. All received handles close before
the native LOADED message. The parent independently checks the pinned, quiescent
worker's actual FD table and source offsets, then closes its active pair and
verifies local release before sending RELEASED. Only then may acquisition return
the owned native capture/vectors for later preparation. No capture is executed
by this channel.

Every error stops without retry. If descriptor transfer was attempted but remote
release cannot be established, invalidate the original source owner before its
ordinary local cleanup; a newly empty local FD table is not remote-release proof.
Keep original bank bytes, diagnostics and failure prefixes. The supervisor still
owns failed-process termination/reaping and restoration. A release reply is no
native/controller exit, physical qualification or experiment-admission proof.

Loading and closing are cold work outside the measurement loop and fixed idle
recovery. Reacquiring identical original bytes for later raw analysis is not
source regeneration or a new draw; it must use the same verified bank and hashes.
Neither this transport nor its metadata changes sources, seeds, offered rates,
counts, horizons, analysis, zero-loss/effective-count gates, recovery or storage
policy. The original source loading/lifetime/vector limits and seven-day window
remain in force. Whole-process memory/time and exact launch admission stay
separate. No experiment or operational window is started by implementation.

Independent software review reproduced a false RELEASED message from a different
PID holding the controller socket while the real owner still held its pair. The
initial native endpoint-credential check accepted it. The per-message check
rejects that sender for both offers and releases, closes installed rights and
stops without returning a capture. This repairs authentication without changing
the scientific design or granting execution authority.

The same sender-authentication requirement applies to D437 checkpoint ACKs. Its
native receiver also enables SO_PASSCRED, checks exactly one controller credential
and closes/rejects any rights. Its existing stopped-stream socket behavior is
preserved; process supervision remains with its caller.
No file descriptors are admitted on that reply channel. Endpoint identity and
actual message-sender identity remain independently verified.
