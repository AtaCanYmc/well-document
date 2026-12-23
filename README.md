<div align="center">

<img src="docs/screenshots/banner.svg" alt="well-document banner" width="100%" />

# well-document

**Agent skills and stdlib-only linters that keep repository documentation grounded, specific, and free of AI slop.**

[![CI](https://github.com/AtaCanYmc/well-document/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/AtaCanYmc/well-document?sort=semver)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[Website](https://atacanymc.github.io/well-document/) · [Live Demo](https://atacanymc.github.io/well-document/#demo) · [Changelog](CHANGELOG.md)

**English** | [Türkçe](docs/translations/README.tr.md)

</div>

---

## Overview

`well-document` has two layers that share one rule set:

1. **Agent skills.** Five `SKILL.md` files tell Claude Code, Cursor, Codex, Gemini CLI, and Antigravity how to inspect a codebase, pick a documentation archetype, propose governance files, and wait for your approval before writing anything.
2. **Deterministic linters.** Python scripts in `scripts/` check what the agent wrote and what humans write later: banned buzzwords, unverified claims, long dashes, emoji clutter, broken links and anchors, version drift, and translation parity. They need only the Python 3.8+ standard library and run locally, in pre-commit, or in GitHub Actions.

The agent self-scores its output against six gates, then runs the linters. Linter output overrides the self-score, so a document cannot pass while a script reports an error.

```mermaid
flowchart LR
    U["You: well-document init"] --> S["Agent skill"]
    S --> P["Proposed files"]
    P -->|"approved"| W["Files written"]
    W --> L["scripts/ linters"]
    L -->|"findings"| S
    W --> C["Pre-commit and CI gate"]
    C --> L
```

---

## Table of Contents

- [Overview](#overview)
- [Quick Start](#quick-start)
- [Skills](#skills)
- [Installation](#installation)
  - [What Each Method Installs](#what-each-method-installs)
  - [Option 1: Skills CLI](#option-1-skills-cli)
  - [Option 2: Claude Code Plugin Marketplace](#option-2-claude-code-plugin-marketplace)
  - [Option 3: POSIX Installer (macOS & Linux)](#option-3-posix-installer-macos--linux)
  - [Option 4: PowerShell Installer (Windows)](#option-4-powershell-installer-windows)
  - [Option 5: From a Local Clone](#option-5-from-a-local-clone)
  - [Agent Skill Directories](#agent-skill-directories)
  - [Updating](#updating)
- [Usage Scenarios](#usage-scenarios)
- [Linters & CI Integration](#linters--ci-integration)
- [Compatibility](#compatibility)
- [Project Website](#project-website)
- [Repository Structure](#repository-structure)
- [Frequently Asked Questions](#frequently-asked-questions)
- [Documentation](#documentation)
- [License](#license)

---

## Quick Start

Install the skills and the linters for Claude Code, then ask for an audit inside a repository:

```bash
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh -s -- --claude
```

```text
/well-document-audit
```

To see what the anti-slop linter flags before installing anything, paste Markdown into the [browser demo](https://atacanymc.github.io/well-document/#demo). It runs the same rule lists as `scripts/verify-anti-slop.py`.

Run the linters directly on any repository without an agent:

```bash
python3 ~/.claude/skills/well-document/scripts/verify-anti-slop.py README.md docs
python3 ~/.claude/skills/well-document/scripts/verify-grounding.py .
```

---

## Skills

| Skill | Invocation | Writes files | Purpose |
| :--- | :--- | :---: | :--- |
| `well-document` | `well-document init`, `audit`, `polish <file>`, `preview <file>`, `i18n <action>`, `recipes` | After approval | Archetype detection, governance scaffolding, and rewriting documents to the anti-slop rules. |
| `well-document-audit` | `/well-document-audit` | No | Read-only scorecard with script evidence and the top three fixes, each citing a file and line. |
| `well-document-ci` | `/well-document-ci` | After approval | CI, Dependabot, auto-merge, Release Please, and pre-commit setup with least-privilege permissions. |
| `well-document-i18n` | `/well-document-i18n` | After approval | Keeps `docs/translations/` structurally aligned with `README.md`. |
| `well-document-release` | `/well-document-release` | Only on request | Detects version drift across manifests and predicts the next semver bump. |

The companion skills load rules from `../well-document/`, so all five must be installed side by side. Every method below does this.

---

## Installation

### What Each Method Installs

| Method | 5 skills | `scripts/` linters | Agents |
| :--- | :---: | :---: | :--- |
| Skills CLI (`npx skills add`) | Yes | No | Any agent the CLI supports |
| Claude Code plugin | Yes | Yes, at the plugin root | Claude Code |
| `install.sh` / `install.ps1` | Yes | Yes, in `well-document/scripts/` | Claude Code, Cursor, Codex, Antigravity |
| Local clone + installer | Yes | Yes | Same as the installers |

Without the linters, the `preview` verb and the companion skills fall back to manual checks. Use an installer, or call the [reusable CI gate](#linters--ci-integration), when you want deterministic results.

### Option 1: Skills CLI

Uses the [Vercel `skills` CLI](https://github.com/vercel-labs/skills). It discovers all five skills in this repository:

```bash
# Current project, interactive agent selection
npx skills add AtaCanYmc/well-document

# User-level install for every detected agent
npx skills add AtaCanYmc/well-document -g

# Non-interactive, specific agents
npx skills add AtaCanYmc/well-document --agent claude-code cursor codex -y
```

### Option 2: Claude Code Plugin Marketplace

Run inside Claude Code:

```text
# One step (Claude Code 2.1.275+)
/plugin install well-document --marketplace AtaCanYmc/well-document

# Or register the marketplace first, then install
/plugin marketplace add AtaCanYmc/well-document
/plugin install well-document@well-document
```

The plugin registers all five skills from `skills/`.

### Option 3: POSIX Installer (macOS & Linux)

Requires `curl` and `tar`, or `git`. With no flag, it installs into every agent directory that already exists under `$HOME`:

```bash
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh

# One agent, or all of them
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh -s -- --claude
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh -s -- --all
```

Flags: `--claude`, `--cursor`, `--codex`, `--antigravity`, `--all`, or a custom destination path. `--gemini` is an alias for `--antigravity`; it does not target Gemini CLI. Set `WELL_DOCUMENT_BRANCH` to install from a branch other than `main`.

### Option 4: PowerShell Installer (Windows)

```powershell
irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1 | iex

# One agent
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1))) -Claude
```

Switches: `-Claude`, `-Cursor`, `-Codex`, `-Antigravity` (alias `-Gemini`), `-All`, or a custom destination path. From CMD, prefix with `powershell -ExecutionPolicy Bypass -Command "..."`.

### Option 5: From a Local Clone

Do not clone the repository directly into a skills directory. The repository root has no `SKILL.md`, so agents will not load it. Clone it elsewhere and run the installer from the clone:

```bash
git clone --depth 1 https://github.com/AtaCanYmc/well-document.git ~/src/well-document
sh ~/src/well-document/install.sh --claude
```

To install into a project instead of your home directory, pass the destination path:

```bash
sh ~/src/well-document/install.sh .claude/skills/well-document
```

### Agent Skill Directories

The installers write to the user-level paths in the first column. Agents also read the other locations listed.

| Agent | Installer target | Also read | Project-level | Source |
| :--- | :--- | :--- | :--- | :--- |
| Claude Code | `~/.claude/skills/` | | `.claude/skills/` | Claude Code docs |
| Codex | `~/.codex/skills/` (deprecated, still read) | `~/.agents/skills/` | `.agents/skills/`, `.codex/skills/` | `openai/codex` source |
| Gemini CLI | | `~/.gemini/skills/`, `~/.agents/skills/` | `.gemini/skills/`, `.agents/skills/` | `gemini-cli` docs |
| Cursor | `~/.cursor/skills/` | | `.agents/skills/` | `skills` CLI 1.11 agent table |
| Antigravity | `~/.gemini/antigravity/skills/` | `~/.gemini/config/skills/` | `.agents/skills/` | `skills` CLI 1.11 agent table |

For Antigravity, the `skills` CLI targets `~/.gemini/config/skills/` rather than the installer's path. Use Option 1 if Antigravity does not list the skills after running the installer.

### Updating

```bash
# Skills CLI
npx skills update

# POSIX and PowerShell installers: rerun the install command
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh

# Local clone
git -C ~/src/well-document pull && sh ~/src/well-document/install.sh --claude

# Claude Code plugin, from a shell
claude plugin update well-document@well-document
```

Inside Claude Code, `/plugin marketplace update well-document` refreshes the marketplace, and `/reload-plugins` loads the update into the running session.

---

## Usage Scenarios

### Scenario 1: Initializing a Raw Codebase

> **Prompt:** `"well-document init"`

The agent reads your manifests (`package.json`, `Cargo.toml`, `pyproject.toml`, `go.mod`, and others), detects the archetype (CLI, library, service, monorepo, ML, or embedded), and lists candidate files with a one-sentence rationale each. It writes only the files you approve:

- Archetype-specific `README.md` with a grounded file tree and executable Quick Start
- `.gitignore` rules for the detected runtimes, IDEs, and secret files
- `SECURITY.md` with private disclosure channels and a response SLA
- `CONTRIBUTING.md` with Conventional Commits and a PR checklist
- `LICENSE` chosen for compatibility with your dependencies' licenses, with the real year and owner
- `ROADMAP.md` grounded in actual milestones
- `bruno/` or `postman/` API collections with sanitized variables and response assertions, when HTTP routes exist

### Scenario 2: Auditing Existing Documentation

> **Prompt:** `"/well-document-audit"`

Runs the linters, scores the six gates (`G1` to `G6` in [`slop-test.md`](skills/well-document/references/slop-test.md)), and returns a pass, warn, or fail table. Every row cites a file, line, or command output. No files change.

### Scenario 3: Polishing a Document

> **Prompt:** `"well-document polish README.md"`

Removes buzzwords, hype emojis, long dashes, and commands that cannot run against the repository. Keeps human-written architecture notes, domain warnings, and license notes.

### Scenario 4: Terminal Preview

> **Prompt:** `"well-document preview README.md"`

Renders the file with ANSI styling and prints a six-gate scorecard. When the linters are installed next to `preview.py`, the scorecard uses them, so it matches CI.

### Scenario 5: Multilingual Synchronization

> **Prompt:** `"/well-document-i18n"`

Translates new sections, copies code blocks verbatim, rewrites relative links for the translation's directory depth, and reruns the structural audit:

```bash
python3 scripts/sync-i18n.py --source README.md --target docs/translations/README.tr.md --lang tr --audit
```

### Scenario 6: Release Readiness

> **Prompt:** `"/well-document-release"`

Compares every file registered in `release-please-config.json` against `.release-please-manifest.json`, lists version fields that are not registered, and predicts the next version from Conventional Commits since the last tag:

```bash
python3 scripts/check-versions.py
```

---

## Linters & CI Integration

| Script | Checks | Fails on |
| :--- | :--- | :--- |
| `verify-anti-slop.py` | Buzzwords, filler words, unverified social proof, long dashes, emojis | Errors, or warnings with `--strict` |
| `verify-grounding.py` | Relative links, images, reference links, HTML `src`/`href`, heading anchors | Any unresolved target or anchor |
| `check-versions.py` | Release Please `extra-files` against the manifest version | Any drift, or invalid config |
| `sync-i18n.py` | Heading count, code block count, and code block content across translations | Any structural mismatch |
| `preview.py` | Terminal rendering and six-gate scorecard | Never; informational |

All linters accept `--format json`. `verify-anti-slop.py` and `verify-grounding.py` also accept `--format github` for inline pull request annotations.

Call the reusable gate from any repository. It fetches the linters itself:

```yaml
jobs:
  docs:
    uses: AtaCanYmc/well-document/.github/workflows/well-document-gate.yml@v1.10.0  # x-release-please-version
    with:
      paths: "README.md docs"
      strict: false
```

Or add the hooks to `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/AtaCanYmc/well-document
    rev: v1.10.0  # x-release-please-version
    hooks:
      - id: well-document-anti-slop
      - id: well-document-grounding
```

Quote a banned term on purpose with `<!-- well-document-ignore-line -->`, or wrap a block in `<!-- well-document-disable -->` and `<!-- well-document-enable -->`. Add team-specific phrases in `.well-document.json`. [Advanced Recipes](docs/recipes.md) documents every gate input, severity, and exit code.

---

## Compatibility

Each row lists what CI runs on every pull request. Anything outside this table is untested.

| Component | Requirement | Tested in CI |
| :--- | :--- | :--- |
| Linters in `scripts/` | Python 3.8+ standard library | Python 3.8, 3.11, and 3.13 on Ubuntu |
| `install.sh` | POSIX `sh`, plus `curl` and `tar` or `git` | `shellcheck` and an install into a temporary `$HOME` |
| `install.ps1` | PowerShell | PowerShell 7 on `windows-latest`, installing into a temporary profile |
| Reusable gate | GitHub-hosted Ubuntu runner | Runs against this repository in `--strict` mode |
| Website demo | A browser with Unicode regex property escapes and lookbehind | Findings compared with the Python linter in Node.js 22 |

---

## Project Website

The site at [atacanymc.github.io/well-document](https://atacanymc.github.io/well-document/) is built from `site/` by `.github/workflows/pages.yml`. `site/build.py` exports the rule lists from `scripts/verify-anti-slop.py` into `rules.json`, so the demo cannot drift from the CLI. `tests/test_site.py` runs both engines on every Markdown file in this repository and fails on any difference in line, column, severity, rule, or message.

Build and preview it locally:

```bash
python3 site/build.py _site
python3 -m http.server --directory _site 8000
```

---

## Repository Structure

```text
.
├── .claude-plugin/                  # Claude Code plugin & marketplace manifests
├── .cursor-plugin/                  # Cursor plugin manifest
├── .github/
│   ├── ISSUE_TEMPLATE/              # Bug report & feature request forms
│   ├── PULL_REQUEST_TEMPLATE/       # Pull request checklist
│   ├── CODEOWNERS                   # Review assignment
│   ├── dependabot.yml               # Weekly dependency updates
│   └── workflows/
│       ├── ci.yml                   # Tests, installer smoke tests, version & translation checks
│       ├── owner-auto-merge.yml     # Auto-merge for repository owner PRs
│       ├── pages.yml                # Builds, tests, and deploys the website
│       ├── release-please.yml       # CHANGELOG and version bumps
│       └── well-document-gate.yml   # Reusable anti-slop, link & version gate
├── .pre-commit-hooks.yaml           # Pre-commit hooks (anti-slop, grounding, version sync)
├── .release-please-manifest.json    # Current released version (single source of truth)
├── release-please-config.json       # Release Please config with extra-files version sync
├── docs/
│   ├── example-usages.md            # Prompt examples for every skill
│   ├── recipes.md                   # Gate inputs, hooks, linter tuning, auto-merge
│   ├── screenshots/                 # Banner and visual asset guidelines
│   └── translations/                # Localized README mirrors
├── scripts/
│   ├── check-versions.py            # Version drift detector
│   ├── preview.py                   # Terminal preview & six-gate scorecard
│   ├── sync-i18n.py                 # Translation scaffolder & parity auditor
│   ├── verify-anti-slop.py          # Anti-slop linter
│   └── verify-grounding.py          # Link, image & anchor validator
├── site/                            # Website source, browser linter & build script
├── skills/
│   ├── well-document/               # Primary skill, references & scoped README
│   ├── well-document-audit/         # Read-only audit skill
│   ├── well-document-ci/            # CI & automation skill
│   ├── well-document-i18n/          # Translation sync skill
│   └── well-document-release/       # Release readiness skill
├── tests/                           # Stdlib unittest suite for scripts/ and site/
├── install.ps1                      # Windows installer
├── install.sh                       # POSIX installer
├── package.json                     # Skills CLI & npm package manifest
├── plugin.json                      # Antigravity & Gemini CLI plugin manifest
├── CHANGELOG.md                     # Release history
├── CONTRIBUTING.md                  # Contribution workflow & local checks
├── ROADMAP.md                       # Delivered and planned milestones
├── SECURITY.md                      # Vulnerability disclosure policy
└── LICENSE                          # MIT License
```

---

## Frequently Asked Questions

#### Does `well-document` send code or telemetry anywhere?
The skills and linters make no network calls and collect no telemetry. Network access happens only when you choose it: the installers and the Skills CLI download this repository from GitHub, and the reusable CI gate checks it out at `tooling_ref`. Your agent's own provider still receives whatever the agent reads, as with any skill.

#### How is this different from Cookiecutter or Yeoman?
Template generators copy fixed files into a new project. `well-document` works on an existing codebase: the agent reads the real tree and manifests, and the linters reject documentation that references files, anchors, or versions that do not exist.

#### Can our team add its own banned phrases?
Yes, at two levels. For CI and pre-commit, add `.well-document.json` at the repository root with `banned`, `discouraged`, and `allow` lists. `verify-anti-slop.py` loads it automatically. For agent behavior, fork the skill and edit `skills/well-document/references/anti-patterns.md`. See [Advanced Recipes](docs/recipes.md#team-rules-file).

#### Why did the linter flag a word inside my rule catalog?
The linter cannot tell quoting from using. Mark intentional quotes with `<!-- well-document-ignore-line -->` or a disable/enable block, as this repository does in `skills/well-document/references/anti-patterns.md`.

---

## Documentation

- [Project Website](https://atacanymc.github.io/well-document/)
- [Example Usages](docs/example-usages.md)
- [Advanced Recipes](docs/recipes.md)
- [Skill Distribution README](skills/well-document/README.md)
- [Contributing Guidelines](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
- [Project Roadmap](ROADMAP.md)
- [Release History (Changelog)](CHANGELOG.md)
- [Turkish Translation (Türkçe)](docs/translations/README.tr.md)

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
