# D435 — Recovery A acceptance and native implementation

The owner selected **BASELINE_H0_THEN_APPLY** and approved **oleg** as the
designated Stage18 reviewer. Exact conversation replies and hash bindings are
preserved in [owner-acceptance.json](owner-acceptance.json) and
[reviewer-designation.json](reviewer-designation.json). Approval of an assignment
does not attest independence, account/key identity, enforced access or completed
review; those fields remain unverified. No signature is claimed.

The [accepted amendment](../../../protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-RECOVERY-ORDER-A-v1.md)
and [composed method selector](../../../../config/stage18/approved-method-d402-d433-a-v1.json)
bind the original D402 method and exact selected D433 profile. Original proposal,
draft and selector bytes remain unchanged. `verify_acceptance.py` checks these
bindings without granting execution authority.

The fixed native recovery boundary verifies full original H0 before and after
the sixty-second controlled idle interval, then applies the next declared state.
It retains actual RAW statuses/overshoot, separate original MONOTONIC-window
checks, application/restore bounds and independent complete-value observations.
Clock/window failures never suppress necessary hardware restoration. A partial
application failure's internal restoration receives an explicitly conservative
interval starting at the original application begin, with the later explicit
restore-call observation retained separately. See [D435](../../../decisions/0435-stage18-recovery-a-acceptance-and-reviewer-designation.md).

The first 34-case normal and ASan/UBSan runs passed. Source review then found
missing window rechecking after initial baseline reads and overly narrow restore
timing for a failed application's internal cleanup. Both were corrected with
four additional regression cases. Initial static analysis also rejected optional
access assertions in the new tests; these were corrected without disabling the
check. Final normal and ASan/UBSan runs each pass **38 cases: 19 hardware and
19 recovery cases**. Formatting, changed-translation-unit static analysis,
protocol/schema/canonical checks and acceptance/packet integrity pass. Seven
changed documents have no broken links; the global check retains the same
17 preexisting failures in eight unchanged historical documents. Commands,
logs, image hashes and limits are recorded in [verification.json](verification.json).

Scope: test-linked CPUID/MSR calls, clocks and sleeps on this PC. These are
software checks, not physical hardware/recovery qualification or research data.
The scripted matrix covers all sixteen plots; it collects no research capture.

SSH inspection attempted the existing physical-interface proxy helper with strict
host verification and noninteractive authentication. The latest connection was
refused before SSH login. No remote command or host mutation occurred. The
default client also rejected the ownership of a system SSH configuration file;
the isolated configuration retained the existing proxy helper rather than
changing system permissions.

Stage17 remains complete; Stage18 is unlaunched and readiness BLOCKED. Remaining
work is the connected native controller/entrypoint and archive/gate feedback,
durable family/exit evidence, reviewer access/review qualification, actual stand
source/native/clock/Q15 qualification, complete measured storage/memory/runtime
budget and exact clean release/readiness admission. The owner has requested
continuation through experiment start, subject to those gates. No operational
window was started or reset, and no new qualification or collection ran.

| Launch step | Status |
| --- | --- |
| Record approved recovery A and Oleg's assignment | Done; exact acceptance bindings checked. |
| Implement and software-check the native recovery boundary | Implemented; final check evidence accompanies this packet. |
| Connect controller, capture, validated gate feedback, archive and family/exit custody | Pending. |
| Enforce reviewer trust/access and complete the treatment-blind review | Assignment approved; factual verification pending. |
| Qualify actual stand sources, hardware, clocks/Q15 and complete resources/runtime | Pending; SSH checks fail before login. |
| Admit the exact clean release/plan, present measured total ETA and start | Pending; no window started. |

The accepted windows and recovery alone total **26h41m20s**. That is a lower
bound, not an ETA: preparation, source verification, archive/analysis and exit
costs must be measured and budgeted before launch.
