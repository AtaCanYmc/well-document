# Contributing Guidelines

We welcome contributions to `well-document`. This project maintains strict engineering standards to ensure all generated governance rules and documentation remain clear, technically accurate, and free of AI-generated fluff.

---

## Code of Conduct

All participants agree to maintain professional, technical, and constructive interactions. Disagreements must be addressed with technical rationale, benchmarks, or reproducible examples.

---

## Contribution Workflow

### 1. Branch Naming

Create a feature branch from `main` using standard prefixes:
- `feat/<feature-name>`: New archetypes, rules, or generator features.
- `fix/<bug-name>`: Fixes for anti-patterns or template bugs.
- `docs/<subject>`: Documentation enhancements or new recipes.
- `refactor/<subject>`: Structural simplification or template refinement.

### 2. Commit Message Standards

We enforce [Conventional Commits (v1.0.0)](https://www.conventionalcommits.org/). Each commit message must follow this schema:

```text
<type>(<scope>): <short description>

[optional technical context / reasoning]
```

#### Allowed Types
- `feat`: New skill feature, archetype, or generator rule.
- `fix`: Bug fix in template rendering or detection.
- `docs`: Documentation, recipes, or guideline updates.
- `refactor`: Structural reorganization without functional changes.
- `test`: Addition or modification of verification tests.
- `chore`: Maintenance of build or deployment scripts.

#### Examples
- `feat(archetypes): add microservice backend template with docker compose`
- `fix(anti-patterns): include ungrounded benchmark detection rule`
- `docs(recipes): document GitHub Actions governance gate`

---

## Local Development

The tooling in `scripts/` uses only the Python standard library (3.8+). No install step is required. Run the same checks as CI before pushing:

```bash
# Unit tests for every script
python3 -m unittest discover -s tests -v

# Lint the repository's own documentation (CHANGELOG.md is generated and excluded)
python3 scripts/verify-anti-slop.py README.md CONTRIBUTING.md SECURITY.md ROADMAP.md docs skills --strict
python3 scripts/verify-grounding.py .

# Confirm every manifest carries the version in .release-please-manifest.json
python3 scripts/check-versions.py

# Confirm the Turkish translation is structurally aligned
python3 scripts/sync-i18n.py --source README.md --target docs/translations/README.tr.md --lang tr --audit
```

The website tests in `tests/test_site.py` compare the browser linter with the Python linter through Node.js. Without `node` on `PATH` that comparison is skipped locally; CI sets `WELL_DOCUMENT_REQUIRE_NODE=1` so it always runs there. To preview the site:

```bash
python3 site/build.py _site
python3 -m http.server --directory _site 8000
```

Do not edit version numbers by hand. Release Please bumps every file listed in `release-please-config.json`. When you add a new version-bearing file, register it under `extra-files` in the same pull request.

---

## Changing Rules and Skills

Several rules and lists live in more than one file. Change every copy in the same pull request, or the agent and the linters will disagree.

| Change | Update together |
| :--- | :--- |
| Add or remove a banned word | Rule 3 in `skills/well-document/SKILL.md`, `ERROR_BUZZWORDS` or `WARNING_BUZZWORDS` in `scripts/verify-anti-slop.py`, `skills/well-document/references/anti-patterns.md`, and a case in `tests/test_verify_anti_slop.py` |
| Add a skill | A `skills/well-document-<name>/SKILL.md` with a `version:` line carrying the release marker, a `generic` entry in `release-please-config.json`, the Skills table in `README.md` and `docs/translations/README.tr.md`, and `docs/example-usages.md`. The installers discover `skills/well-document-*/` automatically. |
| Add a script | `scripts/<name>.py` with a shebang and executable bit, tests in `tests/`, the linter table in `README.md` and its translation, and `docs/recipes.md` |
| Change how `scan_text()` in `scripts/verify-anti-slop.py` reads a line (fences, ignore directives, emoji, columns) | The same logic in `site/linter.js`. Rule lists need no copy: `site/build.py` exports them. `tests/test_site.py` fails when the two engines disagree. |
| Change site copy in `site/index.html` | Nothing else, but the copy must pass the anti-slop linter. `tests/test_site.py` lints the page and checks its local links, anchors, and ARIA references. |
| Change a README heading or code block | The same heading level and an identical code block in every file under `docs/translations/`. CI runs the parity audit. |

---

## Review & Pull Request Checklist

Before opening a Pull Request:
1. Ensure your edits conform to the anti-AI-slop rules in `skills/well-document/references/anti-patterns.md`.
2. Run the pre-emit verification scorecard (`skills/well-document/references/slop-test.md`). All 6 gates must score **4 or 5**.
3. Do not introduce frivolous emojis or buzzwords (*"seamless"*, *"blazingly fast"*). <!-- well-document-ignore-line -->
4. Verify that any code snippets in `docs/` or `skills/well-document/references/` are syntactically valid and copy-paste executable.

---

## Pull Request Lifecycle

1. Open a PR against `main`.
2. Provide a clear summary of the changes and the rationale behind any modified rules.
3. Address review comments promptly. PRs adhering to the standards will be reviewed within 48 hours.
