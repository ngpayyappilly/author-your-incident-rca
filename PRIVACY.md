# Privacy Policy

**Effective:** 2026-12-02
**Applies to:** the `author-your-incident-rca` plugin, the `sre-rca-author` skill, and the other files in this repository (together, "the project").

## Summary

- The project does not run a service. It publishes instructions (Markdown), templates, and a few small scripts that run on your own machine.
- We do not collect, receive, store, sell, or share your data. There are no accounts, analytics, telemetry, cookies, or tracking.
- Your incident data stays in your environment and with the AI service and tools you choose to run the skill with. Their privacy terms apply to that data, not ours.

## What the skill does with data

When you ask your AI agent to draft an RCA, the skill's instructions tell the agent to:

- read the incident details you provide;
- read evidence from sources you or your organization have connected (for example metrics, logs, deploy history, tickets, and chat), using read-only access;
- write a draft RCA and a local evidence folder;
- redact secrets, tokens, and personal data before they go into the evidence ledger or the document.

That work is done by your agent, not by this project. What you give the agent, and what it reads through connectors, is processed by the model provider and connectors you use (for example Anthropic, OpenAI, Google, GitHub, or your organization's own tools), under their terms and privacy policies. We have no access to it and no relationship with those services through this project.

## The scripts

- `validate_rca.py` reads the draft file you point it at and prints a report. With `--json` it writes the report to the file you name. With `--evidence-dir` it reads only the file names in the directory you name. It makes no network connections.
- `build_skill.py` and the tests read this repository's own files. They make no network connections.
- `render_icon.py` (a maintainer tool) runs a local browser to render an image.

Nothing in these scripts sends data anywhere. The test suite checks that the validator and build script import no networking modules.

## What we receive

Nothing, automatically. If you open an issue, comment, or pull request on GitHub, that content is public and is processed by GitHub under its own privacy statement.

Please never post incident evidence, credentials, customer data, or personal information in issues or pull requests. If you do so by mistake, tell us in an issue without repeating the data, and we will remove what we are able to. GitHub may keep edit history, so you may also need to contact GitHub.

## Your responsibilities

Incident evidence often contains personal data and secrets. Before you use the skill:

- check that you are allowed to send that data to your AI provider and connectors;
- redact what should not leave your systems;
- store the generated evidence folder and RCA with the same care as the original data. A draft can quote logs, tickets, or chat that include personal data.

## Children

The project is a professional engineering tool and is not directed to children.

## Retention, access, and deletion

We hold no personal data collected through the project, so there is nothing for us to retain, correct, export, or delete. To exercise rights over data you gave to a model provider or connector, contact that provider.

## Changes

We change this policy by committing to this repository, and the history is public. The effective date above shows the latest version. If we ever add a hosted component that handles your data, we will update this policy before it launches.

## Contact

Open an issue as described in [SUPPORT.md](SUPPORT.md). Do not include private data.
