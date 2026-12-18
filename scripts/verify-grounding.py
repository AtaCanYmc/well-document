#!/usr/bin/env python3
"""
verify-grounding.py - Verify Codebase Grounding & Markdown Link Integrity

Checks that relative links in Markdown files resolve to real files on disk and
that heading anchors (#section, other.md#section) exist in their target file.
Zero external dependencies (Python 3.8+).

Checked link forms:
  [text](path)  ![alt](path)  [text](path#anchor)  [text](#anchor)
  [ref]: path   <img src="path">  <a href="path">

Usage:
  verify-grounding.py [PATH ...] [--no-anchors] [--format text|github|json]

With no PATH, staged Markdown files are checked, falling back to every
Markdown file in the working tree. A PATH may be a file or a directory.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from urllib.parse import unquote

EXTERNAL_RE = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)")
INLINE_LINK_RE = re.compile(r"\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+[\"'(][^)]*)?\)")
REF_DEF_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)", re.MULTILINE)
HTML_ATTR_RE = re.compile(r"<(?:a|img|source)\b[^>]*?\s(?:href|src)\s*=\s*[\"']([^\"']+)[\"']", re.IGNORECASE)
HTML_ANCHOR_RE = re.compile(r"<[a-z][^>]*\s(?:id|name)\s*=\s*[\"']([^\"']+)[\"']", re.IGNORECASE)
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
SETEXT_RE = re.compile(r"^\s{0,3}(=+|-+)\s*$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")


def mask_code(text):
    """Blank out fenced blocks, inline code and HTML comments, keeping line numbers."""
    out = []
    fence = None
    for line in text.split("\n"):
        m = FENCE_RE.match(line)
        if fence is None and m:
            fence = m.group(1)[0] * 3
            out.append("")
            continue
        if fence is not None:
            if line.strip().startswith(fence):
                fence = None
            out.append("")
            continue
        out.append(line)
    masked = "\n".join(out)
    masked = re.sub(r"`[^`\n]*`", lambda m: " " * len(m.group(0)), masked)
    masked = re.sub(r"<!--[\s\S]*?-->", lambda m: re.sub(r"[^\n]", " ", m.group(0)), masked)
    return masked


def github_slug(heading):
    """Approximate GitHub's heading anchor algorithm."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)  # links -> text
    text = re.sub(r"<[^>]+>", "", text)                       # inline HTML
    text = text.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def collect_anchors(text):
    anchors = set()
    counts = {}
    lines = mask_code(text).split("\n")
    for i, line in enumerate(lines):
        title = None
        m = HEADING_RE.match(line)
        if m:
            title = m.group(2)
        elif i > 0 and SETEXT_RE.match(line) and lines[i - 1].strip() and not lines[i - 1].lstrip().startswith(("-", "*", "|")):
            title = lines[i - 1].strip()
        if title is not None:
            slug = github_slug(title)
            n = counts.get(slug, 0)
            anchors.add(slug if n == 0 else "%s-%d" % (slug, n))
            counts[slug] = n + 1
        for a in HTML_ANCHOR_RE.findall(line):
            anchors.add(a)
    return anchors


def extract_links(text):
    """Yield (line_number, raw_target) for every local link candidate."""
    masked = mask_code(text)
    starts = [0]
    for m in re.finditer("\n", masked):
        starts.append(m.end())

    def line_of(pos):
        lo, hi = 0, len(starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if starts[mid] <= pos:
                lo = mid
            else:
                hi = mid - 1
        return lo + 1

    for rx in (INLINE_LINK_RE, REF_DEF_RE, HTML_ATTR_RE):
        for m in rx.finditer(masked):
            target = m.group(1).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            if target and not EXTERNAL_RE.match(target):
                yield line_of(m.start(1)), target


class Finding:
    __slots__ = ("path", "line", "rule", "message")

    def __init__(self, path, line, rule, message):
        self.path, self.line, self.rule, self.message = path, line, rule, message

    def as_dict(self):
        return {k: getattr(self, k) for k in self.__slots__}


_anchor_cache = {}


def anchors_for(path):
    key = os.path.abspath(path)
    if key not in _anchor_cache:
        try:
            with open(path, "r", encoding="utf-8") as fh:
                _anchor_cache[key] = collect_anchors(fh.read())
        except (OSError, UnicodeDecodeError):
            _anchor_cache[key] = set()
    return _anchor_cache[key]


def check_file(path, check_anchors=True):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        return [Finding(path, 0, "io", "Unable to read file: %s" % exc)]

    findings = []
    base = os.path.dirname(os.path.abspath(path))
    for line, raw in extract_links(text):
        target, _, fragment = raw.partition("#")
        target = unquote(target.split("?")[0].strip())
        fragment = unquote(fragment)

        if target:
            resolved = os.path.normpath(os.path.join(base, target))
            if not os.path.exists(resolved):
                findings.append(Finding(path, line, "broken-link", "Broken link '%s' (no such file: %s)" % (raw, os.path.relpath(resolved))))
                continue
        else:
            resolved = os.path.abspath(path)

        if check_anchors and fragment and resolved.endswith(".md") and os.path.isfile(resolved):
            if fragment.lower() not in {a.lower() for a in anchors_for(resolved)}:
                findings.append(Finding(path, line, "broken-anchor",
                                        "Anchor '#%s' not found in %s" % (fragment, os.path.relpath(resolved))))
    return findings


def expand_paths(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in ("node_modules", "vendor"))
                out.extend(os.path.normpath(os.path.join(root, f)) for f in sorted(files) if f.endswith(".md"))
        elif p.endswith(".md") and os.path.isfile(p):
            out.append(p)
    return out


def default_files():
    try:
        cmd = ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"]
        staged = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).splitlines()
        md_staged = [f for f in staged if f.endswith(".md") and os.path.isfile(f)]
        if md_staged:
            return md_staged
    except (subprocess.SubprocessError, OSError):
        pass
    return expand_paths(["."])


def main(argv=None):
    parser = argparse.ArgumentParser(description="Markdown link and anchor grounding validator.")
    parser.add_argument("paths", nargs="*", help="Markdown files or directories (default: staged files, then all)")
    parser.add_argument("--no-anchors", action="store_true", help="Skip heading anchor validation")
    parser.add_argument("--format", choices=("text", "github", "json"), default="text", help="Output format")
    args = parser.parse_args(argv)

    files = expand_paths(args.paths) if args.paths else default_files()
    findings = []
    for f in files:
        findings.extend(check_file(f, check_anchors=not args.no_anchors))
    failed = bool(findings)

    if args.format == "json":
        print(json.dumps({"tool": "verify-grounding", "files": len(files), "passed": not failed,
                          "findings": [f.as_dict() for f in findings]}, indent=2))
        return 1 if failed else 0

    if not files:
        print("verify-grounding: No markdown files found to verify.")
        return 0

    if args.format == "github":
        for f in findings:
            print("::error file=%s,line=%d,title=grounding/%s::%s" % (f.path, f.line, f.rule, f.message))

    stream = sys.stderr if failed else sys.stdout
    if args.format == "text":
        for f in findings:
            print("  %s:%d: [%s] %s" % (f.path, f.line, f.rule, f.message), file=stream)
    print("verify-grounding: %s. Checked %d markdown file(s), %d issue(s)."
          % ("FAILED" if failed else "PASSED", len(files), len(findings)), file=stream)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
