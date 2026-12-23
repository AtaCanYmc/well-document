# Advanced Recipes & Integration Patterns

This document details tested patterns for using and enforcing `well-document` across development teams and automated pipelines.

---

## Recipe 1: Reusable CI Governance Gate in GitHub Actions

Automatically verify that all repository documentation complies with anti-AI-slop rules on every Pull Request using the reusable `well-document-gate.yml` workflow:

```yaml
name: Repository Governance Audit

on:
  pull_request:
    paths:
      - '**.md'
      - '.github/**'

jobs:
  governance-gate:
    uses: AtaCanYmc/well-document/.github/workflows/well-document-gate.yml@v1.10.0  # x-release-please-version
    with:
      check_governance: true
      check_slop: true
      check_links: true
      readme_path: "README.md"
      paths: "README.md docs"
      tooling_ref: "v1.10.0"  # x-release-please-version
```

The gate checks out your repository, then fetches the linters from this repository at `tooling_ref`. You do not need to copy `scripts/` into your project. Pin `tooling_ref` to a release tag for reproducible results.

| Input | Type | Default | Effect |
| :--- | :--- | :--- | :--- |
| `check_governance` | boolean | `true` | Fails when `readme_path` or any file in `governance_files` is missing. |
| `governance_files` | string | `LICENSE CONTRIBUTING.md SECURITY.md ROADMAP.md` | Space-separated list of required files. |
| `check_slop` | boolean | `true` | Runs `verify-anti-slop.py` on `paths`. |
| `check_links` | boolean | `true` | Runs `verify-grounding.py` on `paths`, or on the whole repository when `paths` is empty. |
| `check_versions` | boolean | `false` | Runs `check-versions.py`. Requires `release-please-config.json`. |
| `strict` | boolean | `false` | Fails on anti-slop warnings, not only errors. |
| `readme_path` | string | `README.md` | Root README path. Also the default anti-slop target. |
| `paths` | string | empty | Space-separated Markdown files or directories. |
| `tooling_source` | string | `remote` | `remote` fetches this repository. `local` uses the caller's own `scripts/`. |
| `tooling_ref` | string | `main` | Tag, branch, or SHA of this repository to fetch linters from. |

Findings are emitted as GitHub annotations, so they appear inline on the pull request diff.

---

## Recipe 2: Prompting Agents with Custom Constraints

When directing an AI coding assistant (Cursor, Claude Code, Antigravity) to document a legacy repository, pass explicit parameters:

```text
Follow the well-document skill to document this repository.
Archetype: CLI Utility
Target Audience: Senior Systems Engineers
Strict Constraint: No marketing fluff, no speculative directories.
Every command in the Quick Start must execute locally with 'make test'.
```

---

## Recipe 3: Multi-Package Monorepo Mapping

When running `well-document` on a monorepo, include workspace topologies:

```markdown
### Workspace Topology

| Package | Directory | Type | Distribution |
| --- | --- | --- | --- |
| `@core/engine` | `packages/engine` | Library | Internal |
| `@cli/runner` | `packages/cli` | CLI Binary | Public (npm) |
| `@docs/site` | `apps/docs` | Static Site | Vercel |
```

---

## Recipe 4: Local Git Pre-Commit Hook Integration

Enforce codebase grounding and anti-slop rules on every staged commit before code reaches GitHub.

### Option A: Using the `pre-commit` Framework

Add `well-document` to your `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/AtaCanYmc/well-document
    rev: v1.10.0  # x-release-please-version
    hooks:
      - id: well-document-grounding
      - id: well-document-anti-slop
      # Only for repositories that use release-please manifest mode:
      - id: well-document-versions
```

The hooks use `language: script` and need `python3` on `PATH`. No virtual environment is built.

Install and run:

```bash
pre-commit install
pre-commit run --all-files
```

### Option B: Standalone Verification Scripts

Run the bundled zero-dependency verification scripts directly in local git hooks or developer environments:

```bash
# Verify that relative links and file paths physically resolve
python3 scripts/verify-grounding.py

# Verify that staged markdown adheres to anti-slop constraints
python3 scripts/verify-anti-slop.py

# Lint a whole directory, failing on warnings too
python3 scripts/verify-anti-slop.py docs --strict

# Fail when a release-managed manifest drifts from .release-please-manifest.json
python3 scripts/check-versions.py
```

---

## Recipe 5: Automated Owner PR Auto-Merge

Eliminate manual merge clicks for maintainer pull requests by queueing them for automatic squash-merge once CI status checks pass:

```yaml
name: Owner Auto-Merge

on:
  pull_request_target:
    types: [opened, synchronize, reopened, ready_for_review]
    branches: [main]

permissions:
  contents: write
  pull-requests: write

jobs:
  auto-merge:
    runs-on: ubuntu-latest
    if: github.event.pull_request.user.login == github.repository_owner && !github.event.pull_request.draft
    steps:
      - name: Enable Auto-Merge for Owner PR
        run: gh pr merge --auto --squash "$PR_URL"
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          PR_URL: ${{ github.event.pull_request.html_url }}
```

---

## Recipe 6: Tuning the Linters

### Severity Levels

`verify-anti-slop.py` reports two severities. Errors always fail the run. Warnings fail it only with `--strict`.

| Rule | Severity | Examples |
| :--- | :--- | :--- |
| `buzzword` | error | Hard-banned adjectives from `skills/well-document/SKILL.md` rule 3. |
| `long-dash` | error | U+2014 and U+2015 outside code. |
| `hype-emoji` | error | Rocket, fire, sparkles, party popper, high voltage. |
| `filler` | warning | Words that usually hide a missing specification, such as `robust` or `leverage`. |
| `social-proof` | warning | Adoption numbers and uptime figures without a linked source. |
| `body-emoji` | warning | Any pictographic emoji outside a heading. |

Text inside fenced code blocks and inline code spans is never checked.

### Team Rules File

Add `.well-document.json` at the repository root to extend or relax the built-in rules. The linter loads it from the working directory, or from `--config <path>`. Entries are literal phrases, matched case-insensitively on word boundaries:

```json
{
  "banned": ["synergy", "single pane of glass"],
  "discouraged": ["simply", "just works"],
  "allow": ["robust"]
}
```

| Key | Effect |
| :--- | :--- |
| `banned` | Adds error-level phrases. |
| `discouraged` | Adds warning-level phrases. |
| `allow` | Stops reporting a built-in match, for example a domain term such as `robust statistics`. |

Unknown keys or non-string entries exit with code 2, so a typo cannot silently disable the gate.

### Suppressing Intentional Quotes

Documents that catalog banned terms, such as a style guide, can suppress findings locally:

```markdown
Avoid words like "seamless". <!-- well-document-ignore-line -->

<!-- well-document-ignore-next-line -->
Avoid words like "revolutionary".

<!-- well-document-disable -->
| Banned | Replacement |
| --- | --- |
| Blazingly fast | p99 latency under 5 ms at 10k req/s |
<!-- well-document-enable -->
```

### Machine-Readable Output

All three linters accept `--format json` for dashboards or bots. `verify-anti-slop.py` and `verify-grounding.py` also accept `--format github` for workflow annotations:

```bash
python3 scripts/verify-anti-slop.py README.md --format json
python3 scripts/verify-grounding.py docs --format github
python3 scripts/check-versions.py --format json
```

| Script | Exit 0 | Exit 1 | Exit 2 |
| :--- | :--- | :--- | :--- |
| `verify-anti-slop.py` | No errors (no warnings with `--strict`) | Findings | Invalid `.well-document.json` |
| `verify-grounding.py` | All links and anchors resolve | Broken link or anchor | Not used |
| `check-versions.py` | All extra-files match the manifest | Drift found | Missing or invalid config |
