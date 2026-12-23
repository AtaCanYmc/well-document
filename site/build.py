#!/usr/bin/env python3
"""
build.py - Assemble the GitHub Pages site.

Copies the static files in site/ to an output directory and writes rules.json,
exported from scripts/verify-anti-slop.py so the in-browser demo uses exactly
the same rule lists as the CLI linter. Standard library only.

Usage:
  python3 site/build.py [OUTPUT_DIR]     (default: _site)
"""

import importlib.util
import json
import os
import shutil
import sys

SITE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SITE_DIR)
STATIC_FILES = ("index.html", "styles.css", "app.js", "linter.js", "favicon.svg")
COPIED_ASSETS = {os.path.join("docs", "screenshots", "banner.svg"): "banner.svg"}
# Written into every build so a rebuild only ever deletes a previous build.
MARKER = ".well-document-site"


class UnsafeOutputError(Exception):
    """The output directory could be source code or user data."""


def _is_within(path, parent):
    return path == parent or path.startswith(parent.rstrip(os.sep) + os.sep)


def check_output_dir(out_dir):
    """Refuse any output directory whose deletion could destroy sources or data."""
    out = os.path.realpath(out_dir)
    root = os.path.realpath(ROOT)
    if _is_within(root, out):
        raise UnsafeOutputError("%s contains the repository. Choose a new directory such as _site." % out_dir)
    for name in os.listdir(root):
        src = os.path.join(root, name)
        if not os.path.isdir(src) or os.path.exists(os.path.join(src, MARKER)):
            continue
        if out == src and not os.listdir(src):
            continue  # An empty top-level directory such as a fresh _site/.
        if _is_within(out, src):
            raise UnsafeOutputError("%s is inside the source directory %s/." % (out_dir, name))
    if os.path.isdir(out) and os.listdir(out) and not os.path.exists(os.path.join(out, MARKER)):
        raise UnsafeOutputError("%s is not empty and is not a previous site build." % out_dir)
    return out


def load_linter():
    path = os.path.join(ROOT, "scripts", "verify-anti-slop.py")
    spec = importlib.util.spec_from_file_location("verify_anti_slop", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def export_rules():
    slop = load_linter()
    with open(os.path.join(ROOT, ".release-please-manifest.json"), encoding="utf-8") as fh:
        version = json.load(fh)["."]
    return {
        "version": version,
        "errors": slop.ERROR_BUZZWORDS,
        "warnings": slop.WARNING_BUZZWORDS,
        "social": slop.SOCIAL_PROOF_PATTERNS,
        "hype_emojis": slop.HYPE_EMOJIS,
        "long_dashes": slop.LONG_DASHES,
        "legacy_exclusions": slop.LEGACY_EXCLUSIONS,
        "pictograph": slop.PICTOGRAPH_RE.pattern,
    }


def build(out_dir):
    out_dir = check_output_dir(out_dir)
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir)
    open(os.path.join(out_dir, MARKER), "w").close()
    for name in STATIC_FILES:
        shutil.copy2(os.path.join(SITE_DIR, name), os.path.join(out_dir, name))
    for src, dest in COPIED_ASSETS.items():
        shutil.copy2(os.path.join(ROOT, src), os.path.join(out_dir, dest))
    rules = export_rules()
    with open(os.path.join(out_dir, "rules.json"), "w", encoding="utf-8") as fh:
        json.dump(rules, fh, ensure_ascii=True, indent=1)
    return rules


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    out_dir = os.path.abspath(argv[0] if argv else os.path.join(ROOT, "_site"))
    try:
        rules = build(out_dir)
    except UnsafeOutputError as exc:
        print("build-site: refusing to build: %s" % exc, file=sys.stderr)
        return 2
    print("build-site: wrote %s (rules for v%s: %d errors, %d warnings)"
          % (out_dir, rules["version"], len(rules["errors"]), len(rules["warnings"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
