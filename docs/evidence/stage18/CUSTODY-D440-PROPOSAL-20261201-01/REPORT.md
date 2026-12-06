# D440 — Reviewable pilot custody policy

The [policy proposal](../../../decisions/0440-stage18-stand-only-custody-proposal.md)
and [exact machine scope](../../../../config/stage18/proposals/d440-stand-only-custody-v1.json)
are proposed, not accepted. The existing Stage17/S180 exceptions do not cover the
Stage18 pilot. D402 requires its own stand-only custody/release approval; D033
provides the post-measurement lossless storage-policy route.

The read-only SSH observation records the actual unchanged boot,32 online CPUs,
about261GB available RAM,5.97TB free storage and no active research services.
No hardware setting, source or experiment was changed. The proposed5TB archive
quota plus512GiB workspace,256GiB scratch and16GiB reserve leaves exactly
126,547,378,176bytes against that observed free capacity. Actual future pilot
storage and complete runtime remain unqualified; this is not a launch estimate.

All observations, failed prefixes and source/recipe dependencies stay retained
losslessly. Conditional working-copy release requires durable publication,
complete native/reference byte/hash reconstruction, safe guard retirement,
exact original identity checks and a durable release ledger. Sole-domain loss
risk is explicit. Exhaustion stops incomplete without retry or matrix reduction.
Historical data and future confirmatory families are outside this scope.

Only metadata consistency, arithmetic, unchanged scientific/code bindings and
changed-document links were checked. No measurement, source preparation,
empirical qualification, deletion or new operational window was performed or
admitted. D439's separate native session integration can continue while storage
acceptance and the later exact readiness/reviewer/resource gates remain open.
