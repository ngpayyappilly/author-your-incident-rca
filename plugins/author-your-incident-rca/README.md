# author-your-incident-rca

Drafts evidence-grounded, blameless, Google SRE-style RCA and postmortem documents, and checks them against a manual validation checklist.

This folder is the **plugin-directory edition** of the `sre-rca-author` skill. It is generated from the skill in the project repository and contains text files only: the workflow, the references, the RCA template, an intake template and a fictional worked example.

## What differs from the full repository

- It does not include the validator script (`validate_rca.py`) or its tests. Phase 7 uses `skills/sre-rca-author/references/manual-validation-checklist.md` instead.
- It does not include `assets/stack.md`, which describes one organisation's tooling. The skill probes the session for connectors by capability when that file is absent.

The full skill, the validator and the tests are at https://github.com/ngpayyappilly/author-your-incident-rca.

## Documentation, support, privacy and terms

- [Documentation](https://github.com/ngpayyappilly/author-your-incident-rca/blob/main/docs/index.md)
- [Support](https://github.com/ngpayyappilly/author-your-incident-rca/blob/main/SUPPORT.md)
- [Privacy Policy](https://github.com/ngpayyappilly/author-your-incident-rca/blob/main/PRIVACY.md)
- [Terms of Service](https://github.com/ngpayyappilly/author-your-incident-rca/blob/main/TERMS.md)

License: MIT.
