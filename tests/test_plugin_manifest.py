"""Tests for .claude-plugin/plugin.json.

The manifest makes this repository a valid Claude Code plugin that exposes the
sre-rca-author skill without restructuring the folder. The authoritative check is
`claude plugin validate .`; these tests catch the common breakages offline.

Run:  python -m unittest discover -s tests -v
"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import helpers as h  # noqa: E402
MANIFEST = ROOT / ".claude-plugin" / "plugin.json"


class PluginManifest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_name_is_kebab_case(self):
        self.assertRegex(self.data["name"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

    def test_fields_the_validator_warns_about_are_present(self):
        for key in ("version", "description", "author"):
            self.assertTrue(self.data.get(key), f"{key} missing from plugin.json")
        self.assertTrue(self.data["author"].get("name"), "author.name is required when author is set")

    def test_urls_parse(self):
        for key in ("homepage", "repository"):
            self.assertRegex(self.data[key], r"^https://github\.com/[\w.-]+/[\w.-]+$")

    def test_icon_path_is_inside_the_plugin_and_meets_the_standard(self):
        icon = self.data["icon"]
        self.assertTrue(icon.startswith("./"))
        self.assertNotIn("..", Path(icon).parts)
        path = (ROOT / icon).resolve()
        self.assertTrue(path.is_file(), f"{icon} does not exist")
        self.assertTrue(str(path).startswith(str(ROOT.resolve())))
        width, height, chunks = h.png_facts(path.read_bytes())
        self.assertEqual(width, height)
        self.assertTrue(512 <= width <= 2048)
        self.assertLess(path.stat().st_size, 2 * 1024 * 1024)
        self.assertTrue(set(chunks) <= h.PNG_CRITICAL_CHUNKS)

    def test_icon_has_an_editable_source(self):
        svg = (ROOT / "branding" / "icon.svg").read_text(encoding="utf-8")
        self.assertIn("<svg", svg)
        self.assertNotIn("<script", svg.lower())

    def test_license_matches_license_file(self):
        self.assertEqual(self.data["license"], "MIT")
        self.assertIn("MIT License", (ROOT / "LICENSE").read_text(encoding="utf-8")[:200])

    def test_skill_paths_are_relative_exist_and_hold_a_skill(self):
        skills = self.data["skills"]
        self.assertTrue(skills)
        for rel in skills:
            with self.subTest(path=rel):
                self.assertTrue(rel.startswith("./"), "component paths must start with ./")
                self.assertNotIn("..", Path(rel).parts, "paths must stay inside the plugin root")
                target = (ROOT / rel).resolve()
                self.assertTrue(target.is_dir(), f"{rel} is not a directory")
                self.assertTrue((target / "SKILL.md").is_file() or any(target.glob("*/SKILL.md")),
                                f"{rel} contains no SKILL.md")
                self.assertTrue(str(target).startswith(str(ROOT.resolve())))

    def test_declared_skill_matches_the_bundled_skill(self):
        self.assertIn("./sre-rca-author/", self.data["skills"])
        front = re.match(r"---\n(.*?)\n---\n", (ROOT / "sre-rca-author" / "SKILL.md").read_text(encoding="utf-8"), re.S)
        self.assertIn("name: sre-rca-author", front.group(1))

    def test_no_secrets_or_internal_hosts_in_manifest(self):
        text = MANIFEST.read_text(encoding="utf-8").lower()
        for needle in ("token", "password", "secret", "api_key", "@"):
            self.assertNotIn(needle, text)


if __name__ == "__main__":
    unittest.main()
