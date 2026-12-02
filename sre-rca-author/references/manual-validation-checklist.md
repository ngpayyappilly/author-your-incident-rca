# Manual Validation Checklist

Use this when you cannot run `scripts/validate_rca.py` (the plugin-directory edition does not ship the script, and chat-only agents often cannot run Python). It covers the checks the script performs, in the order of the document, so Phase 7 can be done by hand. When the script is available, run it instead; it is faster and does not get tired.

Work through the draft top to bottom, mark each item pass or fail, fix the failures, and repeat the pass at most three times. Anything still failing goes at the top of the handoff note as a residual error. Do not claim the draft was validated by the script; say it was checked against this list.

## Whole document

- [ ] Starts with `# RCA: <title>` (one H1).
- [ ] Sections `## 1.` to `## 10.` are all present with the exact titles in `references/rca-template.md`, each with real content (Lite tier: only 1 to 7 are required).
- [ ] No leftover placeholders: `{{...}}`, `TODO`, `TBD`, `FIXME`, `lorem ipsum`.
- [ ] Every timestamp is ISO-8601 UTC, such as `2026-10-01T14:03:00Z`.

## 1. Incident Metadata

- [ ] Incident ID, Service(s), Severity (P1 to P4), RCA Owner, Status and Draft Confidence (High, Medium or Low) are filled in.
- [ ] Five anchor timestamps present: Impact Start, Detected, Acknowledged, Mitigated, Resolved.
- [ ] They are in order: start <= detected <= acknowledged <= mitigated <= resolved.
- [ ] Compute from them: TTD = detected - start, TTA = acknowledged - detected, TTM = mitigated - detected, TTR = resolved - start. Keep the numbers for section 6.

## 2. Executive Summary

- [ ] Under about 200 words: what happened, who was affected, root cause in one sentence, top three actions.

## 3. Impact Analysis

- [ ] Contains numbers (requests, members, minutes), not adjectives.
- [ ] States SLO impact and error budget burned, with the arithmetic reproducible (objective, period, error rate, duration).
- [ ] Every figure comes from the evidence ledger or is marked as derived or assumed (see Evidence below).
- [ ] A line `**Budget calc:** SLO 99.9% / 30d; error rate 29%; duration 44 min; budget 43.2 min; burned 29.5%` is present and the arithmetic holds: budget = period minutes x (1 - SLO); burned = error rate x duration / budget. Each figure is right to within 0.1 min and 1 percentage point.
- [ ] Any error-budget percentage in the Executive Summary agrees with the burned figure (within 1 point).

## 4. Incident Timeline

- [ ] At least 5 rows; every time is ISO UTC; rows are in chronological order.
- [ ] Includes the triggering change or condition, first abnormal signal, first alert, acknowledgement, each mitigation attempt (including failed ones), mitigation, recovery and resolution.
- [ ] Every row has an evidence reference or an `[ASSUMPTION]` / `[UNVERIFIED]` tag.

## 5. Technical Analysis

- [ ] `**Root cause:**` statement present and cited `[E-nnn]` or tagged. It names a latent system condition, not a person and not the trigger.
- [ ] `**Trigger:**` statement present and cited or tagged, separate from the root cause.
- [ ] At least one contributing factor written as `**CF-n name:**`.
- [ ] At least 80% of substantive lines in section 5 carry an `[E-nnn]` citation or an `[ASSUMPTION]` / `[UNVERIFIED]` tag.
- [ ] `5.4 Five Whys` reaches a changeable system or process condition and explains detection and mitigation delay, not only the failure.
- [ ] `5.5 Hypotheses Considered` has at least three hypothesis rows (Full tier; two for Standard), including ruled-out ones with the evidence that excluded them.

## 6. Detection and Response Analysis

- [ ] One line `**TTD / TTA / TTM / TTR:** a min / b min / c min / d min` whose numbers match the values you computed from section 1 (exact to the minute; one minute of slack when a timestamp carries seconds).
- [ ] Detection gap, response effectiveness, what went well, what went poorly, and where we got lucky (write "None identified" if true) are all present.

## 7. Action Items

- [ ] Table columns exactly: `ID | Action | Type | Addresses | Owner | Priority | Due | Tracking`.
- [ ] Each row: ID `A-n`; Type is Prevent, Detect or Mitigate; Addresses names at least one `CF-n` that exists in 5.2; Owner is a specific team or role (not "TBD", "everyone", "team"); Priority P0, P1 or P2; Due is a real `YYYY-MM-DD` date on or after the resolved date, within 30 days of it for P0 and 90 for P1 (split the action or lower the priority if it cannot be); Tracking is a ticket ID or `TO-CREATE`.
- [ ] Actions are specific and testable. "Improve monitoring" fails; "Add multi-window burn-rate alerts (1h/5m at 14.4x) routed to X" passes.
- [ ] Every `CF-n` appears in some row's Addresses, or is listed under **Accepted risks** with a rationale and an approver.
- [ ] A strong RCA has at least one action of each type: Prevent, Detect, Mitigate.

## 8 and 9. Security Review and Reliability Principles

- [ ] Section 8 states whether there was a security dimension and what was checked ("No security impact identified" with evidence is valid).
- [ ] Section 9 has an assessment for every principle row.

## 10. Appendix and Sign-Off

- [ ] The Evidence Ledger has columns `ID | Source | Query / Link | Time Range | Key Finding | Collected (UTC)`; IDs are unique.
- [ ] Each ledger row has a re-runnable query or link, a time range such as `2026-09-22T13:00Z-16:00Z`, and a Collected time that is after the impact start. Failed or empty queries are rows too, starting `collection gap`.
- [ ] Open Questions lists assumptions, collection gaps and what only a human can answer.
- [ ] Sign-off table shows every decision as `Pending`. Never `Approved` or `Signed`.

## Evidence

- [ ] Every `[E-nnn]` cited anywhere exists in the ledger (no dangling citations).
- [ ] Every ledger row is cited at least once (remove unused rows or use them).
- [ ] Numbers in a cited sentence appear in the Key Finding of a row that sentence cites. A figure you computed yourself is marked next to the citation, for example `[derived: 12.8 = 0.29 x 44]`. If a number is in no cited row, add it to the row, cite the row that holds it, or tag the sentence.
- [ ] Claims resting only on an owner's recollection are tagged `[UNVERIFIED]`.

## Language

- [ ] No "human error", no judgmental adjectives (careless, sloppy, negligent, lazy), no "should have known / caught / noticed", no "fault of / to blame".
- [ ] No sentence says someone forgot, neglected, ignored, or failed to notice, follow, check, update, test or read something; describe the missing safeguard instead.
- [ ] Roles, not names. See `references/quality-and-blameless.md` for rewrites.
