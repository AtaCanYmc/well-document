---
name: well-document-audit
description: >
  Read-only repository documentation and governance audit. Scores completeness,
  anti-slop compliance, and automation setup without modifying files. Use for
  /well-document-audit.
---

# well-document-audit

Run a read-only audit of repository documentation, governance, and automation. Do not edit or create files.

## Workflow

1. **Read Rules**:
   - Load `../well-document/SKILL.md` and `../well-document/references/anti-patterns.md` (and `slop-test.md` if present).

2. **Inspect Repository**:
   - Check presence and quality of `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `LICENSE`, `CHANGELOG.md`, `ROADMAP.md`.
   - Check `.github/workflows/`, `.github/dependabot.yml`, issue/PR templates, and `docs/`.
   - Scan `README.md` for AI-slop phrases, unverified claims, broken relative links, and missing quickstart/verification commands.

3. **Report**:
   - Output a concise pass/warn/fail checklist by category.
   - Give an overall readiness score and list the top 3 concrete fixes with exact file paths.
