import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

from _load import load

grounding = load("verify-grounding")


class SlugTests(unittest.TestCase):
    def test_github_slugs(self):
        cases = {
            "Option 2: One-Line POSIX Installer (macOS & Linux)": "option-2-one-line-posix-installer-macos--linux",
            "Quick Start & Usage Scenarios": "quick-start--usage-scenarios",
            "`init` command": "init-command",
            "[Link](x.md) title": "link-title",
            "Kurulum ve Yükleme": "kurulum-ve-yükleme",
        }
        for heading, slug in cases.items():
            self.assertEqual(grounding.github_slug(heading), slug, heading)

    def test_duplicate_headings_get_suffix(self):
        anchors = grounding.collect_anchors("# Usage\n## Usage\nSetext\n======\n")
        self.assertEqual(anchors, {"usage", "usage-1", "setext"})

    def test_headings_in_code_ignored(self):
        self.assertEqual(grounding.collect_anchors("```\n# not\n```\n"), set())

    def test_html_anchor(self):
        self.assertIn("custom", grounding.collect_anchors('<a id="custom"></a>\n'))


class CheckFileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        os.makedirs(os.path.join(self.tmp.name, "docs"))
        self.write("docs/guide.md", "# Guide\n## Setup Steps\n")
        self.write("img.svg", "<svg/>")

    def write(self, name, body):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body)
        return path

    def rules(self, body, **kw):
        path = self.write("README.md", body)
        return [(f.line, f.rule) for f in grounding.check_file(path, **kw)]

    def test_valid_links(self):
        body = (
            "# Top\n"
            "[a](docs/guide.md) [b](docs/guide.md#setup-steps) [c](#top)\n"
            "![i](img.svg) <img src=\"img.svg\"> [ext](https://x.invalid/nope)\n"
            "[ref]: docs/guide.md\n"
            "[sp](<docs/guide.md>) [t](docs/guide.md \"title\")\n"
        )
        self.assertEqual(self.rules(body), [])

    def test_broken_file_and_anchor(self):
        body = "# Top\n\n[a](missing.md)\n[b](docs/guide.md#nope)\n[c](#gone)\n"
        self.assertEqual(self.rules(body), [(3, "broken-link"), (4, "broken-anchor"), (5, "broken-anchor")])

    def test_no_anchors_flag(self):
        self.assertEqual(self.rules("[c](#gone)\n", check_anchors=False), [])

    def test_links_in_code_ignored(self):
        self.assertEqual(self.rules("```\n[a](missing.md)\n```\n`[b](missing.md)`\n"), [])

    def test_html_attr_broken(self):
        self.assertEqual(self.rules('<img src="nope.png">\n'), [(1, "broken-link")])

    def test_json_output(self):
        path = self.write("README.md", "[a](missing.md)\n")
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            code = grounding.main([path, "--format", "json"])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out.getvalue())["findings"][0]["rule"], "broken-link")


if __name__ == "__main__":
    unittest.main()
