# Hermex site changelog

## 2027-01-02 — Static fallbacks synced to v1.1.2-p4-rs; release.json follows the upstream pin

- **index.html static fallbacks** updated from `v1.1.2-p3-rs` to `v1.1.2-p4-rs` (15 refs:
  JSON-LD, download links, asset chips, `HERMEX_INSTALL_VERSION` example) with the p4 asset
  sizes (24.7 MB Linux tarball, 33.6 MB Windows zip) and release date `1 Jan 2027`; the
  pinned-upstream labels now read `v1.1.1` (matching `parity/UPSTREAM-PIN.json` commit
  `4f19896`) instead of the release-tag-derived `v1.1.2`; stale CLI coverage copy
  (`38 of 65`/`27 of 65`) replaced with the current 65/65 families (64 pin + `mail` from
  upstream v1.1.3); CI ledger line moved to p4.
- **scripts/update-release.py** now takes `upstream_version`/`upstream_tag` from the pinned
  `parity/UPSTREAM-PIN.json` (`v1.1.1`) rather than parsing them out of the Hermex release
  tag; `release.json` regenerated (`v1.1.2-p4-rs`, upstream `v1.1.1` `4f19896`, 7 assets).
  This fixes the handoff mismatch (`release.json` claimed upstream 1.1.2 while the pin was
  v1.1.1).
- **Live verification:** `https://hermex.vonix.network/` now serves the p4 fallbacks and
  p4 `release.json`; `/installer` returns the Linux sh bootstrap (`curl -fsSL
  https://hermex.vonix.network/installer | sh`) to curl/Linux UAs and the PowerShell
  bootstrap (`irm https://hermex.vonix.network/installer | iex`) to Windows/PowerShell UAs;
  `hermex-site.service` and `cloudflared-hermex.service` remain active on this host
  (`192.168.0.78`).

## 2026-12-31 (night) — Repo public, GitHub Pages enablement via Actions

- **Unblocked:** `Vonix-Network/hermex-site` is now public, so GitHub Pages
  is available on the current plan.
- **Workflow:** `.github/workflows/pages.yml` now passes `enablement: true`
  to `actions/configure-pages@v5`, so the workflow itself enables Pages with
  source "GitHub Actions" on its next run; the published artifact still
  carries `CNAME` (`hermexagent.online`) for the custom domain.
- **DNS cutover (Cloudflare, grey cloud / DNS-only until the Pages
  certificate issues):** apex `A` → `185.199.108.153`, `185.199.109.153`,
  `185.199.110.153`, `185.199.111.153`; apex `AAAA` → `2606:50c0:8000::153`,
  `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`;
  `www` `CNAME` → `vonix-network.github.io`. Replace the tunnel CNAMEs only
  once the Pages deployment is green.
- **Installer caveat unchanged:** Pages serves `/installer/install.ps1` and
  `/installer/install.sh`; bare `/installer` UA dispatch stays on
  `https://hermex.vonix.network/installer` until a Cloudflare redirect rule
  is added.

## 2026-12-31 (evening) — GitHub Pages deployment prepared for hermexagent.online (blocked on repo plan/visibility)

- **Prepared:** `.github/workflows/pages.yml` deploys an allowlisted static
  artifact to GitHub Pages on push, every 30 minutes, and on manual dispatch:
  `index.html`, `favicon.svg`, `og.png`, `release.json` (refreshed in-workflow
  by `scripts/update-release.py`, committed copy kept on failure),
  `installer/install.ps1`, `installer/install.sh`, `preview/`, plus `CNAME`
  (`hermexagent.online`) and `.nojekyll`. `server.py`, `scripts/`, `README.md`
  and this changelog are never published.
- **Blocked:** enabling Pages via the API returned 422 "Your current plan does
  not support GitHub Pages for this repository" — this repo is private and the
  account plan does not include Pages for private repositories. Unblock by
  making `Vonix-Network/hermex-site` public, upgrading the plan, or moving the
  allowlisted site files to a public repo; then enable Pages with source
  "GitHub Actions" (Settings → Pages) and set the custom domain
  `hermexagent.online`.
- **DNS cutover (Cloudflare, only after Pages is enabled):** replace the apex
  and `www` tunnel CNAMEs with GitHub Pages records, DNS-only (grey cloud)
  until the Pages certificate issues: apex `A` → `185.199.108.153`,
  `185.199.109.153`, `185.199.110.153`, `185.199.111.153`; apex `AAAA` →
  `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`,
  `2606:50c0:8003::153`; `www` `CNAME` → `vonix-network.github.io`.
- **Installer caveat:** GitHub Pages cannot do the UA dispatch `server.py`
  does at bare `/installer` (and `/installer/windows|linux|macos`). The
  scripts stay reachable at `/installer/install.ps1` and
  `/installer/install.sh`, and the canonical one-command route remains
  `https://hermex.vonix.network/installer` on the tunnel origin until a
  Cloudflare redirect rule for `hermexagent.online/installer*` → that route
  is added. Do not cut DNS over before deciding that redirect.

## 2026-12-31 (later) — Website backend hosted on pop-os, site put under git, hermexagent.online DNS routed as far as access allows

- **Hosting audit / move:** the Hermex website backend is confirmed hosted on this
  host (pop-os, LAN `192.168.0.78` — the "own host" for this lane) with no other
  origin involved: `hermex-site.service` (loopback `127.0.0.1:9170` serving this
  directory), `cloudflared-hermex.service` (tunnel `hermex`
  `1fd6d686-2d5d-4433-b9a2-ca857fbee13f`), `hermex-site-updater.timer`
  (release.json refresh every 10 min) — all `active`. Nothing to move: the backend
  already runs here, and the only remaining remote dependency is GitHub (releases)
  plus the Cloudflare edge.
- **Prior-lane harvest before touching anything:** the earlier AGY worker's site
  updates (installer links, v1.1.2-p3-rs fallbacks, ingress prep — its CHANGELOG
  entry above) were verified in place rather than redone; pre-edit backups remain
  in the AGY scratch dir (`hermex-site-orig`). The MiniMax desktop worker's
  Hermex-Backend folder (on DESKTOP-QQOELTK, untouched since Dec 27) is a separate
  machine not reachable from this host; no overlap with this lane's files — its
  website-installer probing left no changes here.
- **Version control:** this directory is now a git repo, pushed to the private
  GitHub repo **Vonix-Network/hermex-site** (matches `vonix-webapp`'s private
  visibility). Initial commit = the exact live-served tree (site, installers,
  scripts, docs, generated-but-served `release.json` + `preview/index.html`).
  Added `.gitignore` (`__pycache__`, `*.py[cod]`, `.DS_Store`); secret scan of the
  tree came back clean before the first push.
- **README:** added Repository section (source of truth + generated-but-tracked
  files) and a Cloudflare DNS section documenting the live CNAME and the pending
  `hermexagent.online` records.
- **DNS (hermexagent.online):** unchanged from the blocker above — zone sits on
  Cloudflare NS (`adele`/`brett`) with zero records; the `~/.cloudflared/cert.pem`
  API token only resolves `/zones` to `vonix.network`
  (`af2ccb7dc5937a267921154deaba2b3c`), so `GET /zones?name=hermexagent.online`
  returns an empty result and record creation is impossible with current access.
  Edge probe confirms the missing link: `curl --resolve hermexagent.online:443:104.21.73.49`
  → HTTP 530 (edge has no route for the hostname; tunnel + origin answer fine when
  the Host header is set). **Exact access needed:** either (a) a Cloudflare API
  token with Zone:DNS:Edit on the `hermexagent.online` zone so the two proxied
  CNAMEs can be created — `@` and `www` →
  `1fd6d686-2d5d-4433-b9a2-ca857fbee13f.cfargotunnel.com`; or (b) run
  `cloudflared tunnel login` selecting `hermexagent.online` and then
  `cloudflared tunnel route dns 1fd6d686-2d5d-4433-b9a2-ca857fbee13f hermexagent.online` +
  `... www.hermexagent.online`; or (c) add the two records in the Cloudflare
  dashboard. Ingress on the box is already validated for both hostnames and the
  origin serves `Host: hermexagent.online` with 200, so DNS is the only missing
  piece; site URLs stay on `hermex.vonix.network` until the records exist.
- **DNS attempt + revert (audit trail):** tried `cloudflared tunnel route dns
  hermex hermexagent.online` with the local cert — it created two *wrong* records
  in the `vonix.network` zone (`hermexagent.online.vonix.network` and
  `www.hermexagent.online.vonix.network` → the wrong tunnel `7a0a8068-…`, a name
  relative to the cert's zone plus the known cloudflared 2026.11.0 tunnel-name
  lookup bug documented in README). Both records were deleted via the API the same
  minute and a post-check confirmed the zone is back to its prior state; the
  `hermexagent.online` zone itself was never touched (no access). This is also
  why `cloudflared tunnel route dns` **cannot** provision `hermexagent.online`
  from this box at all — a cert/token scoped to that zone is required.

- **DNS resolved (owner, ~19:00 EST):** owner added both proxied CNAMEs in the
  Cloudflare dashboard — `hermexagent.online` (apex) and `www` →
  `1fd6d686-2d5d-4433-b9a2-ca857fbee13f.cfargotunnel.com`, proxied ON, exactly as
  documented above. External verification passed: DNS resolves to Cloudflare edge
  (`104.21.55.230` / `172.67.174.38`); `https://hermexagent.online/`,
  `/release.json`, `/preview`, `/installer/windows`, `/installer/linux` all 200;
  UA dispatch correct (`#Requires -Version 5.1` for PowerShell UA, `#!/bin/sh` for
  curl); `www.hermexagent.online/` 200; served `release.json` tag `v1.1.2-p3-rs`
  matches GitHub latest. End-to-end: `curl -fsSL https://hermexagent.online/installer | sh`
  in a throwaway HOME installs and runs `Hermex v1.1.2-p3-rs (2026.9.24) · stable ·
  upstream Hermes Agent 4f19896848cf`. Site is live on the canonical domain.

## 2026-12-31 — Installer links, version fallbacks, and copy updated to v1.1.2-p3-rs

- Verified actual latest GitHub release on `Vonix-Network/Hermex`: **`v1.1.2-p3-rs`**
  (published `2026-12-31T06:27:56Z`, tag commit `a73763993612e3db709e9c320ad361ed95934d5c`;
  no newer release, draft, prerelease, or tag). `release.json` was already refreshed to
  `v1.1.2-p3-rs` by `hermex-site-updater.timer` at `2026-12-31T06:30:13Z`.
- Updated `index.html` static fallbacks, links, and copy (and rebuilt `preview/index.html`):
  - Version fallbacks (JSON-LD `softwareVersion`, Download button, hero/facts strip,
    release link/date, parity note, FAQ examples) updated from `v1.1.0-p1-rs` / `v1.1.0` /
    `064c0c9` / `21 Dec 2026` to `v1.1.2-p3-rs` / `v1.1.2` / `4f19896` / `31 Dec 2026`, with
    direct `v1.1.2-p3-rs` release/download fallback URLs (still hydrated live from
    `/release.json`).
  - Removed obsolete `hermex-desktop-windows.zip` links and dual-archive copy (folded into
    the single unified `hermex.exe` inside `hermex-windows-x64.zip` since `v1.1.0-p9-rs`).
  - Updated Linux manual archive instructions/links from legacy
    `hermes-agent-rs-linux-x64.tar.gz` (`cd hermes-agent-rs-linux-x64`) to
    `hermex-linux-x64.tar.gz` (`cd hermex-linux-x64`), noting the dual-published compat alias.
  - Updated static fallback asset chips to match the real `v1.1.2-p3-rs` assets and sizes
    (`hermes-agent-rs-linux-x64.tar.gz` `24.3 MB`, `hermex-linux-x64.tar.gz` `24.3 MB`,
    `hermex-windows-x64.zip` `33.4 MB`, `SHA256SUMS` `1 KB`).
  - Updated Windows/Desktop/FAQ copy: stock `Restricted` execution-policy support, unsigned
    binary + Windows 11 Smart App Control warning, CI `windows-install-e2e` vs D10
    Windows-host smoke-test follow-up, CLI coverage `27 of 65` (`38` remaining, from
    `parity/CLI-COVERAGE.md`), harness/CI evidence from `PORT_STATUS.md` and Actions runs
    (`build-release 52913701629`, `desktop 52913701560`, `windows-install-e2e 52915707750`,
    `CI 52915707818`), measured Linux x64 binary size `31.9 MiB` (`33,443,704` bytes) alongside
    the Dec 16 `NON-FUNCTIONAL.json` baseline, and `UPSTREAM-PIN.json` note (`v1.1.1` / `4f19896`).
  - No working features removed (hero canvas, fonts, tabs/copy JS, `release.json` hydration,
    comparison table, cost board, FAQ, footer, and UA-routing bootstrap untouched).
- Updated `installer/install.ps1` usage comment example from `v1.1.0-p9-rs` to
  `v1.1.2-p3-rs` (default remains `$Version = "latest"`).
- Updated `README.md` `release.json` binding examples from `v1.0.7-p2-rs` / `v1.0.7` to
  `v1.1.2-p3-rs` / `v1.1.2`.
- Noted `hermex-site` is a standalone static site directory (not a git repo), separate from
  `~/DEV/vonix-webapp` (which was NOT modified; it only holds the Hermex auto-updater scripts
  in `scripts/`).
- Prepared `~/.cloudflared/hermex.yml` ingress for `hermexagent.online` and
  `www.hermexagent.online` → `http://127.0.0.1:9170` (alongside `hermex.vonix.network`).
  DNS setup is still blocked on Cloudflare permissions: `~/.cloudflared/cert.pem` is scoped
  only to zone `vonix.network` (`af2ccb7dc5937a267921154deaba2b3c`), and `hermexagent.online`
  (on `adele.ns.cloudflare.com` / `brett.ns.cloudflare.com`) currently has no A/CNAME record.
  Site canonical/installer URLs remain `https://hermex.vonix.network/...` until DNS resolves.
- Verified live: `hermex-site.service` restarted/checked, `https://hermex.vonix.network/`,
  `/release.json`, `/preview`, `/installer` (Windows & Linux UA), `/installer/windows`,
  `/installer/linux`, `/installer/macos`, and end-to-end throwaway-HOME Linux install
  (`sha256 ok hermex-linux-x64.tar.gz`, `Hermex v1.1.2-p3-rs`).

## 2026-12-27 (e) — Windows Smart App Control block diagnosed; signing pipeline wired, installer PATH broadcast + signature reporting

- Pargon's second desktop retest: one-liner installed cleanly (`sha256 ok`, files,
  skills, shortcuts, `.prev` kept, `.hermes` untouched) and the user PATH registry
  contained `...\Programs\Hermex`, but `hermex --version` failed
  `ResourceUnavailable … An Application Control policy has blocked this file`.
  **Diagnosis: Windows 11 Smart App Control** (`VerifiedAndReputableDesktop`,
  policy ID `{0283AC0F-FFF1-49AE-ADA1-8A933130CAD6}`, CodeIntegrity event 3077).
  `hermex.exe` has no Authenticode signature; SAC allows only predicted-safe or
  **validly signed** apps and has no per-app allowlist. `Unblock-File`/MOTW, ACLs and
  install location cannot change it — only a signature from a Microsoft Trusted Root
  Program CA can. Installer itself completed correctly; no script-execution or admin
  change is involved.
- Repo PR #32 (merge `fe535cd`) wires code signing into `.github/workflows/release.yml`:
  Windows job stages files → Azure OIDC login → `azure/artifact-signing-action@v2`
  (SHA-256, RFC 3161 `http://timestamp.acs.microsoft.com`) → verifies
  `Get-AuthenticodeSignature` `Valid` + timestamped → zips + sha256 after signing.
  Activates once repo vars `ARTIFACT_SIGNING_ENDPOINT/ACCOUNT/PROFILE` + secrets
  `AZURE_CLIENT_ID/TENANT_ID/SUBSCRIPTION_ID` are set (app registration federated to
  this repo, role `Artifact Signing Certificate Profile Signer`); until then a
  warning annotation is emitted and CI stays green. `official-installer-e2e` now
  reports the installed binary's signature and fails on unsigned once configured
  (run `52078587252` on main: green; prints `WARNING: hermex.exe is not
  Authenticode-signed (NotSigned)` + `Authenticode: NotSigned`).
- Installer polish: `packaging/windows/install.ps1` now broadcasts
  `WM_SETTINGCHANGE` (`Environment`) after the raw user-PATH registry write (kept
  `REG_EXPAND_SZ` but never notified Explorer, so fresh Start-menu terminals kept the
  stale PATH); `packaging/bootstrap/install.ps1` does the same after the release
  installer so already-published kits get it. Both clear MOTW best-effort (hygiene
  only) and print `Signature: valid — <subject>` or a clear unsigned warning.
- New `docs/CODE-SIGNING.md` in the repo: full diagnosis + diagnostic commands,
  cost/eligibility matrix and what only Pargon can provide. Cheapest legit routes:
  **Azure Artifact Signing Basic $9.99/mo** (5,000 sig/mo; individuals US/CA or orgs
  in listed countries; Microsoft-preferred for SAC), **SignPath Foundation** (free
  OSS, publisher becomes SignPath Foundation), or OV cert from **$99/yr**
  (Certum/My-SSL cloud) — EV is not required by SAC.
- Standing rules kept: one-liner only, per-user install, no admin, no execution-policy
  change, PATH in a fresh terminal, changelog.

## 2026-12-27 (d) — Windows one-liner now runs on stock execution policy (repo bootstrap fix)

- Second failure found on Pargon's fresh Windows desktop: after download + SHA-256
  the repo bootstrap called the extracted `install.ps1` as a **file**
  (`& $kitInstaller.FullName`) → `SecurityError UnauthorizedAccess`, because stock
  Windows defaults to `Restricted` and file-based script invocation is policy-gated
  while `irm … | iex` (in-memory) is not.
- Fix lives in `Vonix-Network/Hermex` (`packaging/bootstrap/install.ps1`, PR #31,
  commit `d7348af`): the bundled installer text is executed as an in-memory
  scriptblock, with `$PSScriptRoot = '<extracted kit dir>'` injected right after its
  `param()` block (AST offset) so helper files resolve. No site file change (the
  site bootstrap already runs the repo bootstrap via scriptblock).
- `official-installer-e2e` run `52071154538` on `main`: Windows PowerShell
  5.1.26100.34029 with `Process=Restricted` (control: a `.ps1` file on disk was
  blocked — "running scripts is disabled on this system"), then the real
  `irm https://hermex.vonix.network/installer | iex` succeeded, policy still
  `Restricted` afterwards, `hermex --version` →
  `Hermex v1.1.0 (2026.9.24) · stable · upstream Hermes Agent 064c0c9df2d1`,
  Start Menu shortcuts + `.hermex` created, `.hermes` absent, clean uninstall.
  Linux job green in the same run.
- Note: `raw.githubusercontent.com/.../main/...` sits behind a ~5 min CDN cache, so
  a fresh main fix can take a few minutes to reach the one-liner.

## 2026-12-27 (c) — `/installer` is now a thin bootstrap that pulls the latest installer from GitHub main

- `/installer` (Windows PowerShell 5.1 and Linux sh) no longer carries the install
  logic. Both served files are ~40-line bootstraps that fetch the official
  `packaging/bootstrap/install.ps1` / `install.sh` from `Vonix-Network/Hermex` `main`
  on every call and run it — always the latest script, never a stale site copy.
  The real logic now lives in the repo (PR #30, commit `e838404`, with a repo
  CHANGELOG entry and a new `.github/workflows/official-installer-e2e.yml`).
- Fixes the fresh-Windows failure where `irm https://hermex.vonix.network/installer | iex`
  downloaded + SHA-256-verified `hermex-windows-x64.zip` then threw at line 65
  (`Invoke-WebRequest`) on `hermex-desktop-windows.zip.sha256` → 404: the site
  script still demanded the desktop archive that `v1.1.0-p9-rs` folded into the
  single-`hermex.exe` kit. The Linux route was stale the same way (old
  `hermes-agent-rs-*` layout vs the current `hermex-linux-x64/`).
- Repo bootstraps keep SHA-256 verification of the release archive before
  unpacking, then run the `install.ps1` / `packaging/linux/install.sh` bundled
  **with that release**; `HERMEX_INSTALL_TRAY` / `HERMEX_INSTALL_AUTOSTART` /
  `HERMEX_INSTALL_VERSION` (Windows) and `HERMEX_VERSION` / `HERMEX_PREFIX` (Linux)
  still work, and `-Autostart` / `-Tray` / `-Version` still forward when called as
  a script block. `/installer/windows|linux|macos` and `?os=` routing unchanged.
- Verified live: `curl -fsSL https://hermex.vonix.network/installer | sh` in a
  throwaway HOME → `sha256 ok hermex-linux-x64.tar.gz` → `Hermex v1.1.0 (2026.9.24)`.
  GitHub Actions `official-installer-e2e` run `52069731353` on `main` (real
  official route): Windows job on `windows-latest` Windows PowerShell 5.1.26100
  → `sha256 ok hermex-windows-x64.zip`, installed `hermex.exe`, Start Menu
  shortcuts, `.hermex` profile, `.hermes` absent, `hermex --version` →
  `Hermex v1.1.0 (2026.9.24) · stable · upstream Hermes Agent 064c0c9df2d1`,
  clean uninstall; Linux job green too.

## 2026-12-27 (b) — hero: optimized merged component (Venix × Sonnet final + perf pass) supersedes the first upgrade

- Swapped the inlined hero-background JS for the **optimized merged** build
  (28,125 B zip): Sonnet final rendering (directional-light body shading,
  staggered scales, gold dorsal diamonds, viper head with amber slit eyes and
  curved forked tongue, peristaltic width wave, head-lift wash mask) merged into
  the Venix component API (`HermexHeroBackground.create(el)`, `.hhb-*` classes,
  centered exactly). Same CSS (head-lift `--hy/--hs` mask, dropped backdrop blur,
  stronger h1 shadow) as the merged CSS drop.
- Perf pass (Pargon flagged merged slower than the Sonnet final page): spines
  56/44 → 44/34 pts, ribbon SUB 4 → 3, bg/gear caches refresh every 3rd frame,
  gold rim batched, scale rows on alternate segments, base outline dropped,
  glow underlay removed, coil search 22 → 12 iterations, adaptive scaler
  threshold 11 → 20 ms / floor 0.55 → 0.7 so it no longer downscales on machines
  already at Sonnet speed.
- Head-to-head in the same headless Chrome, equal canvas sizes (1440×989 bg,
  700×700 logo, DPR 1): Sonnet final page 14.7 ms JS/frame, 19.2 fps (median
  50 ms, avg 52 ms); merged v2 live page **11.75 ms JS/frame, 21.3–22.8 fps
  (median 50 ms, avg 44–47 ms)** — matches/beats the Sonnet page.
- Site glue: canvas sizing is resynced once via `document.fonts.ready` →
  `resize` so the background canvas matches the final content-driven hero box
  (was sized against fallback-font metrics before the embedded fonts settled).
- Perf guards unchanged: rAF delta-time clamp, adaptive DPR caps (bg 1.25 /
  logo 1.5 × QSCALE), pause hidden/off-screen, `prefers-reduced-motion` static
  frame. Content, pricing/cost, installer commands, version bindings untouched.

## 2026-12-27 (a) — hero caduceus upgraded to the hero-background component (centered)

- Replaced the hero renderer with Pargon's upgraded **Hermex hero-background**
  component (`hero-background.js` + `hero-background.css`, inlined; no external
  assets, CSP unchanged). Same layers, centered exactly as before: circuit-network
  background canvas with 3 roaming bronze snakes, centered `#logo` caduceus with
  2 teal coil snakes, wash + vignette/scanlines + HUD corners (HUD spans and both
  canvases are now injected by `HermexHeroBackground.create()`).
- Snake fidelity upgrade: caduceus chains 40 → 56 points, roamers 32 → 44 points,
  spline subdivision 3 → 4 (221 ribbon points/snake), longitudinal shading strips
  (back → dorsal → body → belly → rim), chevron scale banding, peristaltic width
  taper, detailed heads (jaw, brow, gold slit eye + glint, forked tongue flick),
  additive body glow and shed ember particles.
- Retired the old inline `#bg`/`#logo` renderer, `#logo`/`.hud`/wash CSS and the
  old HUD spans so layers do not double up. The typing terminal, HUD corners
  (now `.hhb-hud`), logo mark, install line, tabs, parity/cost/FAQ and all
  version/pricing content are unchanged.
- Perf guards kept: rAF delta-time (clamped 0.05 s), DPR cap 2, pause on tab
  hidden + hero off-screen (IntersectionObserver), `prefers-reduced-motion`
  static frame. Non-default side layout variant from the component CSS is
  intentionally omitted (Pargon prefers centered).
- `preview/index.html` regenerated; `build-preview.py --check` passes.

## 2026-12-24 — preview promoted to live + cost-of-development section

- Promoted the reviewed `/preview` content revision to the live landing page:
  one-command hero install line, comparison table, First-60-seconds block,
  evidence ledger with qualified claims and explicit "Not finished yet" gaps,
  refreshed FAQ and v1.1.0 static release bindings. Removed the preview bar,
  `noindex` and `/preview` canonical/social overrides from live; `og.png` now at root.
- Added a **Cost of development** section priced at full official API list rates:
  $88.59 total for 3.57B tokens (11–24 Dec 2026) — DeepSeek V4.1 Flash 1214 $52.27
  explicitly marked at full price $0.30 in / **$1.20 out** / $0.006 cache-read per 1M,
  GPT-5.6 Luna $18.09, GPT-6.2 Sol $14.41, DeepSeek V4.1 Flash 1017 $3.82,
  Muse Ember 1.1 (free) $0; snapshot 24 Dec 2026, full-list estimate not an invoice.
- `scripts/build-preview.py` reduced to a thin live→preview wrapper after the
  content revision became live; `--check` passes.

## 2026-12-23 (e) — review verdict: APPROVED (gpt-5.6-luna, round 4)

Round 4 on the round-3 fix commit (cf0e909): **APPROVED**, no remaining findings.
Chain: fc8a60c (round 1 NOT APPROVED: UA dispatch + musl detection) → 4bc59ee
(round 2 NOT APPROVED: PowerShell-only UA + $env:OS guard) → 0965b06 (round 3 NOT
APPROVED: preview hero OS predicate) → cf0e909 (round 4 APPROVED). Review repo:
scratch `hermex-preview/luna-review`; logs `luna-review{,2,3,4}.log`.

## 2026-12-23 (d) — independent review round 3 fix (gpt-5.6-luna)

Round 3 verdict on the round-2 fix commit (0965b06): **NOT APPROVED** — both round-2
findings verified fixed; one new finding:

- **Low (preview hero OS detection):** `scripts/build-preview.py` detected Windows in
  the hero script from any UA containing `PowerShell`, so PowerShell 7 on Linux/macOS
  was shown the Windows `irm | iex` command while the server correctly served the
  POSIX script for that UA. Fix: the hero predicate now uses the same ordering as
  `server.py` — a UA naming a non-Windows OS is never Windows, even alongside
  `PowerShell`/`Windows` tokens. `preview/index.html` regenerated.
- Verified in-browser with UA overrides: `X11; Linux … PowerShell/7.4` → sh command;
  `PowerShell/7.4.6` alone → Windows command; Windows PowerShell → Windows; macOS
  PowerShell → sh; Linux Chrome → sh.

## 2026-12-23 (c) — independent review round 2 fixes (gpt-5.6-luna)

Round 2 verdict on the fix commit (4bc59ee): **NOT APPROVED** — 2 findings, both fixed:

- **Medium (server.py dispatch):** a PowerShell UA with no OS marker (e.g. a client
  sending only `PowerShell/7.4`) was routed to `install.sh`. Fix: dispatch now checks
  for non-Windows OS tokens first (Linux/macOS/Darwin/*BSD/Android → `install.sh`),
  then sends every other PowerShell UA to `install.ps1`, whose own runtime guard
  stops with the POSIX command if it is not on Windows.
- **Low (install.ps1 guard):** the guard used `$env:OS`, which can be absent on
  Windows CI/containers. Fix: `[System.Environment]::OSVersion.Platform -ne
  [System.PlatformID]::Win32NT`.

Verified after round 2 (local + public): `PowerShell/7.4` alone → .ps1; PowerShell 7
Linux/macOS UA → .sh; WindowsPowerShell, PowerShell 7 Windows, Windows Chrome → .ps1;
curl/wget/empty → .sh; explicit routes unchanged. On Linux pwsh 7.7.1 the guard throws
with `OSVersion.Platform = Unix`; with the guard stubbed, the bootstrap still ran
end-to-end (both zips downloaded, both SHA-256 ok, desktop exe merged, Tray env flag
honoured, stage cleaned) and the AST parse is clean.

## 2026-12-23 (b) — independent review fixes (gpt-5.6-luna, Codex CLI)

Round 1 verdict on the installer commit: **NOT APPROVED** — 2 findings, both fixed:

- **Medium (server.py dispatch):** any UA containing `PowerShell` was treated as
  Windows, so PowerShell 7 on Linux/macOS received `install.ps1`; native `curl` on
  Windows received `install.sh`. Fix: `/installer` now requires a Windows marker
  (`windows`/`win64`/`win32`/`winnt`) — PowerShell counts as Windows only when the UA
  also names Windows; `install.ps1` gained an `$env:OS -ne "Windows_NT"` guard that
  stops with the POSIX command; explicit `/installer/windows|linux|macos` and `?os=`
  remain for ambiguous clients (documented in README + preview copy).
- **Low (install.sh libc detection):** a non-Alpine musl system, or one without a
  musl-printing `ldd`, fell through as glibc. Fix: positive glibc confirmation via
  `getconf GNU_LIBC_VERSION`, else GNU-libc `ldd --version`; musl gets the musl
  message and an unidentifiable runtime stops with an explicit message.

Evidence after fixes: UA matrix via local + public endpoint (WindowsPowerShell,
PowerShell 7 Windows → .ps1; PowerShell 7 Linux/macOS, curl, wget, empty UA → .sh;
explicit pins override); public one-liner installed into a fresh sandbox HOME; musl /
unidentified-libc / ldd-only-glibc branches exercised with fake binaries; `install.ps1`
parsed with PowerShell 7.7.1 (AST) and its logic executed end-to-end on Linux pwsh
with `OS=Windows_NT` and the bundled installer call stubbed (download → both SHA-256 →
extract → desktop exe placed beside `install.ps1` → `Tray=True` via env fallback →
stage cleaned), plus the non-Windows guard triggered when `OS` is unset.
Also: one-command install is now stated as the main install method in the preview copy;
README/route table updated.

## 2026-12-23 — /preview content draft + /installer one-command endpoints

- **`/preview`** — content-revised draft built by `scripts/build-preview.py` from
  `index.html` + `release.json` (hero caduceus/background canvases, their scripts and
  embedded fonts untouched). Changes vs live:
  - hero: Hermex logo mark above the H1 (also as a mark in the nav brand), concrete
    lede ("One 21 MB native binary. No Python. Installs beside Hermes — your `.hermes`
    stays untouched."), `$` command chip with OS-detected command + Copy + manual
    OS switch; Download / View on GitHub demoted to secondary buttons.
  - stale copy fixed: desktop is no longer called a "preview" anywhere (hero, card,
    Desktop tab, FAQ); "One command per platform" is now true; "1:1+" qualified with
    pointer to the coverage ledger; status → "preview — owner acceptance pending".
  - facts strip: "21 MB · Single native binary" replaces "2 + desktop".
  - highlights: desktop card updated (Tauri v2, Windows 10/11 x64) + new
    Hermex/Hermes comparison table (runtime, install, profile home, HERMES_HOME on
    Windows, dashboard, desktop app, license).
  - install section rebuilt around the one-command installers (Windows/Desktop/Linux
    tabs), with what the script does, requirements, opt-in flags, manual archive
    fallback (Windows manual instructions now say to extract both archives), release
    notes link.
  - new "First 60 seconds" section (hermex --version / dashboard / tools / skills,
    profile seeding, dashboard + profile paths).
  - parity: measured rows added (CLI coverage 26/65, CI gate 126 suites / 1,655 tests
    on v1.0.8-rs, measured footprint 21.1 MB · 2.5 ms / 5.8 MB RSS), explicit
    "Not finished yet" block (signing, Windows-host smoke test, container image,
    desktop shell polish, upstream catch-up + 39/65 CLI families without a front door).
  - FAQ: 9 entries (added install-command explainer, requirements, upgrade/uninstall,
    macOS/other-Linux status; desktop answer rewritten; 1:1 answer qualified).
  - metadata: concrete description, OG/Twitter card tags + `preview/og.png` (1200×630,
    rendered from the site fonts), canonical → live URL, `robots: noindex`, JSON-LD
    `SoftwareApplication`.
  - preview-only: top bar identifying the draft, absolute `/release.json` +
    `/favicon.svg` paths, CSS additions for the new blocks only.
- **`/installer`** (additive, live) — `server.py` now dispatches an installer script:
  PowerShell/Windows UA → `installer/install.ps1`, everything else →
  `installer/install.sh`; `/installer/windows|linux|macos` and `?os=` override;
  served `text/plain`, `no-store`. `.ps1`/`.sh` added to the allowlist.
  - `installer/install.ps1`: downloads `hermex-windows-x64.zip` +
    `hermex-desktop-windows.zip` from the latest release, verifies both published
    SHA-256 files, places `hermex-desktop.exe` beside `install.ps1` and runs it
    (the bundled installer requires the desktop exe, so the previous zip-only
    instructions could not install on their own). `-Tray` / `-Autostart` / `-Version`
    params plus `HERMEX_INSTALL_*` env equivalents for `irm … | iex`.
  - `installer/install.sh`: Linux x86_64 glibc (Arch, Ubuntu, Fedora, …); fetches the
    release tarball, checks the published SHA-256, runs `packaging/linux/install.sh`;
    macOS, arm64, musl/Alpine and other platforms stop with an explicit message.
- Verified: `/installer` UA matrix + explicit paths + headers via local server and
  Cloudflare; the public one-liner (`curl -fsSL https://hermex.vonix.network/installer
  | sh`) installed into a throwaway HOME and `hermex --version` ran (no `~/.hermes`
  created); unsupported-platform branches exercised with fake `uname`; preview
  desktop 1440 + mobile 390 screenshots reviewed, no page overflow, hero toggle /
  copy / tabs / FAQ exercised, release.json bindings live (`v1.0.8-p9-rs`, upstream
  `v1.0.8`, date, chips). Windows `.ps1` not executed on Windows here (no PowerShell
  on this host) — archive layout and desktop-exe placement verified from the zips.
- Live `/` is unchanged.
## 2026-12-20 — Finalization: Venix design live

- Replaced the page with the finalized Venix design (spec + exported mockup):
  centered Fraunces headline over the animated canvas caduceus, circuit-network
  background canvas, HUD corner brackets, typing terminal line, 4-item facts strip,
  4 highlight cards, tabbed Install, compact parity strip, 5 collapsed FAQ items,
  simple footer. Zeryn Agents product-page framing; the prior banner-led design is
  superseded.
- **No banner image anywhere**: `hermex-banner.webp` / `.png` removed from the site
  and from the deployment; hero visual is the canvas caduceus only.
- Fonts (Fraunces, Instrument Sans, JetBrains Mono — latin subsets) embedded as
  base64 woff2; Google Fonts links removed; page is self-contained.
- `release.json` bindings wired into the mockup: hero Download version + link,
  facts strip (upstream pin, latest release), "tracks upstream" line, install
  package links (`data-asset`), "All releases" link, release date + download-asset
  chips, parity strip, FAQ tags, footer Releases link. Static fallbacks stay at
  `v1.0.7-p1-rs`; live values come from `release.json` (currently `v1.0.7-p2-rs`,
  proving the page is not hardcoded).
- Tabs gained keyboard support (`tabindex`, arrows/Home/End); copy buttons keep the
  clipboard + textarea fallback.
- Weight: `index.html` ≈ 216 KB (was 106 KB; heavier only because three font
  families are embedded — still well under the old 370 KB page). Total first load
  ≈ 219 KB (`index.html` + `release.json` + `favicon.svg`); no images.
- Facts only from the `Vonix-Network/Hermex` README (commit `405bb12`).
- Design respecs come from Venix from now on; engineering/deployment: Murphy.
- Verified: live 200 via Cloudflare, desktop 1440 + mobile 390 screenshots
  reviewed, `docScrollW` ≤ innerW at both widths with 0 out-of-viewport elements,
  tabs + copy click behaviour exercised, `release.json` bindings proven with real
  values (`v1.0.7-p2-rs`) and a fake `v1.2.3-p4-rs` fixture (tags, upstream pin,
  commit, date, links, asset chips, data-asset hrefs).

## 2026-12-20 — UI redesign (navy/bronze, banner-led)

- Dark navy + bronze page with the repo banner as hero visual, Michroma + Manrope
  fonts, 6 highlight cards, platform tabs, parity panel. Superseded by the Venix
  finalization above; banner removed.

## 2026-12-20 — Deployed on Cloudflare Tunnel + auto-updater

- `hermex-site.service` (loopback static server :9170), tunnel `hermex`
  (`1fd6d686-2d5d-4433-b9a2-ca857fbee13f`), DNS CNAME created/fixed via Cloudflare API
  (cloudflared 2026.11.0 name lookup matched `hermes-muse` — unit pinned to UUID).
- `hermex-site-updater.timer` (10 min) + `scripts/update-release.py` generate
  `release.json` from `releases/latest`; page rewrites labels, links and assets.

## 2026-12-20 — Initial release

- Single-file Hermex landing page (paper/orange editorial remix of hermesagent.com)
  with embedded fonts, theme toggle, and static release content.
