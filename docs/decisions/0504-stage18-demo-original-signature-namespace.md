# D504 — Preserve the original admitted signing namespace

## Observed failure

Clean operator `eca6985c` passes all 76 normal/debug stand SOFTWARE cases and
the private-dependency protocol checks. Its first actual supervised `check`
passes package authentication, recovery supervision and original-seven replay,
then stops at signer readiness. It signed the disposable SOFTWARE challenge
under the wrong hardcoded namespace `cpu-prefetch-stage17`. The unchanged
original verifier correctly rejects that signature. No source permission,
Window, physical qualification or research capture was created.

## Repair

Use the existing original namespace `stage17-owner-acceptance` and principal
`maltsev.oiu@phystech.edu`, as already required by the accepted Stage17 owner
execution path. Require both in the actual replayed trust context before
signing, and still verify the signature through the unchanged original
allowed-signers boundary. Keep the same key; do not broaden trust, replace the
allowed-signers bytes, invent a principal or weaken the verifier.

Add a regression that actually signs and independently verifies a disposable
SOFTWARE challenge using a fresh test key and the original namespace. Its file
owner/read and original-owner projection are explicit test boundaries, not an
assertion of actual root admission. Wrong namespaces reject before signing.

A separate import census also finds the cold reference join first imported
after initial supervision. Import it with the complete controller components
before that check, so later native codec setup cannot change the exact recovery
namespace. A fresh-process regression verifies its presence in the original
dependency closure. No native, measurement or scientific code changes.

## Custody and continuation

Retain the failed check, original clean operator package/profile, root software
results and installation receipt. Before replacing only the software package
and inactive unit configuration, require restored control, empty hardware lease,
no source permission and no campaign prefix. Preserve the existing admission
lock inode. This is a new bounded SOFTWARE admission check, not an experiment
retry or a Window reset. All observation retention and stop-on-first-research-
failure rules remain unchanged.

[Exact failure, tests and remaining gates](../evidence/stage18/SIGNER-D504-20261203-01/REPORT.md).
Stage17 remains complete. The prospective 40–60h range and 89.756h total finite
allocation are unchanged. Fresh clean release, stand checks and actual admission
must pass before the approved once-only demo sequence can begin.
