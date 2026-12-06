# D472 — Fixed demo source transport and encoded checkpoint channel

Provide a separate fixed native demo source constructor and encoded demo checkpoint
constructor. Both bind exactly four days and 360 ordinals; full public constructors
stay seven-day/1,440. The source stream rejects an immutable definition from the
other profile before transfer. Demo checkpoint transport accepts only the existing
encoded-and-released ACK variant; no demo local-retention constructor, negotiation
or fallback is exposed. Every actual FAIL/UNRESOLVED gate remains unchanged in
feedback. Only demo primary low-count FAIL is informational; measurement FULL,
count mismatch, missing feedback, wrong Store/admission binding, malformed packets,
credentials, rights, deadlines or repeated ordinals still stop and poison the stream.

The Python demo source and encoded-checkpoint classes are separate fixed entries.
They require a strictly replayed demo declaration and four-day scope; the encoded
entry additionally requires the exact accepted DemoStore type. Old public classes
reject demo scope/declarations. Limits and continuation derive from the frozen
complete declaration, not a caller count or ACK-negotiated policy. Source loan,
remote FD closure, actual offset/alias observation, local retirement and RELEASED
ordering remain unchanged. Actual retained/released handles remain mandatory;
serialized JSON cannot advance a checkpoint stream or create release authority.

Normal and native ASan/UBSan checks pass: 92 checkpoint cases including seven demo
cases and all existing cases, plus 32 real sealed-source transport cases in each
profile. The demo trace runs exactly 360 exchanges; the full trace remains 1,440.
Nineteen Python/native demo source cases pass normally and with Python debug plus
the sanitizer peer. Six demo checkpoint-controller construction/rejection cases
pass normally and with Python debug, without skips. The full source-parent and
encoded-checkpoint integration entries pass. Formatting, targeted static analysis
and 502 schemas pass. Tiny source rates and constructed ACKs are SOFTWARE fixtures;
no physical capture, scientific source bank or production release issuer exists
from these tests. The checkpoint-controller tests do not invent a successful live
original-derived ACK. The original-capture pipeline remains a separate next gate.

A fresh constructed demo-original probe confirms that the unchanged full checkpoint
grammar rejects demo measurement windows, block IDs, block role, stage and warmup
regime. Preserve that rejection as compatibility evidence. Next add a separately
selected demo original/analysis grammar, prove the complete original-to-archive/
release/ACK path, then complete native entry/journal and fixed supervisor. The
full validator must remain strict. No scientific choice is missing or changed:
this implements the already approved D463/D464/D466 design.

No stand commands, hardware mutations, operational window, research sources or
measurements occur in this slice. Target validated data before 10 December 2026
Europe/Moscow under the accepted four-day ceiling. A complete measured budget and
exact clean-release/physical admission remain mandatory before launch.
