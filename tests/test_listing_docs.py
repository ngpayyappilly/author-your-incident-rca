"""Tests for the documents the plugin directory listing links to.

The listing reads documentationUrl, supportUrl, privacyPolicyUrl and termsOfServiceUrl from
.claude-plugin/plugin.json. These tests keep those URLs pointing at real files, keep the documents
free of placeholders and personal contact details, keep their relative links working, and back the
privacy policy's central claim with a check of the shipped scripts.

Run:  python -m unittest discover -s tests -v
"""
import ast
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
BLOB = "https://github.com/ngpayyappilly/author-your-incident-rca/blob/main/"

FIELDS = {
    "documentationUrl": "docs/index.md",
    "supportUrl": "SUPPORT.md",
    "privacyPolicyUrl": "PRIVACY.md",
    "termsOfServiceUrl": "TERMS.md",
}
NETWORK_MODULES = {
    "socket", "ssl", "urllib", "urllib2", "urllib3", "http", "httplib", "ftplib", "smtplib", "poplib", "imaplib",
    "telnetlib", "xmlrpc", "socketserver", "requests", "httpx", "aiohttp", "websocket", "websockets",
}
PLACEHOLDER = re.compile(r"(\{\{|\}\}|\bTODO\b|\bTBD\b|\bFIXME\b|lorem ipsum|\[your |<your |example\.com|yourcompany)", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
LINK = re.compile(r"(?<!\!)\[[^\]]+\]\(([^)\s]+)\)")


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def slug(heading):
    """GitHub's heading anchor: lowercase, drop punctuation, spaces to hyphens."""
    text = re.sub(r"[^\w\s-]", "", heading.strip().lower())
    return re.sub(r"\s", "-", text)


def anchors(markdown):
    return {slug(m.group(1)) for m in re.finditer(r"^#{1,6}\s+(.+?)\s*$", markdown, re.M)}


class ManifestFields(unittest.TestCase):
    def test_four_fields_are_https_urls_to_files_in_this_repository(self):
        for key, rel in FIELDS.items():
            with self.subTest(field=key):
                url = MANIFEST[key]
                self.assertEqual(url, BLOB + rel)
                self.assertTrue((ROOT / rel).is_file(), f"{rel} does not exist")

    def test_urls_stay_in_sync_with_the_repository_field(self):
        repo = MANIFEST["repository"]
        for key in FIELDS:
            self.assertTrue(MANIFEST[key].startswith(repo + "/blob/main/"), key)

    def test_plugin_edition_manifest_and_readme_carry_them(self):
        edition = json.loads(read("plugins/author-your-incident-rca/.claude-plugin/plugin.json"))
        readme = read("plugins/author-your-incident-rca/README.md")
        for key in FIELDS:
            self.assertEqual(edition[key], MANIFEST[key], key)
            self.assertIn(MANIFEST[key], readme, key)


class DocumentHygiene(unittest.TestCase):
    def test_no_placeholders_or_personal_contact_details(self):
        for rel in FIELDS.values():
            with self.subTest(doc=rel):
                text = read(rel)
                self.assertIsNone(PLACEHOLDER.search(text), PLACEHOLDER.search(text))
                self.assertEqual(EMAIL.findall(text), [])

    def test_relative_links_and_anchors_resolve(self):
        for rel in FIELDS.values():
            base = (ROOT / rel).parent
            for target in LINK.findall(read(rel)):
                if re.match(r"^(https?:|mailto:|#)", target):
                    continue
                path, _, fragment = target.partition("#")
                with self.subTest(doc=rel, link=target):
                    resolved = (base / path).resolve()
                    self.assertTrue(resolved.exists(), f"{target} -> {resolved}")
                    if fragment and resolved.suffix == ".md":
                        self.assertIn(fragment, anchors(resolved.read_text(encoding="utf-8")))

    def test_in_page_anchors_resolve(self):
        text = read("docs/index.md")
        for fragment in re.findall(r"\]\(#([\w-]+)\)", text):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, anchors(text))

    def test_policies_carry_an_effective_date(self):
        for rel in ("PRIVACY.md", "TERMS.md"):
            self.assertRegex(read(rel), r"\*\*Effective:\*\* \d{4}-\d{2}-\d{2}", rel)

    def test_documents_link_to_each_other(self):
        self.assertIn("(SUPPORT.md)", read("TERMS.md"))
        self.assertIn("(PRIVACY.md)", read("TERMS.md"))
        self.assertIn("(LICENSE)", read("TERMS.md"))
        self.assertIn("(SUPPORT.md)", read("PRIVACY.md"))
        self.assertIn("(PRIVACY.md)", read("docs/index.md").replace("../PRIVACY.md", "(PRIVACY.md)"))


class PrivacyClaimsAreTrue(unittest.TestCase):
    """PRIVACY.md says the scripts make no network connections; hold the code to it."""

    SHIPPED = ["sre-rca-author/scripts/validate_rca.py", "scripts/build_skill.py"]

    def imports(self, rel):
        found = set()
        for node in ast.walk(ast.parse(read(rel))):
            if isinstance(node, ast.Import):
                found.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                found.add(node.module.split(".")[0])
        return found

    def test_validator_and_build_script_import_no_networking_modules(self):
        for rel in self.SHIPPED:
            with self.subTest(script=rel):
                self.assertEqual(self.imports(rel) & NETWORK_MODULES, set())

    def test_the_plugin_edition_ships_no_scripts(self):
        edition = ROOT / "plugins" / "author-your-incident-rca"
        self.assertEqual([p.name for p in edition.rglob("*.py")], [])

    def test_central_statements_are_present(self):
        privacy = read("PRIVACY.md")
        for phrase in ("does not run a service", "do not collect", "telemetry", "makes no network connections"):
            self.assertIn(phrase, privacy)
        terms = read("TERMS.md")
        for phrase in ("MIT License", "as is", "not provide legal", "RCA owner"):
            self.assertIn(phrase, terms)
        support = read("SUPPORT.md")
        for phrase in ("best effort", "Never post", "Issues"):
            self.assertIn(phrase, support)


class DocumentedOptionsExist(unittest.TestCase):
    def test_every_validator_option_in_the_user_guide_exists(self):
        guide = read("docs/index.md")
        helptext = subprocess.run(
            [sys.executable, str(ROOT / "sre-rca-author" / "scripts" / "validate_rca.py"), "--help"],
            capture_output=True, text=True).stdout
        documented = set(re.findall(r"(?<![\w-])(--[a-z][a-z-]+)", guide))
        self.assertTrue({"--tier", "--ttm-from", "--strict", "--evidence-dir", "--json"} <= documented)
        for flag in documented:
            with self.subTest(flag=flag):
                self.assertIn(flag, helptext)

    def test_documented_tier_names_match_the_validator(self):
        sys.path.insert(0, str(ROOT / "sre-rca-author" / "scripts"))
        import validate_rca

        guide = read("docs/index.md")
        for tier in (*validate_rca.TIERS, "auto"):
            self.assertIn(tier, guide)


if __name__ == "__main__":
    unittest.main()
