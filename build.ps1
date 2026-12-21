# build.ps1 — local Bikeshed build wrapper for the IOPv5 workspace (Windows/PowerShell)
#
# Builds in place, next to the .bs file, and exits with 1 if any part fails.
# For the full build into dist/, use publication/tools/build_all.py.
#
# Usage:
#   ./build.ps1                       # build every specs/<part> that has a .bs file
#   ./build.ps1 part04-live-low-latency
#   ./build.ps1 part04-live-low-latency -Watch
#
# Prerequisite (one-time): python tools/env/setup_env.py

param(
    [string]$Part = "",
    [switch]$Watch
)

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot

$Python = Join-Path $Root ".venv/Scripts/python.exe"
if (-not (Test-Path $Python)) {
    throw "Environment not found. Run: python tools/env/setup_env.py"
}
$Failed = @()

function Build-One([string]$dir) {
    $bs = Get-ChildItem -Path $dir -Filter *.bs -File | Select-Object -First 1
    if (-not $bs) { Write-Host "[skip] no .bs in $dir"; return }
    $out = [System.IO.Path]::ChangeExtension($bs.FullName, ".html")

    # Stage shared boilerplate into the spec dir (Bikeshed chroots includes to
    # the .bs directory, so parent-dir includes are not allowed). The DASH-IF-IOP
    # container does the equivalent via its Makefile. Staged copies are prefixed
    # with '_shared-' and removed after the build.
    $sharedDir = Join-Path $specsRoot "_boilerplate"
    $staged = @()
    if (Test-Path $sharedDir) {
        Get-ChildItem -Path $sharedDir -Filter *.inc.md -File | ForEach-Object {
            $dest = Join-Path $dir "_shared-$($_.Name)"
            Copy-Item $_.FullName $dest -Force
            $staged += $dest
        }
    }

    try {
        if ($Watch) {
            Write-Host "[watch] $($bs.Name) (Ctrl-C to stop)"
            & $Python -m bikeshed --no-update watch $bs.FullName $out
        } else {
            Write-Host "[build] $($bs.Name)"
            Remove-Item $out -ErrorAction SilentlyContinue
            & $Python -m bikeshed --no-update spec $bs.FullName $out
            if ($LASTEXITCODE -ne 0 -or -not (Test-Path $out)) {
                $script:Failed += $bs.Name
            } else {
                Write-Host "   -> $out ($((Get-Item $out).Length) bytes)"
            }
        }
    } finally {
        # Clean up staged boilerplate (skip in watch mode, which stays running).
        if (-not $Watch) { $staged | ForEach-Object { Remove-Item $_ -ErrorAction SilentlyContinue } }
    }
}

$specsRoot = Join-Path $Root "specs"
if ($Part) {
    Build-One (Join-Path $specsRoot $Part)
} else {
    Get-ChildItem -Path $specsRoot -Directory | Where-Object { $_.Name -ne "_boilerplate" } | ForEach-Object {
        if (Get-ChildItem -Path $_.FullName -Filter *.bs -File -ErrorAction SilentlyContinue) {
            Build-One $_.FullName
        }
    }
}

if ($Failed) {
    Write-Host "[build] failed: $($Failed -join ', ')"
    exit 1
}
