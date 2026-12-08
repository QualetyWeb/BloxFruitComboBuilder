"""Filesystem locations used by Blox Fruits Combo Creator.

Everything the app downloads (wiki icons, the icon catalog snapshot, and the
wiki combo pages) is written to ``BloxFruitsComboBuilder`` next to the
executable, or in the project folder when running from source. If that
location is read-only, the app falls back to
``%LOCALAPPDATA%\\BloxFruitsComboBuilder``. Read-only seed data ships inside
the application bundle (source checkout or PyInstaller executable).
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

APP_FOLDER_NAME = "BloxFruitsComboBuilder"
DATA_DIR_ENV = "BLOXFRUITS_COMBO_DATA_DIR"
MOVE_DATA_FILE = "move_characteristics.json"
# Only the wiki combo cache is seeded: the app refreshes it in place. The move
# file is never copied out; see move_data_path().
SEED_DATA_FILES = ("wiki_combos.json",)


def is_frozen() -> bool:
    """True when running from the compiled executable."""
    return bool(getattr(sys, "frozen", False))


def bundle_root() -> Path:
    """Root of the read-only application files."""
    bundled = getattr(sys, "_MEIPASS", None)
    if bundled:
        return Path(bundled)
    return Path(__file__).resolve().parents[1]


def app_dir() -> Path:
    """Folder containing the executable (or the source checkout)."""
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def bundled_data_dir() -> Path:
    """Seed data shipped with the app."""
    return bundle_root() / "data"


def local_app_data_dir() -> Path:
    value = os.environ.get("LOCALAPPDATA")
    return Path(value) if value else Path.home() / "AppData" / "Local"


def _data_dir_candidates() -> list[Path]:
    """Preferred locations, in order, for the writable data folder."""
    return [
        app_dir() / APP_FOLDER_NAME,
        local_app_data_dir() / APP_FOLDER_NAME,
    ]


_resolved_data_dir: Path | None = None


def user_data_dir() -> Path:
    """``BloxFruitsComboBuilder`` next to the exe; created when missing.

    If the exe folder is read-only (for example Program Files), the app falls
    back to the per-user AppData folder. The resolved location is reused for
    the rest of the session.

    ``BLOXFRUITS_COMBO_DATA_DIR`` can point at a different folder, which is
    useful for portable installs and automated tests.
    """
    global _resolved_data_dir
    override = os.environ.get(DATA_DIR_ENV, "").strip()
    if override:
        root = Path(override).expanduser()
        root.mkdir(parents=True, exist_ok=True)
        _resolved_data_dir = root
        return root
    if _resolved_data_dir is not None:
        return _resolved_data_dir

    failures: list[str] = []
    for candidate in _data_dir_candidates():
        try:
            candidate.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            failures.append(f"{candidate} ({error})")
            continue
        _resolved_data_dir = candidate
        return candidate
    raise OSError("Could not create a data folder. Tried:\n" + "\n".join(failures))


def data_folder_is_fallback() -> bool:
    """True when the exe folder was unavailable and AppData is in use."""
    if _resolved_data_dir is None or os.environ.get(DATA_DIR_ENV, "").strip():
        return False
    return _resolved_data_dir != app_dir() / APP_FOLDER_NAME


def icons_dir() -> Path:
    path = user_data_dir() / "icons"
    path.mkdir(parents=True, exist_ok=True)
    return path


def catalog_path() -> Path:
    return user_data_dir() / "catalog.json"


def combo_cache_path() -> Path:
    return user_data_dir() / "wiki_combos.json"


def move_data_path() -> Path:
    """Move data file the engine reads: the one shipped with the app.

    There is exactly one move file, ``data/move_characteristics.json``, read
    from the source checkout or from inside the built app. Earlier builds
    seeded a copy into the data folder and preferred it, which froze installed
    users on the move data of their first install and let the two copies drift
    apart. A leftover copy there is ignored unless the bundled file is missing.
    """
    bundled = bundled_data_dir() / MOVE_DATA_FILE
    if bundled.is_file():
        return bundled
    return user_data_dir() / MOVE_DATA_FILE


def _legacy_cache_dirs() -> list[Path]:
    """Old per-user cache locations used by earlier builds of the app."""
    local = os.environ.get("LOCALAPPDATA")
    if not local:
        return []
    return [
        Path(local) / "Combo Creator" / "Blox Fruits Combo Creator" / "wiki_cache",
    ]


def _migrate_legacy_cache(root: Path) -> None:
    """Carry icons and the catalog snapshot from the old AppData cache once."""
    manifest_target = root / "catalog.json"
    if manifest_target.exists():
        return
    for legacy in _legacy_cache_dirs():
        manifest = legacy / "catalog.json"
        if not manifest.is_file():
            continue
        try:
            payload = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, ValueError, TypeError):
            continue
        entries = payload.get("items") if isinstance(payload, dict) else None
        if not isinstance(entries, list):
            continue

        icons = icons_dir()
        legacy_icons = legacy / "icons"
        if legacy_icons.is_dir():
            for icon in legacy_icons.glob("*.png"):
                target = icons / icon.name
                if target.exists():
                    continue
                try:
                    shutil.copy2(icon, target)
                except OSError:
                    pass

        migrated: list[dict] = []
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            entry = dict(entry)
            icon_name = Path(str(entry.get("image_path", ""))).name
            if icon_name and (icons / icon_name).is_file():
                entry["image_path"] = str(icons / icon_name)
            migrated.append(entry)
        payload["items"] = migrated
        try:
            manifest_target.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except OSError:
            pass
        return


def ensure_user_data() -> Path:
    """Create the data folder next to the exe and seed it with bundled data."""
    root = user_data_dir()
    _migrate_legacy_cache(root)
    for name in SEED_DATA_FILES:
        target = root / name
        source = bundled_data_dir() / name
        if target.exists() or not source.is_file():
            continue
        try:
            shutil.copy2(source, target)
        except OSError:
            pass
    return root
