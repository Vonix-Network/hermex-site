#!/usr/bin/env python3
"""Build preview/index.html from the live index.html.

The content revision that used to be drafted here was promoted to the live page
on 2026-12-24 (cost-of-development section). The preview draft is now a thin
wrapper over live: same content, plus the review bar, noindex and preview-scoped
social metadata. Exact-block replacements assert each anchor appears once so a
live-page edit can never be silently dropped.

Usage: python3 scripts/build-preview.py [--check]
  --check  exit 1 if preview/index.html is out of date, write nothing
"""

from __future__ import annotations

import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
SRC = SITE / "index.html"
OUT = SITE / "preview" / "index.html"


def build() -> str:
    html = SRC.read_text(encoding="utf-8")

    def sub(old: str, new: str, label: str) -> None:
        nonlocal html
        count = html.count(old)
        if count != 1:
            raise SystemExit(f"build-preview: block '{label}' matched {count} times (expected 1)")
        html = html.replace(old, new)

    sub(
        '<meta name="theme-color" content="#060c16">\n',
        '<meta name="theme-color" content="#060c16">\n<meta name="robots" content="noindex">\n',
        "head-noindex",
    )
    sub(
        '<meta property="og:url" content="https://hermex.vonix.network/">',
        '<meta property="og:url" content="https://hermex.vonix.network/preview">',
        "og-url",
    )
    sub(
        '<meta property="og:image" content="https://hermex.vonix.network/og.png">',
        '<meta property="og:image" content="https://hermex.vonix.network/preview/og.png">',
        "og-image",
    )
    sub(
        '<meta name="twitter:image" content="https://hermex.vonix.network/og.png">',
        '<meta name="twitter:image" content="https://hermex.vonix.network/preview/og.png">',
        "twitter-image",
    )
    sub(
        '<body>\n<header class="nav">',
        '<body>\n<div class="pvbar">Preview draft for review — content changes only · <a href="/">live page</a></div>\n<header class="nav">',
        "pvbar",
    )
    return html


def main() -> int:
    check = "--check" in sys.argv[1:]
    out = build()
    if check:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != out:
            print("preview/index.html is out of date — run scripts/build-preview.py", file=sys.stderr)
            return 1
        print("preview/index.html is up to date")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(out, encoding="utf-8")
    print(f"wrote {OUT} ({len(out.encode())} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
