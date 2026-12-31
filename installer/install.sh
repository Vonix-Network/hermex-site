#!/bin/sh
# Hermex one-command installer for Linux x86_64 (glibc) — bootstrap.
#
# Served by https://hermex.vonix.network/installer (non-Windows user agent) and
# https://hermex.vonix.network/installer/linux.
#
#   curl -fsSL https://hermex.vonix.network/installer | sh
#
# Pulls the latest official installer script from Vonix-Network/Hermex main and
# runs it. That script downloads the latest release from GitHub, verifies the
# published SHA-256 of the archive, and runs the packaging/linux/install.sh
# bundled with that release. Installs ~/.local/bin/hermex with the profile in
# ~/.hermex (HERMEX_HOME). An existing ~/.hermes is never touched.
#
# The install logic lives in the repo so this route never carries a stale copy:
#   https://github.com/Vonix-Network/Hermex/blob/main/packaging/bootstrap/install.sh
#
# Environment (passed through to the installer):
#   HERMEX_VERSION   release tag to install (default: latest published release)
#   HERMEX_PREFIX    install prefix (default: ~/.local)
set -eu

BOOTSTRAP_URL="https://raw.githubusercontent.com/Vonix-Network/Hermex/main/packaging/bootstrap/install.sh"
UA="hermex-installer/1.0"

command -v curl >/dev/null 2>&1 || { printf 'hermex-install: curl is required to download Hermex.\n' >&2; exit 1; }

tmp="$(mktemp "${TMPDIR:-/tmp}/hermex-bootstrap.XXXXXX")"
trap 'rm -f "$tmp"' EXIT INT TERM

if ! curl -fsSL --proto '=https' --tlsv1.2 -A "$UA" "$BOOTSTRAP_URL" -o "$tmp"; then
    printf 'hermex-install: could not fetch the Hermex installer script from %s. Nothing was installed.\n' "$BOOTSTRAP_URL" >&2
    exit 1
fi
sh "$tmp" "$@"
