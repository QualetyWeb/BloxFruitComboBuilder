# Build the BloxFruitsComboLauncher bootstrap executable.
#
# The launcher is a small .NET Framework WinForms program; it does not bundle
# Python. It reads launcher.json next to itself to find the update manifest.
#
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\build_launcher.ps1 -Repo owner/repo
#   powershell -ExecutionPolicy Bypass -File .\build_launcher.ps1 -ManifestUrl http://127.0.0.1:8765/latest.json

param(
    [string]$Repo = "OWNER/REPO",
    [string]$ManifestUrl = "",
    [string]$ReleasesPage = "",
    [string]$DataDir = "%LOCALAPPDATA%\BloxFruitsComboBuilder",
    [string]$CacheDir = "%LOCALAPPDATA%\BloxFruitsComboCreatorLauncher",
    [int]$CheckIntervalHours = 6,
    [string]$OutDir = "dist"
)

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
Set-Location -LiteralPath $root

$framework = Join-Path $env:WINDIR "Microsoft.NET\Framework64\v4.0.30319"
if (-not (Test-Path -LiteralPath (Join-Path $framework "csc.exe"))) {
    $framework = Join-Path $env:WINDIR "Microsoft.NET\Framework\v4.0.30319"
}
$csc = Join-Path $framework "csc.exe"
if (-not (Test-Path -LiteralPath $csc)) {
    throw "The .NET Framework C# compiler (csc.exe) was not found."
}

if (-not $ManifestUrl) {
    if ($Repo -eq "OWNER/REPO") {
        throw "Pass -Repo owner/repo, or pass -ManifestUrl with the full latest.json URL."
    }
    $ManifestUrl = "https://github.com/$Repo/releases/latest/download/latest.json"
}
if (-not $ReleasesPage) {
    if ($Repo -ne "OWNER/REPO") {
        $ReleasesPage = "https://github.com/$Repo/releases/latest"
    }
}

$launcherDir = Join-Path $OutDir "launcher"
New-Item -ItemType Directory -Force -Path $launcherDir | Out-Null
$launcherExe = Join-Path $launcherDir "BloxFruitsComboLauncher.exe"

$references = @(
    "System.dll",
    "System.Core.dll",
    "System.Drawing.dll",
    "System.Windows.Forms.dll",
    "System.IO.Compression.dll",
    "System.IO.Compression.FileSystem.dll",
    "System.Web.Extensions.dll"
)

$arguments = @(
    "/nologo",
    "/target:winexe",
    "/platform:anycpu",
    "/optimize+",
    "/out:$launcherExe",
    "/win32icon:assets\app.ico",
    "/win32manifest:launcher\app.manifest"
)
foreach ($reference in $references) {
    $arguments += "/reference:" + (Join-Path $framework $reference)
}
$arguments += "launcher\BloxFruitsComboLauncher.cs"
$arguments += "launcher\Theme.cs"

Write-Host "Compiling launcher..."
& $csc @arguments
if ($LASTEXITCODE -ne 0) {
    throw "Launcher compilation failed with exit code $LASTEXITCODE."
}

$config = [ordered]@{
    manifest_url = $ManifestUrl
    releases_page = $ReleasesPage
    data_dir = $DataDir
    cache_dir = $CacheDir
    check_interval_hours = $CheckIntervalHours
}
$configJson = $config | ConvertTo-Json
[System.IO.File]::WriteAllText(
    (Join-Path $launcherDir "launcher.json"),
    $configJson,
    (New-Object System.Text.UTF8Encoding($false))
)

$launcherZip = Join-Path $root (Join-Path $OutDir "BloxFruitsComboLauncher-win64.zip")
if (Test-Path -LiteralPath $launcherZip) {
    Remove-Item -LiteralPath $launcherZip -Force
}
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory(
    $launcherDir,
    $launcherZip,
    [System.IO.Compression.CompressionLevel]::Optimal,
    $false
)

$size = [math]::Round((Get-Item -LiteralPath $launcherExe).Length / 1KB, 1)
Write-Host ""
Write-Host "Built $launcherExe ($size KB)"
Write-Host "Built $launcherZip"
Write-Host "Manifest URL: $ManifestUrl"
