<div align="center">

<img src="docs/screenshots/banner.svg" alt="well-document banner" width="100%" />

# well-document

**Anti-AI-slop repository governance and documentation skill for AI coding assistants.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/AtaCanYmc/well-document/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![Skill: AI Agent](https://img.shields.io/badge/Skill-AI%20Agent-purple.svg)](skills/well-document/SKILL.md)
[![Release](https://img.shields.io/github/v/release/AtaCanYmc/well-document?sort=semver)](CHANGELOG.md)
[![Governance: Strict](https://img.shields.io/badge/Governance-Conventional%20Commits-orange.svg)](CONTRIBUTING.md)

</div>

---

## Overview

`well-document` is an open-source AI agent skill (compatible with Cursor, Claude Code, Antigravity, Windsurf, and custom agentic workflows) that turns raw, undocumented codebases into repositories with verified links, grounded file trees, and enforced governance files.

Unlike generic boilerplate scripts or AI generators that produce emoji vomit and buzzword-heavy marketing fluff, `well-document` enforces structural rigor, authentic technical specifications, and production-grade governance.

---

## Table of Contents

- [Overview](#overview)
- [Technical Specifications](#technical-specifications)
- [Installation](#installation)
  - [Agent Compatibility Matrix](#agent-compatibility-matrix)
  - [Option 1: Skills CLI (Recommended)](#option-1-skills-cli-recommended)
  - [Option 2: One-Line POSIX Installer](#option-2-one-line-posix-installer-macos--linux)
  - [Option 3: PowerShell Installer (Windows)](#option-3-powershell-installer-windows-powershell--cmd)
  - [Option 4: Manual Configuration](#option-4-manual-agent-configuration)
  - [Option 5: Claude Code Plugin Marketplace](#option-5-claude-code-plugin-marketplace)
  - [Updating](#updating)
- [Quick Start & Usage Scenarios](#quick-start--usage-scenarios)
- [Repository Structure](#repository-structure)
- [Frequently Asked Questions](#frequently-asked-questions)
- [Documentation](#documentation)
- [License](#license)

---

## Technical Specifications

- **Zero Buzzword Policy**: Strips meaningless adjectives (*"seamless"*, *"blazingly fast"*, *"revolutionary"*) in favor of concrete architectural contracts.
- **Strict Emoji Discipline**: Completely eliminates frivolous inline emojis. Top-level headers may feature at most one neutral, functional icon.
- **Grounding Verification**: Ensures all referenced file paths, package scripts, and dependencies physically exist on disk before emitting documentation.
- **Archetype Awareness**: Automatically selects the optimal documentation structure based on the project's interface:
  - **CLI Utility**: Flags, shell pipelines, subcommands, config files.
  - **Library / SDK**: API surface, typed import snippets, runtime matrices.
  - **Web / Backend Service**: Docker, environment variables (`.env.example`), migrations, endpoints, and conditional Bruno/Postman API collections with test assertions.
  - **Monorepo**: Workspace mappings, topological build commands.
  - **Machine Learning / AI**: Model cards, dataset manifests with SHA-256 checksums, VRAM requirements, W&B configs.
  - **Hardware & Embedded**: Microcontroller pinouts, Flash and SRAM memory maps, toolchains, schematics, flashing.
- **Governance Standards**: Implements private security vulnerability disclosure protocols (48h response SLA) and Conventional Commits enforcement.
- **User-Confirmed Scaffolding**: Never unilaterally dumps unwanted files into a repository. Itemizes candidate governance documents and requests explicit user approval before writing anything to disk.

---

## Installation

`well-document` can be installed globally across your system agent directories or linked directly into a specific project repository.

### Agent Compatibility Matrix

| AI Agent Environment | Global Skill Directory | Workspace-Level Path | Status |
| :--- | :--- | :--- | :---: |
| **Google Antigravity / Gemini CLI** | `~/.gemini/antigravity/skills/` | `.gemini/skills/` | Verified |
| **Claude Code** | `~/.claude/skills/` | `.claude/skills/` | Verified |
| **Cursor** | `~/.cursor/skills/` | `.cursor/skills/` | Verified |
| **OpenAI Codex / Copilot CLI** | `~/.codex/skills/` | `.codex/skills/` | Verified |

---

### Option 1: Skills CLI (Recommended)

The standard, package-managed way to install AI agent skills across Cursor, Claude Code, Antigravity, and Codex:

```bash
# Add to current workspace/project repository
npx skills add AtaCanYmc/well-document

# Install globally across all detected AI agents on your machine
npx skills add AtaCanYmc/well-document -g

# Install non-interactively to specific agents
npx skills add AtaCanYmc/well-document --agent cursor claude-code antigravity -y
```

---

### Option 2: One-Line POSIX Installer (macOS & Linux)

Direct shell installer with zero dependencies:

```bash
# Auto-detect all installed agent environments
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh

# Or install for a specific agent target:
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh -s -- --antigravity
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh -s -- --claude
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh -s -- --cursor
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh -s -- --codex
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh -s -- --all
```

---

### Option 3: PowerShell Installer (Windows PowerShell & CMD)

Direct installer for Windows environments with zero dependencies:

```powershell
# In PowerShell (Auto-detect all installed agent environments):
irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1 | iex

# Or in Windows CMD:
powershell -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1 | iex"

# Or install for a specific agent target (PowerShell):
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1))) -Antigravity
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1))) -Claude
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1))) -Cursor
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1))) -Codex
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1))) -All

# Or run locally from cloned repository:
.\install.ps1
```

---

### Option 4: Manual Agent Configuration

#### 1. Google Antigravity & Gemini CLI
Add `well-document` to your global or project-level Gemini/Antigravity skills path:
```bash
# Global Antigravity skills directory
mkdir -p ~/.gemini/antigravity/skills/well-document
git clone https://github.com/AtaCanYmc/well-document.git ~/.gemini/antigravity/skills/well-document

# Or as a workspace-specific skill in your active repository:
mkdir -p .gemini/skills/well-document
cp -r path/to/well-document/* .gemini/skills/well-document/
```

#### 2. Claude Code
Install into Claude Code's recognized skill inventory:
```bash
# Global skills directory
mkdir -p ~/.claude/skills/well-document
git clone https://github.com/AtaCanYmc/well-document.git ~/.claude/skills/well-document

# Or repository-scoped rules
mkdir -p .claude/skills/well-document
cp -r path/to/well-document/* .claude/skills/well-document/
```

#### 3. Cursor
Configure as a Cursor skill or rule directory:
```bash
# Global Cursor skill definition
mkdir -p ~/.cursor/skills/well-document
git clone https://github.com/AtaCanYmc/well-document.git ~/.cursor/skills/well-document

# Project-level Cursor rules (.cursorrules / .cursor/rules)
mkdir -p .cursor/skills/well-document
cp -r path/to/well-document/* .cursor/skills/well-document/
```

#### 4. OpenAI Codex & GitHub Copilot
Mount into your Codex / Copilot CLI instruction directory:
```bash
# Global Codex instruction path
mkdir -p ~/.codex/skills/well-document
git clone https://github.com/AtaCanYmc/well-document.git ~/.codex/skills/well-document

# Or specify as a prompt instruction file:
export CODEX_INSTRUCTION_PATH="$HOME/.codex/skills/well-document/SKILL.md"
```

---

### Option 5: Claude Code Plugin Marketplace

Install `well-document` directly inside Claude Code as a plugin from this repository's marketplace manifest:

```text
/plugin marketplace add AtaCanYmc/well-document
/plugin install well-document@well-document
```

The plugin registers all five skills from `skills/`: `well-document`, `well-document-audit`, `well-document-ci`, `well-document-i18n`, and `well-document-release`.

---

### Updating

Rerun the installer or update command corresponding to your installation method:

```bash
# Skills CLI
npx skills update

# POSIX (macOS & Linux)
curl -fsSL https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.sh | sh

# Windows (PowerShell)
irm https://raw.githubusercontent.com/AtaCanYmc/well-document/main/install.ps1 | iex

# Manual Git clone (Antigravity example)
git -C ~/.gemini/antigravity/skills/well-document pull

# Claude Code plugin
# Run inside Claude Code: /plugin update well-document@well-document
```

---

## Quick Start & Usage Scenarios

Once installed, invoke `well-document` within your AI coding assistant prompt:

### Scenario 1: Initializing a Raw Codebase

> **Prompt:** `"well-document init"`

The agent inspects your project manifests (`package.json`, `Cargo.toml`, `pyproject.toml`, etc.), identifies the project archetype, presents candidate documentation files with rationale, requests your confirmation, and scaffolds only approved assets:
- Clean, archetype-specific `README.md`
- `.gitignore` rules for the detected runtimes, IDEs, and secret files
- `SECURITY.md` with structured vulnerability reporting
- `CONTRIBUTING.md` with Conventional Commits and PR criteria
- Standard `LICENSE` (MIT)
- `ROADMAP.md` grounded in your actual milestones
- Conditional `bruno/` or `postman/` API collections with sanitized environment variables and executable response assertions when backend/API routes are detected

### Scenario 2: Auditing Existing Repository Documentation

> **Prompt:** `"well-document audit"`

Evaluates your current documentation against the 6 evaluation gates (`G1–G6` in `references/slop-test.md`) and outputs an actionable punch list with zero unprompted file modifications.

### Scenario 3: Polishing a Bloated or AI-Slop Document

> **Prompt:** `"well-document polish README.md"`

Strips out rocket emojis, marketing copy, and unexecutable instructions, replacing them with accurate architectural descriptions and verifiable command blocks.

### Scenario 4: Interactive Terminal Preview

> **Prompt:** `"well-document preview README.md"`

Renders an ANSI-styled preview of your documentation directly in the terminal, evaluating all 6 anti-slop audit gates in real time with an inline scorecard.

### Scenario 5: Multi-Lingual Synchronization

> **Prompt:** `"well-document i18n --init tr"`

Scaffolds a translation template with verbatim code blocks and exact structural parity, or audits an existing translation against machine translation slop:

```bash
python3 scripts/sync-i18n.py --source README.md --target docs/translations/README.tr.md --lang tr --audit
```

### Scenario 6: Enforcing the Rules in CI and Pre-Commit

The linters in `scripts/` are standalone Python 3.8+ files with no dependencies. Call the reusable gate from any repository:

```yaml
jobs:
  docs:
    uses: AtaCanYmc/well-document/.github/workflows/well-document-gate.yml@main
    with:
      paths: "README.md docs"
      strict: false
```

Or add the hooks to `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/AtaCanYmc/well-document
    rev: main  # pin a release tag newer than v1.9.0 (earlier hooks need packaging)
    hooks:
      - id: well-document-anti-slop
      - id: well-document-grounding
```

Quote a banned term on purpose with `<!-- well-document-ignore-line -->`, or wrap a block in `<!-- well-document-disable -->` and `<!-- well-document-enable -->`. See [Advanced Recipes](docs/recipes.md) for every option.

---

## Repository Structure

```text
.
├── .github/
│   ├── ISSUE_TEMPLATE/              # GitHub issue forms (bug reports, feature requests & config)
│   ├── PULL_REQUEST_TEMPLATE/       # Standardized pull request template
│   ├── CODEOWNERS                   # PR review responsibility assignment
│   ├── dependabot.yml               # Automated weekly dependency updates
│   └── workflows/
│       ├── ci.yml                   # Continuous integration (syntax, governance, anti-slop)
│       ├── owner-auto-merge.yml     # Automated squash merge for repository owner PRs
│       ├── release-please.yml       # Automated CHANGELOG & semantic versioning releases
│       └── well-document-gate.yml   # Reusable anti-slop and governance gate workflow
├── .claude-plugin/                  # Claude Code plugin & marketplace manifests
├── .cursor-plugin/                  # Cursor plugin manifest
├── .editorconfig                    # Universal IDE & editor formatting rules
├── .gitattributes                  # Git line-ending normalization & export filters
├── .markdownlint.json               # Markdown lint rules (relaxed for tables, Mermaid & HTML)
├── .pre-commit-hooks.yaml           # Pre-commit framework hooks (grounding, anti-slop, version sync)
├── .release-please-manifest.json    # Current released version (single source of truth)
├── release-please-config.json       # Release Please config with extra-files version sync
├── package.json                     # Skills CLI & npm package manifest
├── plugin.json                      # Google Antigravity & Gemini CLI plugin manifest
├── scripts/
│   ├── check-versions.py            # Version drift detector for release-please extra-files
│   ├── preview.py                   # Interactive terminal markdown preview & audit inspector
│   ├── sync-i18n.py                 # Multi-lingual documentation synchronizer and auditor
│   ├── verify-anti-slop.py          # Anti-slop linter (buzzwords, claims, dashes, emojis)
│   └── verify-grounding.py          # Relative link, image & heading anchor validator
├── skills/
│   ├── well-document/
│   │   ├── README.md                # Scoped subfolder documentation for the skill distribution
│   │   ├── SKILL.md                 # Primary AI agent skill definition & instructions
│   │   └── references/              # Knowledge bases loaded by the agent
│   │       ├── anti-patterns.md     # Catalog of AI-slop documentation tells & fixes
│   │       ├── archetypes.md        # Layout standards (CLI, Library, Web, ML, Embedded)
│   │       ├── automation.md        # CI/CD, Dependabot, Release Please & Issue/PR templates
│   │       ├── diagrams.md          # Technical Mermaid diagram standards & anti-slop rules
│   │       ├── i18n.md              # Multi-lingual documentation anti-slop guidelines
│   │       ├── licensing.md         # Open-source legal triage & dependency compatibility matrix
│   │       └── slop-test.md         # 6-point pre-emit audit scorecard
│   ├── well-document-audit/         # Read-only documentation & governance audit skill
│   ├── well-document-ci/            # CI/CD, Dependabot & auto-merge optimization skill
│   ├── well-document-i18n/          # Multilingual README & translation sync skill
│   └── well-document-release/       # Release readiness & manifest version sync skill
├── tests/                           # Stdlib unittest suite for scripts/
├── install.ps1                      # Windows PowerShell / CMD installer
├── install.sh                       # Portable POSIX shell installer
├── docs/
│   ├── recipes.md                   # Advanced recipes (CI actions, pre-commit, monorepos)
│   ├── screenshots/                 # Asset guidelines & banner assets
│   └── translations/                # Localized documentation mirrors
├── CHANGELOG.md                     # Semantic version release history
├── CONTRIBUTING.md                  # Contribution standards & Conventional Commits
├── SECURITY.md                      # Vulnerability disclosure policy
├── ROADMAP.md                       # Version milestones
└── LICENSE                          # MIT License
```

---

## Frequently Asked Questions

#### Does `well-document` send codebase telemetry or code snippets off-machine?
No. `well-document` is a static AI agent skill consisting entirely of markdown rules and reference specifications. It executes strictly within your local AI agent session (Cursor, Claude Code, Antigravity) with zero telemetry, zero analytics, and zero external network calls.

#### How does this differ from traditional boilerplate generators (Cookiecutter, Yeoman)?
Traditional boilerplate generators copy static, rigid string templates and often overwrite or create fictional folders. `well-document` gives your AI assistant an anti-AI-slop protocol to inspect the real codebase tree, detect accurate entry points, infer project archetypes, and produce bespoke documentation that accurately reflects your real code.

#### Can our engineering team customize or enforce custom anti-slop rules?
Yes, at two levels. For CI and pre-commit enforcement, add a `.well-document.json` file at the repository root with `banned`, `discouraged`, and `allow` phrase lists. `verify-anti-slop.py` reads it automatically. For agent behavior, fork the skill and edit `skills/well-document/references/anti-patterns.md` to add team-specific jargon, badges, or internal security reporting endpoints. See [Advanced Recipes](docs/recipes.md#team-rules-file).

#### Can I install this with `npx skills add`?
Yes. `well-document` follows the standard Agent Skills specification. Once published to GitHub, any developer can install it via `npx skills add AtaCanYmc/well-document` or globally via `npx skills add AtaCanYmc/well-document -g`.

---

## Documentation

- [Contributing Guidelines](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
- [Project Roadmap](ROADMAP.md)
- [Release History (Changelog)](CHANGELOG.md)
- [Advanced Recipes](docs/recipes.md)
- [Turkish Translation (Türkçe)](docs/translations/README.tr.md)

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
