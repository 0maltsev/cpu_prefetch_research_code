# D489 historical schema fixture repair

Baseline:15 authority cases passed and one positive historical-schema case failed
because current runtime size6148496 was supplied to a schema pinned to6152256.
The repaired schema-only fixture uses independently hash-pinned D366 clean runtime
metadata, committed in7896d3f. The schema under test supplies no expected values.
Current-runtime signatures remain on their current image. Added negatives keep
runtime/release hashes, extents and source revision strict.

All16 authority cases pass in the implementation run and independent coordinator
Python-debug run. All16 demo signature compatibility cases pass with Python debug
allocation. Only test fixture logic changes; production, historical schemas,
completed Stage17 results and scientific design remain unchanged. No native code,
sanitizer, hardware qualification, source generation or experiment is claimed.
