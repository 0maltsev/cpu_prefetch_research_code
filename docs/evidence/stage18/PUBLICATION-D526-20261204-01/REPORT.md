# D526 controller-thread publication repair and verification

Runtime08's main-thread sink creator620339 and controller publication thread620352
cannot share the original thread-bound sink. The first artifact rejects before
confirmed creation; main-thread metadata writes still succeed. The focused old
implementation regression fails with the exact underlying diagnostic
`publication owner PID/thread differs`, matching this failure boundary.

The fixed native caller explicitly selects a serialized same-process cold sink.
The default thread-bound factory is preserved. Nonblocking recursive locking
protects complete publication state; a competing caller cannot change the active
writer, while same-thread reentry keeps its failed-prefix latch. Forks reject
before touching inherited synchronization. All exclusive-name, directory identity,
quota/reserve, original deadline, short-write,0400/file fsync/close/directory fsync
and no-retry guards remain. Failure observation is atomic. The journal now retains
an underlying sink error before its generic receipt diagnostic. Nothing is added
to the measurement loop; source bytes, clocks, settings and statistics are unchanged.

Fresh normal/ASan-UBSan/TSan checks pass29 sink and3 fixed cold-composition cases
per mode (96 scoped executions), with zero findings/skips. They verify six
constructed payloads on a joined controller thread, actual encoded Journal and
directory sink, closed0400 exact bytes, main-thread checkpoint/native-record/ledger,
concurrent rejection, fork/reentry and durability/cleanup failure behavior. Hardware
and worker returns are explicit SOFTWARE doubles; no capture envelope, experiment,
accepted source generation or operational Window runs. The native backend's full
1440-slot matrices are not rerun by this focused three-case profile. Initial
compile/cache/fixture expectation failures and the original red result remain.

Native source e203ea50b2b475f831911168fbb108dedf3e3bc5 is sealed. Its isolated
clean GCC16.1.1 Release passes29 sink tests, the3 fixed publication-composition
cases and worker-publication compatibility tests. Original strict generated-code
checks and the actual worker's discovery audit pass. The final actual-worker
S180 audit and its binding regressions also pass, giving15 scoped strict reports.
The first180-second tool timeout remains preserved; the unchanged audit passes
with360 seconds and the same binary. No native rebuild or experiment restart
occurs during that continuation. Clean source before/after is verified. The
6,997,880-byte worker SHA256 is
`2c73c4b8a487945fbde84f85c6827c77c6ca8dcf00947715675afc992bcf5dbf`.
The3,382,552-byte SOFTWARE fixture SHA256 is
`de126c503d824053802343fb0ee568b67a048914e47c75a48d05c6b1834573f1`.
The selected Release worker-publication compatibility suite reports10 passing cases.
All reports, commands and exact manifest bytes remain underrelease/.

The new operator profile4 distinguishes the repaired worker revision from12
unchanged aaac33b7 production components and the5f7b1e85 clock helper. Q15 retains
its independently qualified legacy revision. Execution-admission4 records both
lineages; Q15 carrier10/source reservation9 use fresh09 paths while historical
schemas remain byte-identical. Five affected Python suites pass210 normal/debug
cases, including explicit worker-versus-Q15 source selection;525 implementation
schemas pass. The new history gate separately verifies20 exact runtime08 records
plus reservation, making60 total historical epochs. Changed evidence, unknown
native prefix, Store transactions, wrong invocation and contradictory grant facts
reject without deletion or adoption of closed qualification owners.

The frozen39-command stand SOFTWARE qualification, protected installation,
actual no-Window admission and complete calendar ETA precede one requested
runtime09. Keep180 settings/two blocks/360 captures, original72 source bytes with
fresh replay,5s warmup/1s measurement, CLOCKv3 and strict verdicts, all correctness/
loss/control/custody gates,323120s finite service allocation,96h ceiling and
9December21:00UTC article target. Stop on first failure with no automatic retry.
No runtime09 experiment is claimed by this preparation packet. Stage17 remains
historically complete; Stage18 incomplete.
