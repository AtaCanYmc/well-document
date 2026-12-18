# Example Usages

Prompts for `well-document` and its companion skills, with what each one reads, writes, and runs. Slash-command forms work in agents that expose skills as commands, such as Claude Code. In other agents, type the same words as a request.

---

## Table of Contents

- [Start a New Open-Source Repository](#start-a-new-open-source-repository)
- [Clean Up an Existing README](#clean-up-an-existing-readme)
- [Audit Before Publishing](#audit-before-publishing)
- [Set Up CI and Automation](#set-up-ci-and-automation)
- [Keep Translations in Sync](#keep-translations-in-sync)
- [Prepare a Release](#prepare-a-release)
- [Run the Checks Without an Agent](#run-the-checks-without-an-agent)

---

## Start a New Open-Source Repository

```text
/well-document init
```

1. The agent reads manifests, entry points, routes, container files, and dependency licenses.
2. It picks an archetype and lists candidate files, each with a one-sentence reason.
3. You choose which files to create. Nothing is written before you answer.
4. It writes the approved files, then runs `verify-anti-slop.py --strict` and `verify-grounding.py` on them and fixes every finding before reporting.

Narrow the scope when you only want part of the set:

```text
/well-document init, only README.md and CONTRIBUTING.md
```

---

## Clean Up an Existing README

```text
/well-document polish README.md
```

Removes buzzwords, hype emojis, long dashes, unverifiable claims, and commands that reference missing files. Human-written architecture notes, domain warnings, and license notes stay. Preview the result with the six-gate scorecard:

```text
/well-document preview README.md
```

---

## Audit Before Publishing

```text
/well-document-audit
```

Read-only. The report has a fixed format: a six-gate scorecard, the linter totals, a pass/warn/fail table where every warn or fail cites a file and line, and the three highest-impact fixes. Use it as a pull request checklist or before making a repository public.

---

## Set Up CI and Automation

```text
/well-document-ci
```

Inventories `.github/workflows/`, `dependabot.yml`, Release Please files, and pre-commit hooks, then proposes changes: `permissions` and `concurrency` blocks, grouped Dependabot updates, auto-merge workflows, and the reusable `well-document-gate.yml` caller. It also rejects two known-broken patterns: multi-line `python3 -c` scripts in YAML, and `language: python` pre-commit hooks without packaging.

The summary lists repository settings you must enable by hand, such as **Allow auto-merge**.

---

## Keep Translations in Sync

```text
/well-document-i18n
```

Runs the structural audit for each file in `docs/translations/`, translates new sections, copies code blocks verbatim, and adjusts relative links for the translation's directory depth. It finishes by rerunning the audit and the anchor check, so translated Table of Contents links resolve.

---

## Prepare a Release

```text
/well-document-release
```

Runs `check-versions.py`, lists version-bearing files missing from `release-please-config.json`, verifies the latest tag and `CHANGELOG.md` heading, flags non-conventional commit subjects, and predicts the next version. It changes files only when you ask.

---

## Run the Checks Without an Agent

The same checks run from a shell. Paths assume an installer-based install for Claude Code. Use `scripts/` instead when working inside a clone of this repository.

```bash
S=~/.claude/skills/well-document/scripts

python3 $S/verify-anti-slop.py README.md docs --strict
python3 $S/verify-grounding.py .
python3 $S/check-versions.py
python3 $S/sync-i18n.py --source README.md --target docs/translations/README.tr.md --lang tr --audit
python3 $S/preview.py README.md --score-only
```

See [Advanced Recipes](recipes.md) for CI gate inputs, pre-commit hooks, severities, suppression comments, and team rule files.
