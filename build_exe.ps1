# Build both Windows distributions:
#   dist\BloxFruitsComboCreator.exe          single-file build
#   dist\BloxFruitsComboCreator\             folder build (no runtime temp extraction)
#   dist\BloxFruitsComboCreator-win64.zip    zipped folder build
#
# Usage: powershell -ExecutionPolicy Bypass -File .\build_exe.ps1

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
Set-Location -LiteralPath $root

$python = "python"
if (-not $env:CI -and (Get-Command py -ErrorAction SilentlyContinue)) {
    $python = "py"
}

if (-not (Test-Path -LiteralPath "$root\assets\app.ico")) {
    Write-Host "Generating app icon..."
    & $python "$root\tools\generate_icon.py"
    if ($LASTEXITCODE -ne 0) { throw "Icon generation failed." }
}

Write-Host "Writing version metadata..."
& $python "$root\tools\write_version_info.py"
if ($LASTEXITCODE -ne 0) { throw "Version metadata generation failed." }

New-Item -ItemType Directory -Force -Path "$root\build\onefile-spec", "$root\build\onedir-spec" | Out-Null

$common = @(
    "--noconfirm",
    "--clean",
    "--windowed",
    "--name", "BloxFruitsComboCreator",
    "--icon", "$root\assets\app.ico",
    "--version-file", "$root\assets\version_info.txt",
    "--paths", $root,
    "--add-data", "$root\data\move_characteristics.json;data",
    "--add-data", "$root\data\wiki_combos.json;data",
    "--add-data", "$root\assets\app.png;assets"
)

Write-Host "Building single-file executable..."
& $python -m PyInstaller @common --onefile --specpath "$root\build\onefile-spec" "$root\main.py"
if ($LASTEXITCODE -ne 0) { throw "Single-file build failed with exit code $LASTEXITCODE." }

Write-Host "Building folder distribution..."
& $python -m PyInstaller @common --onedir --specpath "$root\build\onedir-spec" "$root\main.py"
if ($LASTEXITCODE -ne 0) { throw "Folder build failed with exit code $LASTEXITCODE." }

$exe = "$root\dist\BloxFruitsComboCreator.exe"
$folder = "$root\dist\BloxFruitsComboCreator"
$zip = "$root\dist\BloxFruitsComboCreator-win64.zip"
if (-not (Test-Path -LiteralPath $exe)) { throw "Missing $exe" }
if (-not (Test-Path -LiteralPath "$folder\BloxFruitsComboCreator.exe")) { throw "Missing folder build in $folder" }
if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip -Force }

Write-Host "Zipping folder build..."
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory(
    $folder,
    $zip,
    [System.IO.Compression.CompressionLevel]::Optimal,
    $true
)
if (-not (Test-Path -LiteralPath $zip)) { throw "Missing $zip" }

$exeSize = [math]::Round((Get-Item -LiteralPath $exe).Length / 1MB, 1)
$zipSize = [math]::Round((Get-Item -LiteralPath $zip).Length / 1MB, 1)
Write-Host ""
Write-Host "Built $exe ($exeSize MB)"
Write-Host "Built $folder"
Write-Host "Built $zip ($zipSize MB)"
