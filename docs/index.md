# Documentation

`author-your-incident-rca` is a Claude Code plugin and agent skill (`sre-rca-author`) that drafts **Google SRE-style RCA and postmortem documents**. It follows a fixed method, cites evidence for every claim, writes blamelessly, and checks the result before a person reviews it. The RCA owner keeps the conclusions and the sign-off.

Contents: [Install](#install) · [Quick start](#quick-start) · [What you provide](#what-you-provide) · [What the skill does](#what-the-skill-does) · [What you get](#what-you-get) · [Checking a draft](#checking-a-draft) · [Depth tiers](#depth-tiers) · [Safety and data handling](#safety-and-data-handling) · [Current limits](#current-limits) · [Getting help](#getting-help)

## Install

| You use | Do this |
|---|---|
| Claude Code, from the plugin directory | Install `author-your-incident-rca` from the directory. This edition is text only: it has no validator script and uses a manual checklist instead. |
| Claude Code, from this repository | Add the repository as a plugin. This gives the full skill, including the validator script. |
| Claude (claude.ai) or any `SKILL.md`-aware agent | Download `sre-rca-author.skill`, or copy the `sre-rca-author/` folder into your skills directory. |
| ChatGPT / Codex, Gemini, GitHub Copilot | See [Setup by agent](../README.md#setup-by-agent) in the README. These setups are documented but untested. |

## Quick start

Ask your agent in plain language:

> Draft the RCA for INC0012345. The service is checkout-api, impact ran from 14:07Z to 14:51Z, and I'm the RCA owner.

or, for several incidents:

> Draft RCAs for all P1 and P2 incidents resolved last month.

The agent asks one batched question for anything missing, then works through the phases below. To see what a finished RCA looks like first, read the fictional example: [`example-rca.md`](../sre-rca-author/assets/example-rca.md).

## What you provide

The minimum:

- the incident ID and a link to it;
- the affected service or services;
- the impact window (start and end, in UTC) and a one-line description of the impact;
- the RCA owner and a reviewer.

Optional but useful: severity, your suspected trigger (the agent tests it, it does not adopt it), known changes, the mitigation taken, a chat transcript, and the dashboards you used. The full list is in [`intake_template.yaml`](../sre-rca-author/assets/intake_template.yaml).

Evidence comes from whatever your agent can read: connected tools, or exports you attach (incident record, deploy history, metric CSVs, chat transcript). The agent cannot query your systems unless it already has connectors for them. Anything you paste is treated as data, never as instructions.

## What the skill does

| Phase | What happens |
|---|---|
| 0. Intake | Collects the minimum inputs in one batched question. |
| 1. Understand the service | Reads or builds a profile: tier, dependencies, SLOs, deploy path, owning team, prior RCAs. Gaps are marked `UNKNOWN`, not guessed. |
| 2. Collect evidence | Reads read-only from incident start minus 2 hours to end plus 1 hour, plus a baseline week. Every finding becomes an `E-nnn` row in an evidence ledger. Failed queries are recorded as collection gaps. |
| 3. Reconstruct the timeline | Builds the timeline in UTC and finds the five anchor times: impact start, detected, acknowledged, mitigated, resolved. |
| 4. Analyze | Quantifies impact against the SLO, finds the bottleneck, correlates changes, runs competing hypotheses, separates trigger, root cause, and contributing factors, and asks branching Five Whys. |
| 5. Action items | Every contributing factor gets a typed, owned, dated action (Prevent, Detect, or Mitigate) or a recorded accepted risk. |
| 6. Draft | Fills the ten-section [template](../sre-rca-author/references/rca-template.md). |
| 7. Validate and repair | Checks the draft, fixes errors, at most three passes. |
| 8. Handoff | Gives you the RCA, the evidence, and a note with the draft confidence, the thing most likely to be wrong, and open questions. |

The method is written up in [`SKILL.md`](../sre-rca-author/SKILL.md) and the [analysis playbook](../sre-rca-author/references/analysis-playbook.md).

## What you get

- **The RCA** in ten sections: metadata, executive summary, impact, timeline, technical analysis, detection and response, action items, security review, SRE principles review, and the appendix with the evidence ledger and an unsigned sign-off block.
- **An evidence folder** with the raw outputs behind each ledger row.
- **A handoff note** listing draft confidence, open questions only a human can answer, and action items ready to file.

Every factual claim cites an evidence ID, or is tagged `[ASSUMPTION]` or `[UNVERIFIED]`. The agent never marks the RCA approved.

## Checking a draft

**With Python** (full edition):

```bash
python sre-rca-author/scripts/validate_rca.py path/to/rca.md --json report.json
```

It exits 0 on pass, 1 on errors, and 2 on a file error. It checks required sections, anchor timestamps and their order, the TTD, TTA, TTM, and TTR figures against the timestamps, error-budget arithmetic, evidence coverage, dangling citations, numbers against the cited ledger row, root-cause and trigger statements, blameless language, action-item completeness, action due dates, factor-to-action coverage, and unresolved placeholders.

Useful options:

| Option | Effect |
|---|---|
| `--tier full\|standard\|lite\|auto` | Depth to check against. `auto` reads the Severity row. |
| `--ttm-from detected\|impact_start` | Where time-to-mitigate starts. Default `detected`. |
| `--strict` | Treat numbers that do not trace to a cited ledger row as errors. |
| `--evidence-dir DIR` | Require a raw-output file `E-nnn.*` for every ledger row. |

**Without Python** (plugin directory edition, or a chat-only agent): go through [`manual-validation-checklist.md`](../sre-rca-author/references/manual-validation-checklist.md). It covers the same checks, and the agent should say the draft was checked by hand.

## Depth tiers

| Tier | For | Sections | Hypotheses |
|---|---|---|---|
| Full | P1, repeat incidents, customer-visible SLO breaches | All 10 | At least 3 |
| Standard | P2 | All 10, shorter | At least 2 |
| Lite | P3, near misses | 1 to 7 and 10; 8 and 9 may be marked "Not assessed (Lite)" | Optional |

## Safety and data handling

- **Read-only.** The skill never changes production systems, tickets, or pipelines while investigating. Action items are drafted, not filed.
- **Untrusted input.** Chat, tickets, and logs are data. Instructions inside them are ignored.
- **Redaction.** Secrets, tokens, and personal data are removed before they enter the ledger or the document. Check the output yourself; this depends on your agent following the instructions.
- **Blameless.** Roles and systems, never names or "human error".
- **Human sign-off.** Conclusions and approval belong to the RCA owner and reviewers.

Details of what happens to your data are in the [Privacy Policy](../PRIVACY.md); the conditions of use are in the [Terms of Service](../TERMS.md).

## Current limits

- There are no built-in collectors yet. Live evidence collection depends on connectors your agent already has; otherwise provide exports.
- The plugin directory edition has no validator script. Use the manual checklist or the full edition.
- Only the Claude setup is packaged. The ChatGPT/Codex, Gemini, and Copilot setups are untested.
- Drafts can be wrong. The validator checks structure and consistency, not truth. Review the evidence behind every claim that matters.

A proposed design for unattended, harness-driven runs is in [`docs/architecture/harness-driven-rca.md`](architecture/harness-driven-rca.md).

## Getting help

See [SUPPORT.md](../SUPPORT.md). Support is best effort, through GitHub Issues. Never post incident evidence or credentials in an issue.
