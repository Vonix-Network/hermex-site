#!/usr/bin/env python3
"""Loopback-only static server for the Hermex landing page.

Serves a small allowlist of file types from the site directory (never the
scripts, docs or dotfiles) with tight cache headers so the release metadata
written by scripts/update-release.py is picked up immediately.
"""

from __future__ import annotations

import argparse
import mimetypes
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ALLOWED_SUFFIXES = {
    ".html",
    ".json",
    ".png",
    ".webp",
    ".svg",
    ".ico",
    ".css",
    ".js",
    ".woff2",
    ".txt",
    ".ps1",
    ".sh",
}

TYPES = {
    ".html": "text/html; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".png": "image/png",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".woff2": "font/woff2",
    ".txt": "text/plain; charset=utf-8",
    ".ps1": "text/plain; charset=utf-8",
    ".sh": "text/plain; charset=utf-8",
}

# One-command installer endpoints. `/installer` dispatches on the user agent:
# a UA naming a non-Windows OS (Linux, macOS, *BSD, Android) -> install.sh;
# any other PowerShell UA -> install.ps1 (install.ps1 re-checks the host and stops
# with the POSIX command if it is not Windows); any other UA that names Windows
# (and is not curl) -> install.ps1; everything else (curl, wget, unknown) -> install.sh.
# `/installer/<os>` or `?os=` pin the script explicitly. `macos` maps to the
# POSIX script, which detects Darwin and stops with a clear "no build yet" message.
INSTALLER_WINDOWS = "install.ps1"
INSTALLER_POSIX = "install.sh"
WINDOWS_UA_TOKENS = ("windows", "win64", "win32", "winnt")
NON_WINDOWS_UA_TOKENS = ("linux", "macintosh", "mac os", "darwin", "freebsd", "openbsd", "netbsd", "android", "iphone")
EXPLICIT_OS = {
    "windows": INSTALLER_WINDOWS,
    "win": INSTALLER_WINDOWS,
    "powershell": INSTALLER_WINDOWS,
    "ps1": INSTALLER_WINDOWS,
    "linux": INSTALLER_POSIX,
    "macos": INSTALLER_POSIX,
    "darwin": INSTALLER_POSIX,
    "unix": INSTALLER_POSIX,
    "sh": INSTALLER_POSIX,
    "posix": INSTALLER_POSIX,
}

CSP = (
    "default-src 'none'; "
    "img-src 'self' data:; "
    "style-src 'unsafe-inline'; "
    "script-src 'unsafe-inline'; "
    "font-src data:; "
    "connect-src 'self'; "
    "base-uri 'none'; "
    "form-action 'none'; "
    "frame-ancestors 'none'"
)


class Handler(BaseHTTPRequestHandler):
    server_version = "hermex-site/1.0"
    sys_version = ""

    def do_GET(self) -> None:  # noqa: N802
        self._serve(head=False)

    def do_HEAD(self) -> None:  # noqa: N802
        self._serve(head=True)

    def _fail(self, code: int, message: str) -> None:
        body = (message + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _installer_file(self, query: dict, forced: str | None = None) -> str:
        """Pick the installer script for /installer (explicit os wins, else UA)."""
        wanted = (forced or (query.get("os") or [""])[0] or "").strip().lower()
        if wanted in EXPLICIT_OS:
            return EXPLICIT_OS[wanted]
        ua = (self.headers.get("User-Agent") or "").lower()
        if any(tok in ua for tok in NON_WINDOWS_UA_TOKENS):
            # PowerShell 7 on Linux/macOS names those OSes in its UA -> POSIX script.
            return INSTALLER_POSIX
        if "powershell" in ua:
            # Windows PowerShell / PowerShell 7 on Windows, or a PowerShell UA with
            # no OS marker: install.ps1 checks the host itself and stops with the
            # POSIX command when it is not running on Windows.
            return INSTALLER_WINDOWS
        if any(tok in ua for tok in WINDOWS_UA_TOKENS) and "curl" not in ua:
            return INSTALLER_WINDOWS
        return INSTALLER_POSIX

    def _serve(self, *, head: bool) -> None:
        root: Path = self.server.site_root  # type: ignore[attr-defined]
        split = urllib.parse.urlsplit(self.path)
        path = urllib.parse.unquote(split.path)
        query = urllib.parse.parse_qs(split.query)
        if path in ("", "/"):
            path = "/index.html"
        if path in ("/preview", "/preview/"):
            path = "/preview/index.html"
        if path == "/favicon.ico":
            path = "/favicon.svg"
        if path in ("/installer", "/installer/"):
            path = "/installer/" + self._installer_file(query)
        elif path in ("/installer/windows", "/installer/linux", "/installer/macos"):
            path = "/installer/" + self._installer_file(query, forced=path.rsplit("/", 1)[1])

        rel = path.lstrip("/")
        target = (root / rel).resolve()
        try:
            target.relative_to(root)
        except ValueError:
            self._fail(403, "Forbidden")
            return

        if not target.is_file() or target.suffix.lower() not in ALLOWED_SUFFIXES:
            self._fail(404, "Not found")
            return

        try:
            data = target.read_bytes()
        except OSError as exc:  # pragma: no cover
            print(f"read failed for {target}: {exc}", file=sys.stderr)
            self._fail(500, "Internal error")
            return

        ctype = TYPES.get(target.suffix.lower()) or mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if target.name == "index.html":
            cache = "no-cache"
        elif target.suffix.lower() in (".json", ".ps1", ".sh"):
            cache = "no-store"
        else:
            cache = "public, max-age=300"

        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Content-Security-Policy", CSP)
        self.end_headers()
        if not head:
            self.wfile.write(data)

    def log_message(self, fmt: str, *args) -> None:  # quieter journald lines
        print(f"{self.address_string()} {fmt % args}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", default=str(Path(__file__).resolve().parent))
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=9170)
    args = ap.parse_args()

    root = Path(args.dir).resolve()
    if not root.is_dir():
        print(f"site dir not found: {root}", file=sys.stderr)
        return 2

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    httpd.site_root = root  # type: ignore[attr-defined]
    httpd.daemon_threads = True
    print(f"hermex-site serving {root} on http://{args.host}:{args.port}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
