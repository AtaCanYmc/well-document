#!/usr/bin/env python3
"""
verify-anti-slop.py - Enforce Anti-AI-Slop Governance Gates

Detects marketing buzzwords, fabricated social proof, long dashes, and emoji
clutter in Markdown documentation. Zero external dependencies (Python 3.8+).

Severity model:
  error    Always fails the run (hard-banned buzzwords, long dashes, hype emojis).
  warning  Reported, fails the run only with --strict (soft filler words,
           unverified social proof, other pictographic emojis in body text).

Suppression (for docs that must quote banned terms):
  <!-- well-document-ignore-line -->        ignore the line it is on
  <!-- well-document-ignore-next-line -->   ignore the following line
  <!-- well-document-disable -->            ignore until the matching enable
  <!-- well-document-enable -->

Team configuration (optional, .well-document.json in the working directory
or --config PATH). Entries are literal phrases, matched case-insensitively:
  {
    "banned":      ["synergy"],    extra error-level phrases
    "discouraged": ["simply"],     extra warning-level phrases
    "allow":       ["robust"]      built-in matches to stop reporting
  }

Usage:
  verify-anti-slop.py [PATH ...] [--strict] [--config FILE] [--format text|github|json]

With no PATH, staged Markdown files are checked, falling back to README.md.
A PATH may be a file or a directory (scanned recursively for *.md).
"""

import argparse
import json
import os
import re
import subprocess
import sys

# Hard bans: the "No Fluff Adjectives" list from skills/well-document/SKILL.md.
ERROR_BUZZWORDS = [
    r"seamless(?:ly)?",
    r"effortless(?:ly)?",
    r"blazingly fast",
    r"lightning[- ]fast",
    r"cutting[- ]edge",
    r"bleeding[- ]edge",
    r"revolutionary",
    r"game[- ]chang(?:er|ing)",
    r"battle[- ]tested",
    r"comprehensive and robust",
    r"next[- ]generation",
    r"world[- ]class",
    r"best[- ]in[- ]class",
    r"supercharge[sd]?",
    r"unleash(?:es|ed)?",
]

# Soft filler: usually replaceable with a concrete mechanism.
WARNING_BUZZWORDS = [
    r"robust",
    r"comprehensive",
    r"ultimate",
    r"elegant(?:ly)?",
    r"powerful",
    r"leverag(?:e|es|ed|ing)",
    r"state[- ]of[- ]the[- ]art",
    r"enterprise[- ]grade",
    r"production[- ]ready",
    r"delightful",
]

# Unverifiable social proof and performance claims (SKILL.md rule 2).
SOCIAL_PROOF_PATTERNS = [
    r"trusted by (?:over |more than )?[\d,.]+[kKmM+]*",
    r"used by (?:over |more than )?[\d,.]+[kKmM+]* (?:developers|teams|companies|users)",
    r"\b99\.9+% uptime",
    r"\d+x (?:faster|productivity)",
    r"\+\d+% (?:productivity|performance|faster)",
]

HYPE_EMOJIS = ["\U0001F680", "\U0001F525", "\u2728", "\U0001F389", "\u26A1", "\U0001F4AF", "\U0001F929"]

# Pictographic ranges. Box-drawing (U+2500) and arrows (U+2190) are excluded.
PICTOGRAPH_RE = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000026FF\U00002700-\U000027BF]")

LONG_DASHES = ["\u2014", "\u2015"]

# Legacy line exclusions, kept for backward compatibility with v1.x documents
# that discuss the rules themselves. Prefer the ignore directives above.
LEGACY_EXCLUSIONS = [
    r"strips meaningless",
    r"zero buzzword",
    r"banned buzzwords",
    r"catalog of ai-slop",
    r"forbidden=",
    r"anti-patterns in ai-generated",
    r"the anti-pattern",
    r"forbidden_buzzwords",
    r"anti-ai-slop",
    r"pre-emit scorecard",
]

IGNORE_LINE = "well-document-ignore-line"
IGNORE_NEXT = "well-document-ignore-next-line"
DISABLE = "well-document-disable"
ENABLE = "well-document-enable"

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->")


def _compile(words):
    return [(w, re.compile(r"(?<![\w-])" + w + r"(?![\w-])", re.IGNORECASE)) for w in words]


ERROR_RES = _compile(ERROR_BUZZWORDS)
WARNING_RES = _compile(WARNING_BUZZWORDS)
SOCIAL_RES = [(p, re.compile(p, re.IGNORECASE)) for p in SOCIAL_PROOF_PATTERNS]

CONFIG_FILE = ".well-document.json"
CONFIG_KEYS = ("banned", "discouraged", "allow")


class ConfigError(Exception):
    pass


class Rules:
    """Active rule set: built-ins plus optional team configuration."""

    def __init__(self, banned=(), discouraged=(), allow=()):
        self.errors = ERROR_RES + _compile([re.escape(p) for p in banned])
        self.warnings = WARNING_RES + _compile([re.escape(p) for p in discouraged])
        self.allow = {a.lower() for a in allow}

    @classmethod
    def from_file(cls, path):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError) as exc:
            raise ConfigError("Cannot read %s: %s" % (path, exc))
        if not isinstance(data, dict):
            raise ConfigError("%s must contain a JSON object" % path)
        unknown = sorted(set(data) - set(CONFIG_KEYS) - {"$schema"})
        if unknown:
            raise ConfigError("%s: unknown key(s) %s. Allowed: %s" % (path, ", ".join(unknown), ", ".join(CONFIG_KEYS)))
        for key in CONFIG_KEYS:
            value = data.get(key, [])
            if not isinstance(value, list) or not all(isinstance(v, str) and v.strip() for v in value):
                raise ConfigError("%s: '%s' must be a list of non-empty strings" % (path, key))
        return cls(data.get("banned", []), data.get("discouraged", []), data.get("allow", []))


DEFAULT_RULES = Rules()


class Finding:
    __slots__ = ("path", "line", "col", "severity", "rule", "message")

    def __init__(self, path, line, col, severity, rule, message):
        self.path = path
        self.line = line
        self.col = col
        self.severity = severity
        self.rule = rule
        self.message = message

    def as_dict(self):
        return {k: getattr(self, k) for k in self.__slots__}


def _is_legacy_excluded(line):
    lower = line.lower()
    return any(re.search(p, lower) for p in LEGACY_EXCLUSIONS)


def scan_text(text, path="<string>", rules=None):
    """Return a list of Finding objects for the given Markdown text."""
    rules = rules or DEFAULT_RULES
    findings = []
    fence = None
    disabled = False
    skip_next = False

    for idx, raw in enumerate(text.splitlines(), start=1):
        m = FENCE_RE.match(raw)
        if fence is None and m:
            fence = m.group(1)[0] * 3
            continue
        if fence is not None:
            if raw.strip().startswith(fence):
                fence = None
            continue

        if DISABLE in raw and ENABLE not in raw:
            disabled = True
            continue
        if ENABLE in raw:
            disabled = False
            continue
        if disabled:
            continue
        if skip_next:
            skip_next = False
            continue
        if IGNORE_NEXT in raw:
            skip_next = True
            continue
        if IGNORE_LINE in raw or _is_legacy_excluded(raw):
            continue

        # Quoting a term as code is not using it.
        line = HTML_COMMENT_RE.sub("", INLINE_CODE_RE.sub("", raw))
        is_heading = line.lstrip().startswith("#")

        for word, rx in rules.errors:
            for hit in rx.finditer(line):
                if hit.group(0).lower() in rules.allow:
                    continue
                findings.append(Finding(path, idx, hit.start() + 1, "error", "buzzword",
                                        "Banned buzzword '%s'. State the mechanism instead." % hit.group(0)))
        for word, rx in rules.warnings:
            for hit in rx.finditer(line):
                if hit.group(0).lower() in rules.allow:
                    continue
                findings.append(Finding(path, idx, hit.start() + 1, "warning", "filler",
                                        "Filler word '%s'. Replace with a concrete, verifiable property." % hit.group(0)))
        for pat, rx in SOCIAL_RES:
            for hit in rx.finditer(line):
                findings.append(Finding(path, idx, hit.start() + 1, "warning", "social-proof",
                                        "Unverified claim '%s'. Link the benchmark or remove it." % hit.group(0)))
        for dash in LONG_DASHES:
            col = line.find(dash)
            if col != -1:
                findings.append(Finding(path, idx, col + 1, "error", "long-dash",
                                        "Long dash detected. Split into declarative sentences."))
        hype_cols = set()
        for emoji in HYPE_EMOJIS:
            col = line.find(emoji)
            if col != -1:
                hype_cols.add(col)
                findings.append(Finding(path, idx, col + 1, "error", "hype-emoji",
                                        "Hype emoji '%s' detected." % emoji))
        if not is_heading:
            for hit in PICTOGRAPH_RE.finditer(line):
                if hit.start() in hype_cols:
                    continue
                findings.append(Finding(path, idx, hit.start() + 1, "warning", "body-emoji",
                                        "Emoji '%s' in body text. Emojis are allowed only on top-level headings." % hit.group(0)))
                break

    return findings


def scan_file(path, rules=None):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return scan_text(fh.read(), path, rules)
    except (OSError, UnicodeDecodeError) as exc:
        return [Finding(path, 0, 0, "error", "io", "Unable to read file: %s" % exc)]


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
    return ["README.md"] if os.path.isfile("README.md") else []


def report(findings, files, fmt, strict):
    errors = [f for f in findings if f.severity == "error"]
    warnings = [f for f in findings if f.severity == "warning"]
    failed = bool(errors) or (strict and bool(warnings))

    if fmt == "json":
        print(json.dumps({
            "tool": "verify-anti-slop",
            "files": len(files),
            "errors": len(errors),
            "warnings": len(warnings),
            "passed": not failed,
            "findings": [f.as_dict() for f in findings],
        }, indent=2))
        return 1 if failed else 0

    if fmt == "github":
        for f in findings:
            level = "error" if f.severity == "error" or strict else "warning"
            print("::%s file=%s,line=%d,col=%d,title=anti-slop/%s::%s" % (level, f.path, f.line, f.col, f.rule, f.message))

    stream = sys.stderr if failed else sys.stdout
    if fmt == "text":
        for f in findings:
            print("  %s:%d:%d: %s [%s] %s" % (f.path, f.line, f.col, f.severity, f.rule, f.message), file=stream)
    status = "FAILED" if failed else "PASSED"
    print("verify-anti-slop: %s. Checked %d file(s): %d error(s), %d warning(s)."
          % (status, len(files), len(errors), len(warnings)), file=stream)
    return 1 if failed else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Anti-AI-slop linter for Markdown documentation.")
    parser.add_argument("paths", nargs="*", help="Markdown files or directories (default: staged files, then README.md)")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    parser.add_argument("--format", choices=("text", "github", "json"), default="text", help="Output format")
    parser.add_argument("--config", help="Team rules file (default: %s if present)" % CONFIG_FILE)
    args = parser.parse_args(argv)

    config_path = args.config or (CONFIG_FILE if os.path.isfile(CONFIG_FILE) else None)
    try:
        rules = Rules.from_file(config_path) if config_path else DEFAULT_RULES
    except ConfigError as exc:
        print("verify-anti-slop: ERROR. %s" % exc, file=sys.stderr)
        return 2

    files = expand_paths(args.paths) if args.paths else default_files()
    if not files:
        if args.format == "json":
            print(json.dumps({"tool": "verify-anti-slop", "files": 0, "passed": True, "findings": []}))
        else:
            print("verify-anti-slop: No files found to verify.")
        return 0

    findings = []
    for f in files:
        findings.extend(scan_file(f, rules))
    findings.sort(key=lambda f: (f.path, f.line, f.col))
    return report(findings, files, args.format, args.strict)


if __name__ == "__main__":
    sys.exit(main())
