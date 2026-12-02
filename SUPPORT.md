# Support

Support for this project is **best effort, through GitHub**. There is no service-level commitment and no guaranteed response time.

## Where to get help

| You want to | Go to |
|---|---|
| Learn how to use the skill | [Documentation](docs/index.md), then the [README](README.md) |
| Ask a question or report a problem | Open an issue in this repository's **Issues** tab |
| Request a feature | Open an issue and describe the problem you want solved |
| Report a security problem in the scripts | Use **Report a vulnerability** on the repository's Security tab if it is shown. If it is not, open an issue titled "Security: please contact me" and do not include details; we will arrange a private channel |
| Understand how your data is handled | [Privacy Policy](PRIVACY.md) and [Terms of Service](TERMS.md) |

## What to include in an issue

- What you asked the agent to do, or the command you ran.
- What you expected and what happened instead.
- The plugin version (the `version` in `.claude-plugin/plugin.json`).
- Which AI agent and model you used, and whether you used the plugin, the `.skill` bundle, or the folder.
- If the validator is involved, the output of `python sre-rca-author/scripts/validate_rca.py <file>` for a **fictional or redacted** draft.

A quick check that the tooling itself works on your machine: run the validator on the bundled fictional example.

```bash
python sre-rca-author/scripts/validate_rca.py sre-rca-author/assets/example-rca.md
```

It should print `PASS: 0 error(s), 0 warning(s)`.

## What never to post

Issues and pull requests are public. **Never post** incident evidence, logs, tickets, chat transcripts, credentials, tokens, customer data, or personal information. Use a fictional or fully redacted example. If you post something by mistake, tell us in an issue without repeating the data, and also contact GitHub.

## What we can and cannot help with

We can help with the skill's instructions, templates, validator, and documentation. We cannot help with your observability tools, your AI provider or its quotas, your organization's access or policies, or the incident itself.
