---
name: well-document-ci
description: >
  Audit, scaffold, and optimize GitHub Actions CI, Dependabot, auto-merge,
  Release Please, and pre-commit automation workflows. Use for /well-document-ci
  or when asked to optimize CI and repository automation.
version: 1.10.0 # x-release-please-version
---

# well-document-ci

Audit and optimize a repository's CI/CD and maintenance automation.

## Workflow

1. **Inspect Repository**:
   - Detect language/package manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, etc.) and runnable test/lint/build commands.
   - Inventory existing `.github/workflows/*.yml`, `.github/dependabot.yml`, `release-please-config.json`, `.release-please-manifest.json`, and `.pre-commit-hooks.yaml`.

2. **Load Canonical Templates**:
   - Read `../well-document/references/automation.md` before generating or editing any workflow file.

3. **Optimize & Scaffold**:
   - **CI (`ci.yml`)**: Ensure matrix coverage, dependency caching, `concurrency` (`cancel-in-progress: true`), and least-privilege `permissions`.
   - **Dependabot (`dependabot.yml`)**: Configure weekly grouped updates for `github-actions` and detected package ecosystems.
   - **Auto-Merge (`dependabot-auto-merge.yml`, `owner-auto-merge.yml`)**: Auto-approve (`gh pr review --approve`) and queue squash auto-merge (`gh pr merge --auto --squash`); restrict Dependabot auto-merge to `semver-minor` and `semver-patch`.
   - **Releases (`release-please.yml`)**: Scaffold manifest-mode Release Please when Conventional Commits and versioned releases are used.
   - **Governance Gate (`well-document-gate.yml`, `.pre-commit-hooks.yaml`)**: Add when documentation/anti-slop checks apply.

4. **Verify**:
   - Confirm YAML syntax is valid and no duplicate or conflicting workflows remain.
   - Reject `python3 -c` blocks with indented multi-line scripts in `run:` steps. YAML keeps the relative indentation and Python raises `IndentationError`. Call a script file instead.
   - Reject `.pre-commit-hooks.yaml` entries with `language: python` when the hook repository has no `pyproject.toml` or `setup.py`. Use `language: script`.
   - When `release-please-config.json` exists, run `python3 ../well-document/scripts/check-versions.py` and include its output.
   - Summarize exact files created/updated and any required GitHub repository settings (e.g., **Allow auto-merge**, **Allow GitHub Actions to create and approve pull requests**).
