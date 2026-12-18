[← Back to Root Repository](../../README.md)

# well-document Skill Distribution

This directory contains the primary AI agent skill definition and reference knowledge bases for `well-document`.

---

## Table of Contents

- [Overview](#overview)
- [Directory Layout](#directory-layout)
- [Agent Loading & Invocations](#agent-loading--invocations)
- [Reference Index](#reference-index)

---

## Overview

`skills/well-document/` is the primary skill. Agents load `SKILL.md` and read files in `references/` on demand. Four companion skills (`well-document-audit`, `well-document-ci`, `well-document-i18n`, `well-document-release`) live next to it and load rules from `../well-document/`, so all five must be installed side by side.

The deterministic linters live in the root [`scripts/`](../../scripts/) directory, not in this folder. The skill looks for them in this order:

| Location | Created by |
| :--- | :--- |
| `scripts/` in the target repository | A clone of this repository, or a project that vendors the scripts |
| `<skill-dir>/scripts/` | `install.sh` and `install.ps1` |
| `${CLAUDE_PLUGIN_ROOT}/scripts/` | The Claude Code plugin |

Skills CLI installs (`npx skills add`) copy this folder without `scripts/`. The skill then states that the checks ran manually.

---

## Directory Layout

```text
skills/well-document/
├── README.md                # Package overview, directory layout, and reference index
├── SKILL.md                 # Master skill prompt, verbs, and execution flow
├── scripts/                 # Present only after install.sh / install.ps1 (copied from root scripts/)
└── references/              # Specialized knowledge bases loaded on demand
    ├── anti-patterns.md     # Catalog of AI-slop documentation tells & remediations
    ├── archetypes.md        # Layout standards for CLI, Library, Web, Monorepo, ML, Embedded
    ├── automation.md        # CI/CD, Dependabot, Release Please, Gate & Pre-Commit hooks
    ├── diagrams.md          # Technical Mermaid diagram standards & anti-slop rules
    ├── i18n.md              # Multi-lingual documentation anti-slop guidelines
    ├── licensing.md         # Open-source legal triage & dependency compatibility matrix
    └── slop-test.md         # 6-point pre-emit audit scorecard
```

---

## Agent Loading & Invocations

When loaded into an AI coding assistant, the skill activates the following primary verbs:
- `well-document init`: Scans the repository, proposes candidate governance and documentation files, requests user confirmation, and scaffolds only approved files.
- `well-document audit`: Evaluates existing documentation against the 6 evaluation gates without modifying files. `/well-document-audit` adds script evidence and a fixed report format.
- `well-document polish <file>`: Rewrites a specific file to remove buzzwords, hype emojis, and unverified commands.
- `well-document preview <file>`: Renders an interactive terminal preview with real-time 6-gate audit scoring.
- `well-document i18n <action>`: Scaffolds or audits multi-lingual documentation against translation slop.
- `well-document recipes`: Outputs advanced CI and pre-commit automation recipes.

---

## Reference Index

- [`references/anti-patterns.md`](references/anti-patterns.md): Banned buzzwords, emoji rules, and hallucination preventions.
- [`references/archetypes.md`](references/archetypes.md): Layout standards for CLI, Library, Web, Monorepos, Subfolders, Machine Learning, and Embedded Systems.
- [`references/automation.md`](references/automation.md): GitHub Actions CI matrices, Dependabot, Release Please, Reusable Governance Gate, Issue/PR templates, and Pre-Commit hooks.
- [`references/diagrams.md`](references/diagrams.md): Clean Mermaid flowchart, sequence, and state diagrams.
- [`references/i18n.md`](references/i18n.md): Multi-lingual documentation anti-slop guidelines and synchronization protocol.
- [`references/licensing.md`](references/licensing.md): Copyleft infection triage and license compatibility.
- [`references/slop-test.md`](references/slop-test.md): 6-point pre-emit scorecard (G1–G6).
