# D448 — Persistent Store ownership with bounded capture operations

Keep the D447 Store open across captures so its already verified source-bank
descriptors remain pinned. Reopening for each checkpoint would repeatedly hash
the growing bank. Add an owned `bounded_operation(deadline_ns)` context to the
version2 Store; version1 and all stored formats remain unchanged.

The campaign's original limits object is immutable. A context may replace only
its deadline, prospectively bounded by that lifetime and the original seven-day
window. All storage, analysis and release calls inside use this shorter deadline.
Reject expired budgets, nested operations and unfinished predecessors. Enter and
exit run the existing inventory, metadata and source-epoch guards; these do not
rehash pinned source payloads. Direct limit reassignment is not a transition.

Exit must occur before native acknowledgement. It requires completed release,
no pending publication and no active Store operation. Any failure poisons the
owner, including a nested failure caught by its caller. Restore the original
campaign limits on all exits for deterministic cleanup, without clearing failure.
Every encoded capture, release admission and release completion retains its own
original deadline. A later context cannot extend a previous capture's lifetime.

This changes no measurement duration, source draw, scientific gate, quota,
recovery order or operational window. It adds no acknowledgement, production
admission issuer, stand release permission or execution authority. The fixed
controller must finish this context and all source/replay cleanup before ACK.
