---
name: well-document-release
description: >
  Verify version synchronization across manifests, CHANGELOG.md, and
  release-please configuration before cutting a release. Use for
  /well-document-release or "check release readiness".
version: 1.11.0 # x-release-please-version
---

# well-document-release

Validate release readiness and version synchronization across repository manifests.

## Workflow

### 1. Run the Drift Check

When `release-please-config.json` exists, run the bundled checker from `../well-document/scripts/` (skill install) or `scripts/` (repository checkout):

```bash
python3 <scripts-dir>/check-versions.py --format json
```

Exit code 0 means every registered extra-file matches `.release-please-manifest.json`. Exit code 1 lists each drifted file. Exit code 2 means the config or manifest is missing or invalid.

### 2. Find Unregistered Version Fields

The checker only sees files listed in `extra-files`. Search for version-bearing files it does not cover:

- JSON manifests with a top-level or nested `version` key (`package.json`, `plugin.json`, `.claude-plugin/*.json`, `.cursor-plugin/*.json`, `marketplace.json`, `manifest.json`).
- `pyproject.toml`, `Cargo.toml`, `setup.cfg`, and `version:` lines in `SKILL.md` frontmatter.
- Report each file not covered by `extra-files`, with the exact entry to add. Use `"type": "json"` plus a `jsonpath` for JSON, and `"type": "generic"` plus an inline release-please version marker comment (see `../well-document/references/automation.md`, Repo-Wide Version Sync Rules) for everything else.

### 3. Check Release Inputs

- `.release-please-manifest.json` matches the latest tag: `git tag --sort=-v:refname | head -n 1`.
- The latest `CHANGELOG.md` heading matches the manifest version.
- Commits since the last tag follow Conventional Commits: `git log <last-tag>..HEAD --format=%s`. List non-conforming subjects.
- Predict the next version from those commits: `feat` raises minor, `fix` raises patch, `!` or `BREAKING CHANGE` raises major.

### 4. Fix or Report

Report mismatches as `file: found -> expected`. Apply fixes only when the user asks. After any fix, rerun `check-versions.py` and include its final output.
