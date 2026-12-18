import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

from _load import load

slop = load("verify-anti-slop")


def rules(text):
    return [(f.line, f.severity, f.rule) for f in slop.scan_text(text)]


class ScanTextTests(unittest.TestCase):
    def test_clean_text_passes(self):
        self.assertEqual(rules("Parses TOML into typed structs.\n"), [])

    def test_hard_buzzword_is_error(self):
        self.assertIn((1, "error", "buzzword"), rules("A seamless setup.\n"))
        self.assertIn((1, "error", "buzzword"), rules("Battle-tested in prod.\n"))

    def test_soft_word_is_warning(self):
        self.assertEqual(rules("A robust parser.\n"), [(1, "warning", "filler")])

    def test_word_boundaries(self):
        # "seamlessness" and "robustness" are different words; "cutting-edges" too.
        self.assertEqual(rules("robustness of seamlessness\n"), [])

    def test_long_dash(self):
        self.assertEqual(rules("one \u2014 two\n"), [(1, "error", "long-dash")])

    def test_hype_emoji_reported_once(self):
        found = rules("Fast \U0001F680 tool\n")
        self.assertEqual(found, [(1, "error", "hype-emoji")])

    def test_body_emoji_warning_but_heading_allowed(self):
        self.assertEqual(rules("# \U0001F4E6 Install\n"), [])
        self.assertEqual(rules("Ship the \U0001F4E6 box\n"), [(1, "warning", "body-emoji")])

    def test_box_drawing_and_arrows_not_emoji(self):
        self.assertEqual(rules("\u251c\u2500\u2500 src/  \u2192 entry\n"), [])

    def test_social_proof(self):
        self.assertIn((1, "warning", "social-proof"), rules("Trusted by 10,000 developers.\n"))

    def test_code_is_ignored(self):
        text = "```\nseamless \u2014 \U0001F680\n```\n~~~\nrevolutionary\n~~~\nUse `seamless` flag.\n"
        self.assertEqual(rules(text), [])

    def test_ignore_directives(self):
        text = (
            "seamless <!-- well-document-ignore-line -->\n"
            "<!-- well-document-ignore-next-line -->\n"
            "revolutionary\n"
            "<!-- well-document-disable -->\n"
            "effortless\n"
            "<!-- well-document-enable -->\n"
            "cutting-edge\n"
        )
        self.assertEqual(rules(text), [(7, "error", "buzzword")])

    def test_legacy_exclusion_kept(self):
        self.assertEqual(rules("Zero Buzzword Policy: no seamless.\n"), [])


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def write(self, name, body):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(body)
        return path

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = slop.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_warning_only_passes_unless_strict(self):
        path = self.write("a.md", "A robust parser.\n")
        self.assertEqual(self.run_main(path)[0], 0)
        self.assertEqual(self.run_main(path, "--strict")[0], 1)

    def test_error_fails(self):
        path = self.write("a.md", "Seamless.\n")
        self.assertEqual(self.run_main(path)[0], 1)

    def test_directory_and_json(self):
        self.write("a.md", "Seamless.\n")
        self.write("b.txt", "Seamless.\n")
        code, out, _ = self.run_main(self.tmp.name, "--format", "json")
        data = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual(data["files"], 1)
        self.assertEqual(data["errors"], 1)

    def test_github_annotations(self):
        path = self.write("a.md", "ok\nSeamless.\n")
        _, out, _ = self.run_main(path, "--format", "github")
        self.assertIn("::error file=%s,line=2," % path, out)


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def config(self, data):
        path = os.path.join(self.tmp.name, "cfg.json")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(data if isinstance(data, str) else json.dumps(data))
        return path

    def test_banned_discouraged_allow(self):
        rules = slop.Rules.from_file(self.config({
            "banned": ["synergy", "c++ magic"], "discouraged": ["simply"], "allow": ["robust"]}))
        found = [(f.severity, f.rule) for f in slop.scan_text("Synergy. Simply robust c++ magic.\n", rules=rules)]
        self.assertEqual(sorted(found), [("error", "buzzword"), ("error", "buzzword"), ("warning", "filler")])

    def test_invalid_config_exit_2(self):
        bad = self.config({"banend": ["x"]})
        md = os.path.join(self.tmp.name, "a.md")
        with open(md, "w") as fh:
            fh.write("ok\n")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = slop.main([md, "--config", bad])
        self.assertEqual(code, 2)
        self.assertIn("unknown key(s) banend", err.getvalue())

    def test_malformed_json(self):
        with self.assertRaises(slop.ConfigError):
            slop.Rules.from_file(self.config("{not json"))


if __name__ == "__main__":
    unittest.main()
