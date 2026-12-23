#!/usr/bin/env python3
"""
check-versions.py - Detect version drift across release-managed files

Reads release-please-config.json and .release-please-manifest.json, then checks
that every registered extra-file carries the manifest version:

  type "json"     value at "jsonpath" (subset: $.key.key[0].key)
  type "generic"  every line holding an x-release-please-version marker

Zero external dependencies (Python 3.8+).

Usage:
  check-versions.py [--root DIR] [--config FILE] [--manifest FILE] [--format text|json]

Exit codes: 0 in sync, 1 drift found, 2 configuration error.
"""

import argparse
import json
import os
import re
import sys

MARKER = "x-release-please-version"
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
SEMVER_RE = re.compile(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?")
JSONPATH_TOKEN_RE = re.compile(r"\.([A-Za-z_][\w-]*)|\[(\d+)\]|\[['\"]([^'\"]+)['\"]\]")


class ConfigError(Exception):
    pass


def resolve_jsonpath(data, path):
    if not path.startswith("$"):
        raise ConfigError("Unsupported jsonpath '%s' (must start with '$')" % path)
    rest = path[1:]
    pos = 0
    node = data
    while pos < len(rest):
        m = JSONPATH_TOKEN_RE.match(rest, pos)
        if not m:
            raise ConfigError("Unsupported jsonpath syntax '%s'" % path)
        key, index, quoted = m.groups()
        try:
            node = node[int(index)] if index is not None else node[key if key is not None else quoted]
        except (KeyError, IndexError, TypeError):
            return None
        pos = m.end()
    return node


def check_json(path, jsonpath, expected):
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    found = resolve_jsonpath(data, jsonpath)
    if found is None:
        return ["%s: %s not found" % (path, jsonpath)]
    if found != expected:
        return ["%s: %s is %s, expected %s" % (path, jsonpath, found, expected)]
    return []


def check_generic(path, expected):
    issues = []
    markers = 0
    with open(path, "r", encoding="utf-8") as fh:
        for n, line in enumerate(fh, start=1):
            # Prose that mentions the marker inside `code` is documentation, not a marker.
            if MARKER not in INLINE_CODE_RE.sub("", line):
                continue
            markers += 1
            versions = SEMVER_RE.findall(line)
            if not versions:
                issues.append("%s:%d: marker line has no version" % (path, n))
            elif versions[0] != expected:
                issues.append("%s:%d: version is %s, expected %s" % (path, n, versions[0], expected))
            elif len(versions) > 1:
                # Release Please rewrites only the first version on a marker line.
                issues.append("%s:%d: marker line has %d versions; Release Please updates only the first"
                              % (path, n, len(versions)))
    if markers == 0:
        issues.append("%s: no '%s' marker found" % (path, MARKER))
    return issues


def run(root, config_path, manifest_path):
    cfg_file = os.path.join(root, config_path)
    man_file = os.path.join(root, manifest_path)
    for f in (cfg_file, man_file):
        if not os.path.isfile(f):
            raise ConfigError("Missing %s" % os.path.relpath(f, root))
    with open(cfg_file, encoding="utf-8") as fh:
        config = json.load(fh)
    with open(man_file, encoding="utf-8") as fh:
        manifest = json.load(fh)

    issues = []
    checked = 0
    for pkg, pkg_cfg in sorted(config.get("packages", {}).items()):
        expected = manifest.get(pkg)
        if not expected:
            issues.append("%s: package '%s' missing from manifest" % (manifest_path, pkg))
            continue
        for entry in pkg_cfg.get("extra-files", []):
            if isinstance(entry, str):
                entry = {"type": "generic", "path": entry}
            rel = os.path.normpath(os.path.join(pkg, entry["path"]))
            full = os.path.join(root, rel)
            checked += 1
            if not os.path.isfile(full):
                issues.append("%s: registered in extra-files but does not exist" % rel)
                continue
            kind = entry.get("type", "generic")
            if kind == "json":
                found = check_json(full, entry["jsonpath"], expected)
            elif kind == "generic":
                found = check_generic(full, expected)
            else:
                found = ["%s: unsupported extra-file type '%s' (not checked)" % (rel, kind)]
            issues.extend(i.replace(full, rel) for i in found)
    return checked, issues


def main(argv=None):
    parser = argparse.ArgumentParser(description="Detect version drift across release-please extra-files.")
    parser.add_argument("--root", default=".", help="Repository root (default: .)")
    parser.add_argument("--config", default="release-please-config.json")
    parser.add_argument("--manifest", default=".release-please-manifest.json")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)

    try:
        checked, issues = run(args.root, args.config, args.manifest)
    except (ConfigError, ValueError, KeyError) as exc:
        print("check-versions: ERROR. %s" % exc, file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps({"tool": "check-versions", "checked": checked, "passed": not issues, "issues": issues}, indent=2))
    else:
        stream = sys.stderr if issues else sys.stdout
        for i in issues:
            print("  - %s" % i, file=stream)
        print("check-versions: %s. Checked %d file(s), %d issue(s)."
              % ("FAILED" if issues else "PASSED", checked, len(issues)), file=stream)
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
