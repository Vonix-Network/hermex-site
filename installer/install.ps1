#Requires -Version 5.1
<#
.SYNOPSIS
Hermex one-command installer for Windows x64 — bootstrap.

.DESCRIPTION
Pulls the latest official Hermex installer script from Vonix-Network/Hermex main
and runs it. That script downloads the latest release from GitHub, verifies the
published SHA-256 of every archive, and runs the installer bundled with that
release. Installs Hermex into %LOCALAPPDATA%\Programs\Hermex with the profile in
%USERPROFILE%\.hermex. An existing Hermes Agent install (~/.hermes, HERMES_HOME)
is never read or modified.

Served by https://hermex.vonix.network/installer (Windows / PowerShell user agent).
The install logic lives in the repo so this route never carries a stale copy:
  https://github.com/Vonix-Network/Hermex/blob/main/packaging/bootstrap/install.ps1

.USAGE
  irm https://hermex.vonix.network/installer | iex

  # opt-in flags (a piped script takes no arguments — set env vars instead):
  $env:HERMEX_INSTALL_TRAY = "1"; irm https://hermex.vonix.network/installer | iex
  $env:HERMEX_INSTALL_AUTOSTART = "1"; irm https://hermex.vonix.network/installer | iex
  $env:HERMEX_INSTALL_VERSION = "v1.1.2-p3-rs"; irm https://hermex.vonix.network/installer | iex

  # or call it as a script block to pass real parameters:
  & ([scriptblock]::Create((irm https://hermex.vonix.network/installer))) -Tray

.PARAMETER Autostart
Register the per-user Scheduled Task HermexGateway to run `hermex.exe gateway run` at logon.

.PARAMETER Tray
Create a Startup-folder shortcut for the Hermex tray launcher.

.PARAMETER Version
Release tag to install (default: latest published release).
#>
[CmdletBinding()]
param(
    [switch]$Autostart,
    [switch]$Tray,
    [string]$Version = "latest"
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$BootstrapUrl = "https://raw.githubusercontent.com/Vonix-Network/Hermex/main/packaging/bootstrap/install.ps1"
$Ua = "hermex-installer/1.0"
try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch { }

# Env-var equivalents so `irm ... | iex` (which cannot take arguments) keeps the flags.
if ($env:HERMEX_INSTALL_TRAY -eq "1") { $Tray = $true }
if ($env:HERMEX_INSTALL_AUTOSTART -eq "1") { $Autostart = $true }
if ($env:HERMEX_INSTALL_VERSION) { $Version = $env:HERMEX_INSTALL_VERSION }

Write-Host "Fetching the latest Hermex installer script from GitHub ..."
$source = (Invoke-WebRequest -Uri $BootstrapUrl -UseBasicParsing -Headers @{ "User-Agent" = $Ua } -ErrorAction Stop).Content
if ([string]::IsNullOrWhiteSpace($source)) {
    throw "Could not fetch the Hermex installer script from $BootstrapUrl. Nothing was installed."
}
& ([scriptblock]::Create($source)) -Autostart:$Autostart -Tray:$Tray -Version $Version
