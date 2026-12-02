#!/usr/bin/env python3
"""Render branding/icon.svg to .claude-plugin/icon.png (the plugin directory's icon).

Usage:
    python scripts/render_icon.py [--chrome PATH] [--size 1024]

Needs a Chromium or Chrome binary (found on PATH, or pass --chrome / set CHROME) and Pillow.
The output is re-encoded from pixels so it holds only the critical PNG chunks (no metadata),
which is what the directory expects. Standard: a square PNG, 512 to 2048 px, under 2 MB.
Run `python scripts/build_skill.py` afterwards so the plugin edition picks up the new icon.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SOURCE = REPO / "branding" / "icon.svg"
TARGET = REPO / ".claude-plugin" / "icon.png"


def find_chrome(explicit):
    for candidate in (explicit, os.environ.get("CHROME"), "chromium", "chromium-browser", "google-chrome", "chrome"):
        if candidate and shutil.which(candidate):
            return shutil.which(candidate)
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--chrome", help="path to a Chromium or Chrome binary")
    ap.add_argument("--size", type=int, default=1024, help="pixels per side, 512 to 2048 (default 1024)")
    args = ap.parse_args()
    if not 512 <= args.size <= 2048:
        print("size must be between 512 and 2048", file=sys.stderr)
        return 2
    try:
        from PIL import Image
    except ImportError:
        print("Pillow is required: pip install pillow", file=sys.stderr)
        return 2
    chrome = find_chrome(args.chrome)
    if not chrome:
        print("no Chromium or Chrome found; pass --chrome PATH or set CHROME", file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.png"
        # The SVG is 1024 px; a viewport of --size renders it scaled via the wrapper page.
        page = Path(tmp) / "icon.html"
        page.write_text(
            f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;background:transparent}}'
            f'img{{display:block;width:{args.size}px;height:{args.size}px}}</style>'
            f'<img src="{SOURCE.as_uri()}">', encoding="utf-8")
        subprocess.run(
            [chrome, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
             "--allow-file-access-from-files", "--default-background-color=00000000",
             f"--window-size={args.size},{args.size}", f"--screenshot={raw}", page.as_uri()],
            check=True, capture_output=True)
        image = Image.open(raw).convert("RGBA")
        if image.size != (args.size, args.size):
            print(f"unexpected render size {image.size}", file=sys.stderr)
            return 1
        clean = Image.new("RGBA", image.size)
        clean.putdata(list(image.getdata()))
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        clean.save(TARGET, format="PNG", optimize=True)
    print(f"wrote {TARGET.relative_to(REPO)}: {args.size}x{args.size}, {TARGET.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
