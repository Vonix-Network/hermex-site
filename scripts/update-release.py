#!/usr/bin/env python3
"""Refresh release.json from the latest GitHub release of Vonix-Network/Hermex.

The landing page reads /release.json at load time and rewrites every version
label and download link from it, so a new `-rs` GitHub release shows up on
hermex.vonix.network without touching the site files.

On any fetch/parse failure the previous release.json is left untouched and the
process exits non-zero so the systemd timer records the failure.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = Path(os.environ.get("HERMEX_SITE_RELEASE_JSON", SITE_DIR / "release.json"))
REPO = os.environ.get("HERMEX_REPO", "Vonix-Network/Hermex")
API_URL = os.environ.get("HERMEX_RELEASE_API_URL") or f"https://api.github.com/repos/{REPO}/releases/latest"
PIN_URL = os.environ.get("HERMEX_UPSTREAM_PIN_URL") or f"https://raw.githubusercontent.com/{REPO}/main/parity/UPSTREAM-PIN.json"
UA = "hermex-site-updater/1.0 (+https://hermex.vonix.network)"

TAG_RE = re.compile(r"^v(?P<ver>\d+\.\d+\.\d+)(?:-p(?P<patch>\d+))?(?:-rs)?$")


def log(msg: str) -> None:
    print(f"[{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}] {msg}", flush=True)


def fetch_json(url: str, *, accept: str | None = None) -> object:
    headers = {"User-Agent": UA}
    if accept:
        headers["Accept"] = accept
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_tag(tag: str) -> dict | None:
    m = TAG_RE.match((tag or "").strip())
    if not m:
        return None
    ver = m.group("ver")
    patch = int(m.group("patch") or 0)
    return {
        "upstream_version": ver,
        "upstream_tag": f"v{ver}",
        "patch": patch,
        "package_version": ver if patch == 0 else f"{ver}-p{patch}",
        "msix_numeric": f"{ver}.{patch}" if patch else f"{ver}.0",
    }


def build_payload(rel: dict, prev: dict | None) -> dict:
    tag = str(rel.get("tag_name") or "").strip()
    parsed = parse_tag(tag)
    if parsed is None:
        raise ValueError(f"unrecognised release tag: {tag!r}")

    commit = ""
    upstream_version = parsed["upstream_version"]
    upstream_tag = parsed["upstream_tag"]
    try:
        pin = fetch_json(PIN_URL)
        if isinstance(pin, dict):
            commit = str(pin.get("commit") or "")
            pin_tag = str(pin.get("tag") or "").strip()
            if pin_tag:
                upstream_tag = pin_tag if pin_tag.startswith("v") else f"v{pin_tag}"
                upstream_version = upstream_tag.lstrip("v")
    except Exception as exc:  # pin refresh must not block the release update
        log(f"upstream pin fetch failed ({exc}); keeping previous pin")
        if isinstance(prev, dict):
            commit = str(prev.get("upstream_commit") or "")
            upstream_version = str(prev.get("upstream_version") or upstream_version)
            upstream_tag = str(prev.get("upstream_tag") or upstream_tag)

    assets = []
    for a in rel.get("assets") or []:
        if not isinstance(a, dict):
            continue
        assets.append({
            "name": a.get("name"),
            "size": a.get("size"),
            "browser_download_url": a.get("browser_download_url"),
        })
    assets = [a for a in assets if a["name"] and a["browser_download_url"]]

    published = rel.get("published_at") or rel.get("created_at") or ""
    payload = {
        "schema": "hermex-site/release@1",
        "repo": REPO,
        "tag": tag,
        "name": rel.get("name") or tag,
        "html_url": rel.get("html_url") or f"https://github.com/{REPO}/releases",
        "release_notes_url": rel.get("html_url") or f"https://github.com/{REPO}/releases",
        "published_at": published,
        "prerelease": bool(rel.get("prerelease", False)),
        "draft": bool(rel.get("draft", False)),
        "upstream_version": upstream_version,
        "upstream_tag": upstream_tag,
        "upstream_commit": commit,
        "upstream_commit_short": commit[:7],
        "patch": parsed["patch"],
        "package_version": parsed["package_version"],
        "msix_numeric": parsed["msix_numeric"],
        "assets": assets,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    return payload


def comparable(payload: dict | None) -> dict | None:
    if not isinstance(payload, dict):
        return None
    return {k: v for k, v in payload.items() if k != "updated_at"}


def main() -> int:
    try:
        rel = fetch_json(API_URL, accept="application/vnd.github+json")
        if not isinstance(rel, dict) or not rel.get("tag_name"):
            raise ValueError("GitHub API returned an unexpected payload")
        if rel.get("draft") or rel.get("prerelease"):
            raise ValueError(f"latest release is draft/prerelease: {rel.get('tag_name')}")

        prev = None
        if OUT_PATH.exists():
            try:
                prev = json.loads(OUT_PATH.read_text(encoding="utf-8"))
            except Exception:
                prev = None

        payload = build_payload(rel, prev if isinstance(prev, dict) else None)
        if comparable(prev) == comparable(payload):
            log(f"unchanged: latest release is still {payload['tag']}")
            return 0

        tmp = OUT_PATH.with_name(OUT_PATH.name + ".tmp")
        tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        os.chmod(tmp, 0o644)
        os.replace(tmp, OUT_PATH)
        log(f"updated {OUT_PATH.name}: {payload['tag']} (upstream {payload['upstream_tag']}, "
            f"{len(payload['assets'])} assets)")
        return 0
    except Exception as exc:
        log(f"ERROR: {type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
