# D438 — Sealed source handoff

The separate Stage18 source channel transfers exactly two original, read-only,
fully sealed BE sources into the fixed native D414/D415 loader. It binds the
original scope, window, capture, source coordinates, actual descriptor identities,
finite vector budget and original loading deadline. Native code owns the loaded
vectors and closes the received descriptors before reporting LOADED. The parent
independently checks the pinned quiescent worker's FD table and unchanged source
offsets, then releases its own pair before replying RELEASED. Native acquisition
returns only after that reply.

An uncertain attempted transfer invalidates the source owner before ordinary
local cleanup. Every failure stops without retry; original bank bytes and
failure diagnostics remain retained. The supervisor still owns failed-process
termination and reaping. D437 checkpoint messages remain descriptor-free.

See the [lifetime decision](../../../decisions/0438-stage18-sealed-source-transfer-lifetime.md)
and [preparation plan](../../../STAGE18_PREPARATION_PLAN.md).

Independent review reproduced a false release sent by a foreign process holding
an inherited controller endpoint while the original source pair remained active.
SO_PEERCRED alone identified the socket creator. Both native receivers now enable
SO_PASSCRED and require exactly one matching controller PID/UID/GID credential on
each reply; source offers still require exactly two rights, and releases and
checkpoint ACKs remain free of rights. Explicit foreign-PID regressions cover all
three replies. D437's previous stopped-stream socket behavior is preserved.
The retained [source baseline observation](d438-source-auth-before-observation.json)
is explicitly a selected-field transcription from the completed reviewer tool
session; [source offer rejection](d438-source-auth-after-both.log),
[source release rejection](d438-source-auth-after-release.log) and the
[original checkpoint acceptance](d437-checkpoint-auth-before.log) retain their
separate evidence labels. The two reproduction scripts are also retained.

All31 native source cases and63 native checkpoint cases pass normally and under
ASan/UBSan (64 registered checks in each mode). The complete source trace covers
1440 ordered handoffs. All18 Python source-parent cases pass normally and under
Python debug allocation; the debug integration uses the sanitized native peer.
Existing14 source-owner compatibility cases pass. The8 checkpoint integration
cases are also recorded in both Python modes. Formatting, targeted clang-tidy,
protocol/schema fixtures and canonical checks pass, including485 implementation
schemas. Six changed Markdown documents have no bad local links; the global
checker still reports17 preexisting links in unchanged historical documents.

Initial failed checks remain retained. Software timeout fixtures previously
expired during cold family construction or before transfer; their own finite
setup/loading/trace budgets are now explicit and timeout injection occurs after
a real rights transfer. An added checkpoint shutdown was removed to preserve the
existing stopped-socket contract. These corrections change no research deadline,
window, count, source, gate, recovery rule or other scientific choice.

Verification results are recorded in verification.json with retained logs and
source/image hashes. These are software fixtures with real local sockets, sealed
memfds, source hashes and native loading. They perform no native capture or
hardware operation and establish no empirical result.

Stage17 remains complete. Stage18 is unlaunched and readiness is BLOCKED. No
research measurement, stand command or operational window was started here.
Remaining launch work is the full native session/dispatcher and bounded encoded
retention/final family/cleanup/exit evidence, reviewer trust/access/review, actual
stand source/resource/runtime/clock/Q15 qualification and exact release/readiness
admission. The fixed 26h41m20s windows/recovery lower bound is not a measured total
runtime estimate; provide the measured estimate before launching.
