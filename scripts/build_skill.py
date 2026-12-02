#!/usr/bin/env python3
"""Build the distributable forms of the sre-rca-author skill, deterministically.

Two outputs are generated from the sre-rca-author/ folder and committed:

  sre-rca-author.skill                     full skill bundle (includes the validator script)
  plugins/author-your-incident-rca/        plugin-directory edition: text only, no scripts,
                                           no organisation-specific stack.md

Usage:
    python scripts/build_skill.py            # lint SKILL.md, then (re)write both outputs
    python scripts/build_skill.py --check    # lint, then fail (exit 1) if either is stale
    python scripts/build_skill.py --lint     # lint SKILL.md front matter only

Output is byte-reproducible. Exit codes: 0 ok, 1 lint failure or stale output,
2 usage/IO error. Standard library only.
"""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL_NAME = "sre-rca-author"
SOURCE_DIR = REPO / SKILL_NAME
BUNDLE = REPO / f"{SKILL_NAME}.skill"

FIXED_DATE_TIME = (2020, 1, 1, 0, 0, 0)
EXCLUDE_DIRS = {"__pycache__", "evidence", "service-profiles", ".git", ".pytest_cache"}
EXCLUDE_NAMES = {".DS_Store", "Thumbs.db"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo"}
DESCRIPTION_MAX = 1024

# Plugin-directory edition. The directory accepts scripts and other restricted files only from
# Verified organizations, and it scans just the folder submitted as the plugin path, so the
# edition is a separate text-only folder generated from the skill.
PLUGIN_NAME = "author-your-incident-rca"
PLUGIN_DIR = REPO / "plugins" / PLUGIN_NAME
ROOT_MANIFEST = REPO / ".claude-plugin" / "plugin.json"
LICENSE_FILE = REPO / "LICENSE"
ICON_FILE = REPO / ".claude-plugin" / "icon.png"
EDITION_SKILL_PREFIX = f"skills/{SKILL_NAME}"
EDITION_EXCLUDE_DIRS = {"scripts"}
EDITION_EXCLUDE_FILES = {"assets/stack.md"}
EDITION_EXCLUDE_SUFFIXES = {".py"}
EDITION_DESCRIPTION = (
    "Drafts evidence-grounded, blameless, Google SRE-style RCA and postmortem documents, "
    "and checks them against a manual validation checklist."
)


class EditionError(Exception):
    """The skill text no longer matches what the edition transform expects."""


def lint_front_matter(source_dir):
    """Return a list of problems with <source_dir>/SKILL.md front matter (empty = ok)."""
    skill_md = source_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"{skill_md} not found"]
    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return ["SKILL.md must start with a '---' delimited front matter block"]
    fields = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if kv:
            fields[kv.group(1)] = kv.group(2).strip()
    problems = []
    name = fields.get("name", "")
    if not name:
        problems.append("front matter is missing 'name'")
    elif name != source_dir.name:
        problems.append(f"front matter name '{name}' must match the folder name '{source_dir.name}'")
    elif not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        problems.append(f"name '{name}' must be lowercase letters, digits and hyphens")
    desc = fields.get("description", "")
    if not desc:
        problems.append("front matter is missing 'description'")
    elif len(desc) > DESCRIPTION_MAX:
        problems.append(f"description is {len(desc)} characters; the limit is {DESCRIPTION_MAX}")
    return problems


def collect_files(source_dir):
    """Sorted list of (archive_name, path) for every bundled file."""
    files = []
    for path in source_dir.rglob("*"):
        rel = path.relative_to(source_dir)
        if not path.is_file() or path.is_symlink():
            continue
        if set(rel.parts[:-1]) & EXCLUDE_DIRS:
            continue
        if path.name in EXCLUDE_NAMES or path.suffix in EXCLUDE_SUFFIXES:
            continue
        files.append((f"{source_dir.name}/{rel.as_posix()}", path))
    return sorted(files)


def build_bytes(source_dir):
    """Return the bundle as bytes (reproducible)."""
    import io

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for arcname, path in collect_files(source_dir):
            info = zipfile.ZipInfo(arcname, FIXED_DATE_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            info.create_system = 3  # unix, so external_attr is honoured everywhere
            zf.writestr(info, path.read_bytes())
    return buf.getvalue()


def describe_drift(bundle_path, source_dir):
    """Human-readable differences between a committed bundle and the folder."""
    if not bundle_path.is_file():
        return [f"{bundle_path.name} does not exist"]
    expected = {name: path.read_bytes() for name, path in collect_files(source_dir)}
    with zipfile.ZipFile(bundle_path) as zf:
        actual = {n: zf.read(n) for n in zf.namelist() if not n.endswith("/")}
    lines = []
    for n in sorted(expected.keys() - actual.keys()):
        lines.append(f"missing from bundle: {n}")
    for n in sorted(actual.keys() - expected.keys()):
        lines.append(f"stale entry in bundle: {n}")
    for n in sorted(expected.keys() & actual.keys()):
        if expected[n] != actual[n]:
            lines.append(f"content differs: {n}")
    return lines


def _replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise EditionError(f"edition transform '{label}': expected its target exactly once in SKILL.md, found {count}")
    return text.replace(old, new, 1)


EDITION_NOTE = (
    "> **Directory edition.** This edition of the skill ships as text only, so it does not include "
    "`scripts/validate_rca.py` or the organisation-specific `assets/stack.md`. Wherever the instructions "
    "say to run the validator, check the draft by hand with `references/manual-validation-checklist.md` "
    "instead. The full version, with the validator and its tests, is in the project repository linked from "
    "the plugin README; do not download or run code from there unless the user asks you to.\n\n"
)

MANUAL_PHASE_7 = (
    "This edition does not include the validator script, so check the draft by hand against "
    "`references/manual-validation-checklist.md`. It covers the same checks: required sections, metadata and "
    "anchor timestamps, timeline order, evidence coverage and dangling citations, root-cause and trigger "
    "statements, blameless language, action-item completeness, factor-to-action coverage, and unresolved "
    "placeholders. Say in the handoff that the draft was checked by hand, not by the script.\n\n"
)


def transform_skill_md(text):
    """SKILL.md for the plugin-directory edition. Every substitution must match exactly once."""
    text = _replace_once(text, "# SRE RCA Author\n\n", "# SRE RCA Author\n\n" + EDITION_NOTE, "edition note")
    text = _replace_once(
        text,
        "Deterministic checks live in `scripts/validate_rca.py` rather than in prose instructions, "
        "because instructions drift and scripts do not.",
        "In the full repository, deterministic checks live in a validator script rather than in prose "
        "instructions, because instructions drift and scripts do not. This edition replaces the script with "
        "`references/manual-validation-checklist.md`.",
        "design note",
    )
    start = text.index("```bash\npython scripts/validate_rca.py") if "```bash\npython scripts/validate_rca.py" in text else -1
    end_marker = "say the draft was checked by hand, not by the script.\n\n"
    end = text.find(end_marker)
    if start < 0 or end < 0 or end < start or text.count("```bash\npython scripts/validate_rca.py") != 1:
        raise EditionError("edition transform 'phase 7': validator block not found exactly once in SKILL.md")
    text = text[:start] + MANUAL_PHASE_7 + text[end + len(end_marker):]
    text = _replace_once(
        text,
        "Fix errors and re-run, at most three loops. If errors remain, ship the draft with the residual errors "
        "listed at the top of the handoff rather than papering over them. Warnings do not block, but read each "
        "one: they point at the places a reviewer will push back.",
        "Fix failures and re-check, at most three passes. If failures remain, ship the draft with them listed "
        "at the top of the handoff rather than papering over them.",
        "phase 7 repair loop",
    )
    text = _replace_once(
        text,
        "| `assets/stack.md` | Phase 1-2: this org's tools, access paths, conventions, and known access gaps |\n",
        "", "stack.md row")
    text = _replace_once(
        text, "| `scripts/validate_rca.py` | Phase 7: deterministic quality gate |\n", "", "validator row")
    return text


EDITION_LINKS = (
    ("documentationUrl", "Documentation"),
    ("supportUrl", "Support"),
    ("privacyPolicyUrl", "Privacy Policy"),
    ("termsOfServiceUrl", "Terms of Service"),
)


def _edition_links(manifest):
    lines = [f"- [{label}]({manifest[key]})\n" for key, label in EDITION_LINKS if manifest.get(key)]
    return ("## Documentation, support, privacy and terms\n\n" + "".join(lines) + "\n") if lines else ""


def edition_readme(manifest):
    return (
        f"# {manifest['name']}\n\n"
        f"{EDITION_DESCRIPTION}\n\n"
        "This folder is the **plugin-directory edition** of the `sre-rca-author` skill. It is generated from the "
        "skill in the project repository and contains text files only: the workflow, the references, the RCA "
        "template, an intake template and a fictional worked example.\n\n"
        "## What differs from the full repository\n\n"
        "- It does not include the validator script (`validate_rca.py`) or its tests. Phase 7 uses "
        "`skills/sre-rca-author/references/manual-validation-checklist.md` instead.\n"
        "- It does not include `assets/stack.md`, which describes one organisation's tooling. The skill probes the "
        "session for connectors by capability when that file is absent.\n\n"
        f"The full skill, the validator and the tests are at {manifest['repository']}.\n\n"
        + _edition_links(manifest) +
        f"License: {manifest['license']}.\n"
    )


def build_edition(source_dir=None, manifest_path=None, license_path=None, icon_path=None):
    """The plugin-directory edition as {relative posix path: bytes}."""
    source_dir = source_dir or SOURCE_DIR
    manifest = json.loads((manifest_path or ROOT_MANIFEST).read_text(encoding="utf-8"))
    files = {}
    for arcname, path in collect_files(source_dir):
        rel = arcname.split("/", 1)[1]
        parts = rel.split("/")
        if parts[0] in EDITION_EXCLUDE_DIRS and len(parts) > 1:
            continue
        if rel in EDITION_EXCLUDE_FILES or path.suffix in EDITION_EXCLUDE_SUFFIXES:
            continue
        data = path.read_bytes()
        if rel == "SKILL.md":
            data = transform_skill_md(data.decode("utf-8")).encode("utf-8")
        files[f"{EDITION_SKILL_PREFIX}/{rel}"] = data
    plugin_manifest = {k: v for k, v in manifest.items() if k != "skills"}  # default skills/ scan finds it
    plugin_manifest["description"] = EDITION_DESCRIPTION  # the edition has no validator script
    files[".claude-plugin/plugin.json"] = (json.dumps(plugin_manifest, indent=2) + "\n").encode("utf-8")
    files["README.md"] = edition_readme(manifest).encode("utf-8")
    files["LICENSE"] = (license_path or LICENSE_FILE).read_bytes()
    if manifest.get("icon"):
        # The manifest names an icon inside the plugin; ship the source icon at that path.
        icon_rel = manifest["icon"][2:] if manifest["icon"].startswith("./") else manifest["icon"]
        icon_file = icon_path or ICON_FILE
        if not icon_file.is_file():
            raise EditionError(f"manifest icon '{manifest['icon']}' but {icon_file} does not exist")
        files[icon_rel] = icon_file.read_bytes()
    return dict(sorted(files.items()))


def _existing_files(directory):
    if not directory.is_dir():
        return {}
    return {p.relative_to(directory).as_posix(): p for p in sorted(directory.rglob("*")) if p.is_file() or p.is_symlink()}


def describe_edition_drift(expected, directory=None):
    directory = directory or PLUGIN_DIR
    actual = _existing_files(directory)
    lines = []
    for n in sorted(expected.keys() - actual.keys()):
        lines.append(f"missing from edition: {n}")
    for n in sorted(actual.keys() - expected.keys()):
        lines.append(f"stale file in edition: {n}")
    for n in sorted(expected.keys() & actual.keys()):
        if actual[n].is_symlink() or actual[n].read_bytes() != expected[n]:
            lines.append(f"content differs: {n}")
    return lines


def write_edition(expected, directory=None):
    """Write the edition and remove files that are no longer part of it (only inside `directory`)."""
    directory = (directory or PLUGIN_DIR).resolve()
    for rel, data in expected.items():
        target = directory / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    for rel, path in _existing_files(directory).items():
        if rel not in expected:
            path.unlink()
    for sub in sorted((p for p in directory.rglob("*") if p.is_dir()), reverse=True):
        if not any(sub.iterdir()):
            sub.rmdir()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="fail if a committed output differs from a fresh build")
    group.add_argument("--lint", action="store_true", help="only lint SKILL.md front matter")
    args = ap.parse_args(argv)

    problems = lint_front_matter(SOURCE_DIR)
    for p in problems:
        print(f"LINT  {p}", file=sys.stderr)
    if problems:
        return 1
    if args.lint:
        print("lint ok")
        return 0

    try:
        fresh = build_bytes(SOURCE_DIR)
        edition = build_edition()
    except OSError as e:
        print(f"cannot read sources: {e}", file=sys.stderr)
        return 2
    except EditionError as e:
        print(f"EDITION  {e}", file=sys.stderr)
        return 1

    if args.check:
        status = 0
        current = BUNDLE.read_bytes() if BUNDLE.is_file() else None
        if current == fresh:
            print(f"{BUNDLE.name} is up to date ({len(collect_files(SOURCE_DIR))} files)")
        else:
            status = 1
            print(f"{BUNDLE.name} is out of date. Run: python scripts/build_skill.py", file=sys.stderr)
            try:
                for line in describe_drift(BUNDLE, SOURCE_DIR):
                    print(f"  {line}", file=sys.stderr)
            except zipfile.BadZipFile:
                print("  committed bundle is not a valid zip", file=sys.stderr)
        drift = describe_edition_drift(edition)
        if not drift:
            print(f"{PLUGIN_DIR.relative_to(REPO).as_posix()}/ is up to date ({len(edition)} files)")
        else:
            status = 1
            print(f"{PLUGIN_DIR.relative_to(REPO).as_posix()}/ is out of date. Run: python scripts/build_skill.py",
                  file=sys.stderr)
            for line in drift:
                print(f"  {line}", file=sys.stderr)
        return status

    BUNDLE.write_bytes(fresh)
    print(f"wrote {BUNDLE.name}: {len(collect_files(SOURCE_DIR))} files, {len(fresh)} bytes")
    write_edition(edition)
    print(f"wrote {PLUGIN_DIR.relative_to(REPO).as_posix()}/: {len(edition)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
