import json
import os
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
])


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

    def test_no_third_party_requests(self):
        for ref in re.findall(r'<(?:script|link|img)\b[^>]*\s(?:src|href)="([^"]+)"', self.html):
            self.assertFalse(re.match(r"^(?:https?:)?//", ref), ref)


@unittest.skipUnless(NODE, "node is not installed")
class ParityTests(unittest.TestCase):
    """The browser engine must report exactly what the Python linter reports."""

    def corpus(self):
        files = {"<edge-cases>": EDGE_CASES}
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
            self.assertEqual(js[name], python_findings(text), name)


if __name__ == "__main__":
    unittest.main()
