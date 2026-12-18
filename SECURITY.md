# Security Policy

This policy covers the agent skills, the Python scripts in `scripts/`, the installers (`install.sh`, `install.ps1`), and the GitHub Actions workflows other repositories call, such as `well-document-gate.yml`. It lists supported versions and explains how to report a vulnerability privately.

---

## Supported Versions

Fixes ship in a new release of the latest minor version. Older releases do not receive backports.

| Version | Supported |
| :--- | :--- |
| Latest 1.x minor release | Yes |
| Earlier 1.x releases | No. Upgrade to the latest release. |
| < 1.0.0 | No |

## In Scope

- Instructions in a `SKILL.md` or reference file that could lead an agent to leak secrets, run unexpected commands, or write files without the confirmation step.
- Code execution, path traversal, or unsafe file writes in `scripts/` or the installers.
- Workflow injection or excessive token permissions in `.github/workflows/`, especially `well-document-gate.yml`, which runs in other repositories.

Findings in documentation that `well-document` generated for your own repository are out of scope unless the skill instructions caused them.

---

## Reporting a Security Vulnerability

If you discover a security vulnerability or suspect a security flaw in `well-document`, **do not open a public issue or discussion**. Public disclosure before a fix is prepared exposes the user community to unnecessary risk.

### Submission Channels

Please submit your report through one of the following private channels:

- **GitHub Private Vulnerability Reporting** (preferred): [open a draft advisory](https://github.com/AtaCanYmc/well-document/security/advisories/new). Reports stay private until a fix is published.
- **Email**: `atacanymc@gmail.com`. Use the subject prefix `[well-document security]`.

### What to Include in Your Report

To facilitate rapid evaluation and reproduction, please provide:

1. **Vulnerability Type**: Vulnerability class or policy violation (e.g. unsafe prompt injection in skill instructions, arbitrary local execution risk).
2. **Impact Assessment**: Affected components, severity rating, and potential attack scenarios.
3. **Reproduction Steps**: Step-by-step instructions or minimal reproduction prompt.
4. **Environment**: Operating system, AI agent/editor (Cursor, Claude Code, Antigravity), and `well-document` version.
5. **Remediation (Optional)**: Suggested rule patch or mitigation strategy.

---

## Response & Disclosure SLA

- **Acknowledgment**: Within **48 hours**, you will receive an initial response confirming receipt of your report.
- **Triage & Assessment**: Within **5 business days**, the maintainer will validate the issue, determine severity, and request any additional context.
- **Remediation & Patch**: An advisory and fix release will be prepared in a private fork.
- **Coordinated Disclosure**: Once the patch is published, the reporter will be credited in the release notes and advisory (unless anonymity is requested).
