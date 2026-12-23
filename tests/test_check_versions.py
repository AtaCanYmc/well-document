import json
import os
import tempfile
import unittest

from _load import load

cv = load("check-versions")


class ResolveJsonPathTests(unittest.TestCase):
    def test_paths(self):
        data = {"version": "1", "plugins": [{"version": "2"}], "meta": {"v-x": "3"}}
        self.assertEqual(cv.resolve_jsonpath(data, "$.version"), "1")
        self.assertEqual(cv.resolve_jsonpath(data, "$.plugins[0].version"), "2")
        self.assertEqual(cv.resolve_jsonpath(data, "$.meta['v-x']"), "3")
        self.assertIsNone(cv.resolve_jsonpath(data, "$.plugins[3].version"))

    def test_rejects_unsupported(self):
        with self.assertRaises(cv.ConfigError):
            cv.resolve_jsonpath({}, "$..version")


class RunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.write(".release-please-manifest.json", json.dumps({".": "2.0.0"}))
        self.write("release-please-config.json", json.dumps({"packages": {".": {"extra-files": [
            {"type": "json", "path": "package.json", "jsonpath": "$.version"},
            {"type": "generic", "path": "SKILL.md"},
        ]}}}))

    def write(self, name, body):
        with open(os.path.join(self.root, name), "w", encoding="utf-8") as fh:
            fh.write(body)

    def test_in_sync(self):
        self.write("package.json", '{"version": "2.0.0"}')
        self.write("SKILL.md", "---\nversion: 2.0.0 # x-release-please-version\n---\n")
        self.assertEqual(cv.run(self.root, "release-please-config.json", ".release-please-manifest.json"), (2, []))

    def test_drift_detected(self):
        self.write("package.json", '{"version": "1.0.0"}')
        self.write("SKILL.md", "version: 2.0.0\n")
        _, issues = cv.run(self.root, "release-please-config.json", ".release-please-manifest.json")
        self.assertEqual(len(issues), 2)
        self.assertIn("expected 2.0.0", issues[0])
        self.assertIn("no 'x-release-please-version' marker", issues[1])

    def test_inline_code_mention_is_not_a_marker(self):
        self.write("package.json", '{"version": "2.0.0"}')
        self.write("SKILL.md", "Add a `# x-release-please-version` comment.\nrev: v2.0.0  # x-release-please-version\n")
        _, issues = cv.run(self.root, "release-please-config.json", ".release-please-manifest.json")
        self.assertEqual(issues, [])

    def test_second_version_on_marker_line_reported(self):
        # Release Please replaces only the first match, so a second one would go stale.
        self.write("package.json", '{"version": "2.0.0"}')
        self.write("SKILL.md", '<a href="/tag/v2.0.0">v2.0.0</a> <!-- x-release-please-version -->\n')
        _, issues = cv.run(self.root, "release-please-config.json", ".release-please-manifest.json")
        self.assertEqual(len(issues), 1)
        self.assertIn("updates only the first", issues[0])

    def test_missing_file_reported(self):
        self.write("SKILL.md", "v 2.0.0 x-release-please-version\n")
        _, issues = cv.run(self.root, "release-please-config.json", ".release-please-manifest.json")
        self.assertEqual(issues, ["package.json: registered in extra-files but does not exist"])

    def test_missing_config_is_error(self):
        os.remove(os.path.join(self.root, "release-please-config.json"))
        with self.assertRaises(cv.ConfigError):
            cv.run(self.root, "release-please-config.json", ".release-please-manifest.json")


class RepositoryTests(unittest.TestCase):
    def test_this_repository_is_in_sync(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        _, issues = cv.run(root, "release-please-config.json", ".release-please-manifest.json")
        self.assertEqual(issues, [])


if __name__ == "__main__":
    unittest.main()
