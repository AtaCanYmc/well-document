# Example Usages

Practical prompts for using `well-document` and its sub-skills across common repository workflows.

## Full Documentation & Governance (`/well-document`)

- **Initialize missing governance files**:
  ```text
  /well-document init
  ```
  Scaffolds `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `LICENSE`, `.github/dependabot.yml`, and CI workflows based on the detected stack.

- **Polish an existing README**:
  ```text
  /well-document polish README.md
  ```
  Removes AI-slop phrasing, verifies relative links, and aligns sections with the repository's archetype.

## CI & Automation (`/well-document-ci`)

- **Optimize GitHub Actions and Dependabot**:
  ```text
  /well-document-ci
  ```
  Audits `.github/workflows/`, adds concurrency/caching, configures grouped `dependabot.yml` updates, and scaffolds `dependabot-auto-merge.yml` and `owner-auto-merge.yml`.

## Read-Only Audit (`/well-document-audit`)

- **Score repository readiness without editing files**:
  ```text
  /well-document-audit
  ```
  Returns a pass/warn/fail checklist across documentation, anti-slop hygiene, and CI setup, plus top fixes.

## Multilingual Sync (`/well-document-i18n`)

- **Sync translations with `README.md`**:
  ```text
  /well-document-i18n
  ```
  Updates `docs/translations/` mirrors, aligns headings and language-switcher links, and runs `scripts/sync-i18n.py --audit` when present.

## Release Readiness (`/well-document-release`)

- **Check manifest versions before tagging**:
  ```text
  /well-document-release
  ```
  Verifies version alignment across `package.json`, `plugin.json`, `.release-please-manifest.json`, `release-please-config.json`, and `CHANGELOG.md`.
