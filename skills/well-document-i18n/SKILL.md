---
name: well-document-i18n
description: >
  Synchronize README.md and translated documentation under docs/translations/.
  Use for /well-document-i18n or when updating multilingual repository docs.
version: 1.11.0 # x-release-please-version
---

# well-document-i18n

Keep `README.md` and `docs/translations/` synchronized.

## Workflow

### 1. Load Guidance

Read `../well-document/references/i18n.md` for translation structure, language-switcher conventions, and sync rules.

### 2. Measure Drift

Locate `sync-i18n.py` in `../well-document/scripts/` (skill install) or `scripts/` (repository checkout). For each translation file, run:

```bash
python3 <scripts-dir>/sync-i18n.py --source README.md --target docs/translations/README.<lang>.md --lang <lang> --audit
```

The audit compares heading count, code block count, and code block contents. Record every mismatch before editing.

### 3. Synchronize

- Translate new or changed sections. Copy code blocks, commands, file paths, and file trees verbatim from the source.
- Rewrite relative links for the translation's directory depth, for example `CHANGELOG.md` becomes `../../CHANGELOG.md`.
- Translate heading text, then update the translation's Table of Contents anchors to match the translated headings.
- Keep language switcher links at the top of `README.md` and each translation identical in order and targets.

### 4. Verify

Rerun the audit until it passes, then validate anchors:

```bash
python3 <scripts-dir>/verify-grounding.py README.md docs/translations
```

Report the final output of both commands.
