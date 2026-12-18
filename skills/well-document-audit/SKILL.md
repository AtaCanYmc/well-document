---
name: well-document-audit
description: >
  Read-only repository documentation and governance audit. Scores completeness,
  anti-slop compliance, link integrity, and automation setup without modifying
  files. Use for /well-document-audit, "audit my docs", or "is this repo ready
  to open-source".
version: 1.10.0 # x-release-please-version
---

# well-document-audit

Run a read-only audit of repository documentation, governance, and automation. Never edit, create, or delete files during this skill.

## Workflow

### 1. Load Rules

Read `../well-document/SKILL.md`, `../well-document/references/anti-patterns.md`, and `../well-document/references/slop-test.md`.

### 2. Collect Deterministic Evidence

Locate the bundled scripts at `../well-document/scripts/` (skill install) or `scripts/` (repository checkout). When `python3` is available, run them against the target repository root and keep the JSON output as evidence:

```bash
python3 <scripts-dir>/verify-anti-slop.py . --format json
python3 <scripts-dir>/verify-grounding.py . --format json
python3 <scripts-dir>/check-versions.py --format json   # only if release-please-config.json exists
```

Script findings are facts. Do not override them with judgment. When `python3` is unavailable, state that in the report and perform the same checks manually.

### 3. Inspect Repository

- **Governance files**: presence and quality of `README.md`, `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `ROADMAP.md`.
- **License**: real year and owner, no bracket placeholders, compatibility with dependency licenses (`../well-document/references/licensing.md`).
- **Quick Start**: every command resolves against real manifests and scripts. Flag commands referencing missing files or undeclared environment variables.
- **Automation**: `.github/workflows/`, `.github/dependabot.yml`, issue and PR templates, `permissions:` and `concurrency:` blocks in workflows.
- **Translations**: when `docs/translations/` exists, run `sync-i18n.py --audit` for each file.

### 4. Report

Emit exactly this structure:

```text
## well-document audit: <repository name>

Scorecard: G1:<n> G2:<n> G3:<n> G4:<n> G5:<n> G6:<n> · STATUS: <PASS|REVISE>
Script evidence: anti-slop <errors>E/<warnings>W · grounding <issues> · versions <issues|n/a>

| Area | Status | Evidence |
| --- | --- | --- |
| <area> | PASS / WARN / FAIL | <file:line or command output> |

Top fixes (highest impact first):
1. <file path>: <concrete change> (<gate>)
2. ...
3. ...
```

STATUS is REVISE when any gate scores below 3 or any script reports an error. Every WARN or FAIL row must cite a file path, line, or command output. Do not list a finding you cannot cite.
