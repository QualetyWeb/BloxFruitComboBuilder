# Blox Fruits Combo Creator

A dark themed Python desktop app for assembling a Blox Fruits PvP loadout and finding combos for it.

## Install with the launcher

Download `BloxFruitsComboLauncher-win64.zip` from the repository's **Releases** page, extract it anywhere, and run `BloxFruitsComboLauncher.exe`.

![Launcher download state](docs/launcher-preview.png)

The launcher is a small native Windows program (about 70 KB). It:

1. Reads `latest.json` from GitHub Releases.
2. Compares the published version with the cached version.
3. Downloads `BloxFruitsComboCreator-win64.zip` when a newer version exists.
4. Verifies its SHA-256, extracts it to a versioned folder, and starts it.
5. Reuses the cached version when offline or when no update is available.

```
%LOCALAPPDATA%\
├─ BloxFruitsComboBuilder\                 app data (icons, combos)
└─ BloxFruitsComboCreatorLauncher\
   ├─ launcher.log
   ├─ state.json
   ├─ downloads\
   └─ versions\
      ├─ 1.0.0\BloxFruitsComboCreator\
      └─ 1.0.1\BloxFruitsComboCreator\
```

The launcher checks at most once every 6 hours; pass `--check` to force a check. It keeps the current and previous version for rollback and deletes older ones.

`launcher.json` sits next to the launcher and controls the manifest URL, data folder, cache folder, and check interval. The release build generates it with the correct repository URL.

Windows SmartScreen may warn about an unsigned executable. Choose **More info → Run anyway**. Code signing is strongly recommended before distributing this to other people.

## Set up GitHub hosting

The repository needs to be public for the launcher to read Releases without a token. Create an empty public repository on GitHub, then from this folder:

```powershell
git init
git add .
git commit -m "Blox Fruits Combo Creator 1.0.0"
git branch -M main
git remote add origin https://github.com/OWNER/REPO.git
git push -u origin main
git tag v1.0.1
git push origin v1.0.1
```

Pushing the tag runs [.github/workflows/release.yml](.github/workflows/release.yml), which:

- verifies the tag matches `bloxcombo/version.py`,
- runs `tools/smoke_test.py`,
- builds the single-file exe, the folder payload zip, and the launcher,
- writes `latest.json` with the payload URL, size, and SHA-256,
- publishes all of them to a GitHub Release.

After the workflow finishes, download `BloxFruitsComboLauncher-win64.zip` from that release and share it. New launchers built by the workflow already point at the right repository.

The app payload is published as `BloxFruitsComboCreator-win64.zip`. The single-file `BloxFruitsComboCreator.exe` is also published for portable/manual use.

### Version bumps

1. Edit `bloxcombo/version.py` (for example to `1.0.2`).
2. Commit the change.
3. Tag and push:

   ```powershell
   git tag v1.0.2
   git push origin v1.0.2
   ```

Existing launchers pick up the new `latest.json` on their next check.

### Private source

Private repositories require authentication for release downloads. Do not put a GitHub token inside the launcher. Either keep the source public, or publish releases to a separate public repository (a GitHub Actions secret can push there), or put a small proxy in front of a private bucket.

## Build the app payloads

```powershell
python -m pip install -r requirements-build.txt
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
```

Outputs:

- `dist\BloxFruitsComboCreator.exe` — single-file build.
- `dist\BloxFruitsComboCreator\BloxFruitsComboCreator.exe` — folder build.
- `dist\BloxFruitsComboCreator-win64.zip` — launcher payload.

The folder build is the launcher payload because it needs no PyInstaller temp extraction at startup. Running the single-file exe directly still works, but some antivirus/locked-down PCs block its runtime unpacking with “Could not create temporary directory”.

## Build the launcher

```powershell
powershell -ExecutionPolicy Bypass -File .\build_launcher.ps1 -Repo OWNER/REPO
```

Outputs `dist\launcher\BloxFruitsComboLauncher.exe`, its `launcher.json`, and `dist\BloxFruitsComboLauncher-win64.zip`. This uses the .NET Framework C# compiler already present on Windows; it does not bundle Python.

## Local launcher test

Serve a manifest and payload on localhost:

```powershell
$web = "$PWD\build\loader-test\web"
New-Item -ItemType Directory -Force -Path $web | Out-Null
Copy-Item .\dist\BloxFruitsComboCreator-win64.zip "$web\BloxFruitsComboCreator-win64.zip"
python .\tools\make_manifest.py --version 1.0.0 `
    --zip .\dist\BloxFruitsComboCreator-win64.zip `
    --url http://127.0.0.1:8765/BloxFruitsComboCreator-win64.zip `
    --out "$web\latest.json"

python -m http.server 8765 --bind 127.0.0.1 --directory $web
```

In another terminal, build a launcher pointed at that server and run it:

```powershell
powershell -ExecutionPolicy Bypass -File .\build_launcher.ps1 `
    -ManifestUrl http://127.0.0.1:8765/latest.json `
    -ReleasesPage http://127.0.0.1:8765/ `
    -DataDir "$PWD\build\loader-test\data" `
    -CacheDir "$PWD\build\loader-test\cache"
```

Then run `dist\launcher\BloxFruitsComboLauncher.exe`. HTTP is only accepted for localhost; all real manifests must be HTTPS.

## Data folders

With the launcher, app data always lives in:

```
%LOCALAPPDATA%\BloxFruitsComboBuilder\
├─ catalog.json
├─ icons\
└─ wiki_combos.json
```

The launcher passes `BLOXFRUITS_COMBO_DATA_DIR` to the app, so this folder survives updates. When running a payload directly, the app falls back to a `BloxFruitsComboBuilder` folder next to that exe; if the exe folder is read-only, it falls back to LocalAppData.

Everything the app downloads stays in the data folder. Delete it to force a clean re-download.

## Run from source

1. Install Python 3.10 or newer.
2. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Start the app:

   ```powershell
   python main.py
   ```

## Using the loadout screen

- Choose a category tab or click one of the four podium slots.
- Click an item to place it in its slot, or drag its icon to the matching slot.
- Hover over an icon to see its item name.
- Right-click a slot to exclude it. Its X overlay marks that it no longer requires an item. Right-click again to enable it.
- Search filters the currently selected category. `Ctrl+F` focuses search; `Escape` clears it.
- The **Create Combo** button searches saved wiki combos and generates candidate routes for the selected loadout.

The **Data Folder** button in the header opens the folder currently in use.

## Security

- The launcher only accepts HTTPS manifests and payloads (HTTP is allowed for localhost tests).
- Every payload is checked against the SHA-256 in `latest.json` before extraction.
- A compromised GitHub release could change both the payload and its hash. Before distributing widely, sign releases with Authenticode and/or add a signed manifest (Ed25519/minisign) with the public key embedded in the launcher.
- The launcher never stores a GitHub token. Keep the update repository public or use a server-side proxy for a private one.
- The launcher updates itself only via `min_launcher_version`: if a release requires a newer launcher, it directs the user to the Releases page.

## Wiki icons, combos, and move data

At startup the app loads its local icon backup, then refreshes thumbnails for the obtainable item roster from the [Blox Fruits Wiki](https://blox-fruits.fandom.com/wiki/Blox_Fruits). Downloaded icons are stored in the data folder's `icons` directory.

`data/move_characteristics.json` ships inside the app and is read from there, both from source and in the built app. It is never copied into the data folder, so it is the only move file to edit and every release delivers its current contents. A `move_characteristics.json` left in the data folder by an older install is ignored. `null` means a characteristic has not been researched yet; it does not mean `false`. Regenerate the bundled file with:

```powershell
python .\bloxcombo\build_move_characteristics.py
```

The combo library downloads each current item's `/Combos` wiki page into `wiki_combos.json`. Once every roster page has been downloaded or confirmed absent, later launches skip the download. The bundled snapshot seeds the file so the combo library works offline immediately.

## Tests

`python .\tools\smoke_test.py` checks the data-folder layout, seed copy, cached icon migration, and the combo engine without touching the network.
