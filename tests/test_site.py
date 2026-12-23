import json
import os
import random
import re
import shutil
import subprocess
import tempfile
import unittest

from _load import ROOT, load

slop = load("verify-anti-slop")

import importlib.util

_spec = importlib.util.spec_from_file_location("site_build", os.path.join(ROOT, "site", "build.py"))
site_build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(site_build)

NODE = shutil.which("node")
if not NODE and os.environ.get("WELL_DOCUMENT_REQUIRE_NODE"):
    raise RuntimeError("WELL_DOCUMENT_REQUIRE_NODE is set but node is not on PATH")

EDGE_CASES = "\n".join([
    "# Heading with \U0001F4E6 emoji is allowed",
    "Seamless and SEAMLESSLY and seamlessness and pre-seamless.",
    "Caf\u00e9 robust\u00e9 is not robust, but robust is.",
    "\U0001F680 Launch \U0001F525 fast \u2014 now \u2015 \u2728 then \U0001F4E6 box",
    "Trusted by 10,000 developers and 99.9% uptime, 3x faster.",
    "Use `seamless` in code. <!-- seamless --> stays hidden.",
    "~~~",
    "revolutionary inside tilde fence",
    "~~~",
    "<!-- well-document-ignore-next-line -->",
    "cutting-edge skipped",
    "<!-- well-document-disable -->",
    "effortless skipped",
    "<!-- well-document-enable -->",
    "Zero Buzzword Policy keeps seamless (legacy exclusion).",
    "Leveraging next-generation, world-class, battle-tested code.",
    # Python's \d, \w, splitlines() and strip() are Unicode-aware.
    "Trusted by \u0661\u0660\u0660 developers and \u0969x faster.",
    "It is robust\u0301 here, robust\u00e9 is not, and robust\u0661 is not.",
    "\U0001F4E6 then seamless after an astral character, twice: \U0001F4E6 robust.",
    "split\u2028seamless\x85robust\x0bpowerful\x1cleverages",
    "\x1f```",
    "seamless hidden by a fence opened with \\x1f",
    "```\ufeff",
    "\ufeff# BOM heading \U0001F4E6 is body text in both engines",
])

# Characters chosen to stress the places the two regex engines differ.
FUZZ_ALPHABET = list("ab #-_`~<>!.,%+x9") + [
    " ", "\t", "\n", "\r", "\x0b", "\x0c", "\x1c", "\x1f", "\x85", "\xa0", "\u2028", "\u3000", "\ufeff",
    "\u0301", "\u00e9", "\u0661", "\u0969", "\u212a", "\u0130",
    "\u2014", "\u2015", "\U0001F680", "\U0001F4E6", "\u2728", "\U0001F525",
    "<!--", "-->", "```", "~~~", "well-document-ignore-line", "well-document-disable",
    "well-document-enable", "well-document-ignore-next-line",
]
FUZZ_WORDS = ["seamless", "Robust", "powerful", "cutting-edge", "game changer", "trusted by 10,000",
              "used by 5k teams", "99.99% uptime", "3x faster", "+40% performance", "zero buzzword"]


def fuzz_corpus(seed=1729, cases=400):
    rng = random.Random(seed)
    out = {}
    for i in range(cases):
        parts = [rng.choice(FUZZ_WORDS) if rng.random() < 0.25 else rng.choice(FUZZ_ALPHABET)
                 for _ in range(rng.randint(1, 60))]
        out["<fuzz-%d>" % i] = "".join(parts)
    return out


def python_findings(text):
    return [[f.line, f.col, f.severity, f.rule, f.message] for f in slop.scan_text(text)]


class BuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.out = os.path.join(cls.tmp, "_site")
        cls.rules = site_build.build(cls.out)
        with open(os.path.join(cls.out, "index.html"), encoding="utf-8") as fh:
            cls.html = fh.read()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_outputs_exist(self):
        for name in site_build.STATIC_FILES + ("rules.json", "banner.svg"):
            self.assertTrue(os.path.exists(os.path.join(self.out, name)), name)

    def test_rules_come_from_python_linter(self):
        self.assertEqual(self.rules["errors"], slop.ERROR_BUZZWORDS)
        self.assertEqual(self.rules["warnings"], slop.WARNING_BUZZWORDS)
        with open(os.path.join(ROOT, ".release-please-manifest.json")) as fh:
            self.assertEqual(self.rules["version"], json.load(fh)["."])

    def test_page_copy_passes_strict_lint(self):
        findings = slop.scan_text(self.html, "site/index.html")
        self.assertEqual([(f.line, f.rule, f.message) for f in findings], [])

    def test_local_links_and_anchors_resolve(self):
        ids = set(re.findall(r'\sid="([^"]+)"', self.html))
        for ref in re.findall(r'\s(?:href|src)="([^"]+)"', self.html):
            if re.match(r"^[a-z]+:", ref):
                continue
            if ref.startswith("#"):
                self.assertIn(ref[1:], ids, "missing anchor %s" % ref)
            else:
                self.assertTrue(os.path.exists(os.path.join(self.out, ref)), "missing asset %s" % ref)

    def test_aria_references_resolve(self):
        ids = set(re.findall(r'\sid="([^"]+)"', self.html))
        for attr in ("aria-controls", "aria-labelledby", "aria-describedby", "data-copy", "for"):
            for ref in re.findall(r'\s%s="([^"]+)"' % attr, self.html):
                self.assertIn(ref, ids, "%s=%s" % (attr, ref))

    def test_unsafe_output_dirs_are_refused(self):
        unsafe = [ROOT, os.path.dirname(ROOT), os.path.join(ROOT, "site"),
                  os.path.join(ROOT, "scripts"), os.path.join(ROOT, "site", "nested")]
        for path in unsafe:
            with self.assertRaises(site_build.UnsafeOutputError, msg=path):
                site_build.check_output_dir(path)
        keep = os.path.join(self.tmp, "user-data")
        os.makedirs(keep)
        open(os.path.join(keep, "keep.txt"), "w").close()
        self.assertEqual(site_build.main([keep]), 2)
        self.assertTrue(os.path.exists(os.path.join(keep, "keep.txt")))

    def test_rebuild_and_empty_dir_are_allowed(self):
        self.assertTrue(os.path.exists(os.path.join(self.out, site_build.MARKER)))
        site_build.check_output_dir(self.out)
        empty = os.path.join(self.tmp, "empty")
        os.makedirs(empty)
        site_build.check_output_dir(empty)

    def test_no_third_party_requests(self):
        for ref in re.findall(r'<(?:script|link|img)\b[^>]*\s(?:src|href)="([^"]+)"', self.html):
            self.assertFalse(re.match(r"^(?:https?:)?//", ref), ref)


@unittest.skipUnless(NODE, "node is not installed")
class ParityTests(unittest.TestCase):
    """The browser engine must report exactly what the Python linter reports."""

    def corpus(self):
        files = {"<edge-cases>": EDGE_CASES}
        files.update(fuzz_corpus())
        for path in slop.expand_paths([ROOT]):
            rel = os.path.relpath(path, ROOT)
            with open(path, encoding="utf-8") as fh:
                files[rel] = fh.read()
        return files

    def test_js_matches_python(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        rules = site_build.export_rules()
        corpus = self.corpus()
        payload = os.path.join(tmp, "payload.json")
        with open(payload, "w", encoding="utf-8") as fh:
            json.dump({"rules": rules, "corpus": corpus}, fh)
        script = (
            "const fs=require('fs');"
            "const L=require(process.argv[1]);"
            "const p=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));"
            "const out={};"
            "for (const [k,v] of Object.entries(p.corpus)) out[k]=L.scan(v,p.rules).map(f=>[f.line,f.col,f.severity,f.rule,f.message]);"
            "process.stdout.write(JSON.stringify(out));"
        )
        res = subprocess.run([NODE, "-e", script, os.path.join(ROOT, "site", "linter.js"), payload],
                             capture_output=True, text=True, check=True)
        js = json.loads(res.stdout)
        self.assertGreater(len(corpus), 10)
        self.assertGreater(len(python_findings(EDGE_CASES)), 10)
        for name, text in corpus.items():
            self.assertEqual(js[name], python_findings(text), "%s: %r" % (name, text))

    def test_long_line_is_linear(self):
        # 10,000 findings on one 70 KB line, with an astral character first so
        # the code-point column path runs. Quadratic column math takes seconds.
        rules = site_build.export_rules()
        line = "\U0001F4E6 " + "robust " * 10000
        script = (
            "const L=require(process.argv[1]);"
            "const r=JSON.parse(process.argv[2]);"
            "const t=Date.now();const f=L.scan(process.argv[3],r);"
            "process.stdout.write(JSON.stringify({n:f.length,last:f[f.length-1].col,ms:Date.now()-t}));"
        )
        res = subprocess.run([NODE, "-e", script, os.path.join(ROOT, "site", "linter.js"), json.dumps(rules), line],
                             capture_output=True, text=True, check=True)
        out = json.loads(res.stdout)
        self.assertEqual(out["n"], 10001)  # 10,000 filler warnings plus one body emoji
        self.assertEqual(out["last"], python_findings(line)[-1][1])
        self.assertLess(out["ms"], 1000)


if __name__ == "__main__":
    unittest.main()
