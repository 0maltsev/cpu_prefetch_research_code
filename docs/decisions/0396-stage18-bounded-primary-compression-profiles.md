# D396: bounded primary compression profile comparison

Status: ACCEPTED ENGINEERING WORK under the owner's archive-optimization and
Stage18 continuation instructions. No scientific numerical freeze, experiment,
production storage-policy admission or working-copy release is authorized.

D394's conditional storage worksheet needs additional primary compression when
supplemental pilot evidence is retained. Test the existing lossless predictor
and column transform with four explicit zstd1.5.7 levels:3,5,7,9. Choose no new
production default. Default level3 keeps its existing ID/options/bitstream;
other profiles carry their actual level in the ID and metadata. Constructor
selection is read-only through the public API. There is no automatic/per-frame
level selection. All window, checksum, content-size, dictionary, thread and
sealed-library requirements remain unchanged. Unsupported types/levels fail.

Canonical observations, FULL/invalid bytes, source identities and scientific
methods do not change. The shared-source/primary/joined custody machinery
continues to require its exact profile and complete reconstruction. A reader
cannot silently admit an archive declared under another compression profile.
Old evidence/source closures remain unchanged; each new candidate binds the
actual new closure before qualification. Timed measurement code is untouched.

First exercise local real-library/file tests for each level, original level3
fixture compatibility, incorrect levels/profile reads and nondefault source
recipe publication/reopening. Then run a bounded, read-only whole-capture
software comparison on four authenticated retained primary archives. Read each
original once; transform each canonical block once, compress/decompress at all
four levels and verify every reconstructed block and full canonical hash.
Verify the original complete physical/canonical hashes and epochs at EOF.

The comparison writes no new raw or joined file. Encoded payload sizes plus
specified framing/header/footer costs are component-accounted estimates, not
a newly published durable-container proof. Check level3's complete accounted
size against the original D392 actual published size. Record actual compression
call time separately from transformation, input verification and total time.
No compression timing is a CPU-prefetch performance claim.

Use one retained capture for this finite engineering comparison, not treatment
effects or a scientific sample-size decision. It cannot establish all-context
or long-window compression. Any candidate must later pass durable publication/
reconstruction and full profile/resource admission before use. Scientific
adequacy must determine supplemental pilot and confirmatory counts. A purely
illustrative four-pilot-block capacity threshold is not a chosen pilot design.

[Comparison, exact sources and limitations](../evidence/stage18/PRIMARY-D396-20261129-01/REPORT.md).

Actual comparison:38 custody/profile cases, six registered suites and repository
checks pass. The stand comparison completes in86.776s, verifies all four original
archives and1834 blocks, and reconstructs every canonical byte at all levels.
Component sizes are126,654,248 /121,909,331 /116,397,481 /115,060,649 bytes for
levels3/5/7/9. Level7 is fastest among tested choices crossing the fixed-control
illustrative capacity threshold; no production choice follows. The proportional
control-growth sensitivity exceeds capacity even at9 for the illustrative four
extra pilot blocks. Actual control-layout/reader budget and scientific pilot
adequacy remain unresolved. No experiment, data publication or release occurred.
