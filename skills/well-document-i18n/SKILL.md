---
name: well-document-i18n
description: >
  Synchronize README.md and translated documentation under docs/translations/.
  Use for /well-document-i18n or when updating multilingual repository docs.
---

# well-document-i18n

Keep `README.md` and `docs/translations/` synchronized.

## Workflow

1. **Load Guidance**:
   - Read `../well-document/references/i18n.md` for translation structure, badge/language-switcher conventions, and sync rules.

2. **Inspect State**:
   - Check `README.md`, `docs/translations/*.md`, and `scripts/sync-i18n.py` (if present in the repo).
   - Identify missing sections, outdated code blocks, or broken relative links across translations.

3. **Synchronize**:
   - Update existing translations (or scaffold requested language files) while preserving code blocks, commands, and file paths verbatim.
   - Ensure language switcher links at the top of `README.md` and each translation file match.

4. **Verify**:
   - Run `scripts/sync-i18n.py` if available, or verify all translation links and headings match `README.md`.
