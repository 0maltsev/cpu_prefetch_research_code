# D428 — Owned native capture and final original checkpoint

The separate worker now retains source-owning D415 handles across the actual
native call and D426 publication, then writes a checkpoint of the returned final
cleanup result. It preflights identities/layouts, maximum output capacity and
finite phase/drain deadlines. Failed writes preserve matching receipt prefixes
and explicit uncertainty; duplicate callbacks never write a second capture.
Exceptions preserve null unknown final observations. No scientific effective-count
result is manufactured.

Ten native worker cases cover all paired settings,200seconds/eighth block, caller
binding/handle mutation, preflight rejection, partial/false/throwing receipts,
native/cleanup failures, duplicate callbacks and metadata quotas. Review added
a separate post-write checkpoint deadline result: a late verified receipt stays
retained but cannot establish an on-time exit. The shared D426 test fixture was
extracted without changing its eight original test bodies. Initial focused checks
passed18/18 before this additional deadline case. Initial lint findings required
documenting intentional ownership and retaining bounded checkpoint error details.

The cross-language checker binds all seven emitted originals, compares final
checkpoint identities/receipt hashes with the original control, reconstructs both
four-event joins and rejects eight schema mutants. Final commands/configurations,
exit codes and scope are recorded in [verification](verification.json); normal and
sanitizer software proofs bind their exact test images. **All41 affected registered
checks pass normally and under ASan/UBSan**; final test-wrapper repairs also pass
all11 worker checks in both builds. Protocol validation passes480 implementation
schemas; formatting and targeted static analysis pass. The four-TU scan found no
production issues; the changed test wrapper was rechecked after its ABI/optional
lint fixes.

```sh
python3 -B tests/test_stage18_native_worker_v1.py --native \
  build/stage17-s180-native/dev-gcc16/cpu_prefetch_stage18_pilot_worker_tests
python3 -B docs/evidence/stage18/WORKER-D428-20261130-01/verify_packet.py
```

These are **TEST_LINKED_WORKER_AND_ORIGINAL_CHECKPOINT_ONLY** results. Test-only
ELF wrapping replaces the native envelope and controls the late-clock case. It
does not exist in the production worker target. Sealed tiny source bytes and the
mapped software raw runtime are real software inputs, with simulated placement/
locking/affinity; wrapper cleanup observations are constructed. Only R0 supplies
software raw phases; other package cases test bindings with absent observations.
No native envelope/MSR, physical restoration, timed recovery, stand command,
research source generation or operational window was executed. Temporary synthetic
originals are checked and removed; no research raw data was transferred to the PC.

Matching sink receipts are not independent durable archive custody. The checkpoint
does not establish D424/D425 acceptance, physical cleanup, estimability or scientific
validity. Native completion, checkpoint existence and checkpoint deadline success
are separate facts. Input/work/output quotas do not qualify whole-process RSS,
complete time budgets or interruption of blocking native/sink calls. Publication
and checkpoint size failures can retain partial originals. There is no retry,
source release, artifact deletion or automatic advance on a failed handoff.

**Stage17 stays complete; Stage18 stays unlaunched and readiness BLOCKED.** Next:
guarded original checkpoint/D424/D425 integration, durable archive/frame custody,
numerical gates and the actual D427 transition/context backend, then whole resource/
runtime estimates, restricted access, independent review and readiness. No all-in
campaign ETA is established;26h41m20s remains only the fixed-window/recovery floor.

[Engineering decision](../../../decisions/0428-stage18-owned-native-worker-and-final-checkpoint.md).
