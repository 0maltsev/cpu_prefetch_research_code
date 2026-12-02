# D489 — Keep the historical Q15 schema test on its historical release

The historical S180 Q15 authorization schema freezes a6152256-byte image, while
the test context now takes the current6148496-byte runtime. That mixed-version
positive fixture caused the independently reproduced D486 failure. Use D366's
hash-pinned clean-runtime observation (commit7896d3f) to construct separate
historical R/W SOFTWARE contexts for this schema-only test. Do not derive expected
image values from the schema itself. Keep all current-runtime signature/verifier
tests, production code, frozen schema and completed Stage17 evidence unchanged.

Preserve strict negative cases and add changed runtime/release extent/hash/revision
mutants. All16 historical/current authority cases pass in the implementation run
and independently with Python debug allocation; all16 demo signature compatibility
cases pass with debug allocation. No native behavior, hardware, scientific method,
measurement or execution authority changes. Evidence:
[verification packet](../evidence/stage18/DEMO-HISTORICAL-SCHEMA-D489-20261202-01/REPORT.md).
This resolves the software test failure disclosed by D486 without rerunning
Stage17. Demo launch still requires the pending actual supervision/admission,
final family/exit, measured budget and exact clean-release/stand qualification.
