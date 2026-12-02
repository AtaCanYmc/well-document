---
name: well-document-release
description: >
  Verify version synchronization across manifests, CHANGELOG.md, and
  release-please configuration before cutting a release. Use for
  /well-document-release.
---

# well-document-release

Validate release readiness and version synchronization across repository manifests.

## Workflow

1. **Inspect Versioned Files**:
   - Read `package.json`, `plugin.json`, `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json`, `.release-please-manifest.json`, `release-please-config.json`, and `CHANGELOG.md` (whichever exist).

2. **Check Consistency**:
   - Verify all manifest versions match `.release-please-manifest.json` (if used) and the latest `CHANGELOG.md` entry.
   - Verify `release-please-config.json` `extra-files` covers every version-bearing manifest.
   - Check `git log` since the last tag for Conventional Commits compliance.

3. **Fix or Report**:
   - Fix any manifest version drift or missing `extra-files` entries if requested, or report exact mismatches and the next expected semver bump.
