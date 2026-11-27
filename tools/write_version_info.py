"""Regenerate assets/version_info.txt from bloxcombo/version.py."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bloxcombo.version import __version__  # noqa: E402


def numeric_parts(version: str) -> tuple[int, int, int, int]:
    parts: list[int] = []
    for piece in version.split("."):
        match = re.match(r"\d+", piece.strip())
        parts.append(int(match.group()) if match else 0)
    while len(parts) < 4:
        parts.append(0)
    return tuple(parts[:4])  # type: ignore[return-value]


def main() -> int:
    major, minor, build, revision = numeric_parts(__version__)
    full = f"{major}.{minor}.{build}.{revision}"
    text = f"""VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=({major}, {minor}, {build}, {revision}),
    prodvers=({major}, {minor}, {build}, {revision}),
    mask=0x3F,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable(
        '040904B0',
        [StringStruct('CompanyName', 'Blox Fruits Combo Creator'),
         StringStruct('FileDescription', 'Blox Fruits combo builder and loadout planner'),
         StringStruct('FileVersion', '{full}'),
         StringStruct('InternalName', 'BloxFruitsComboCreator'),
         StringStruct('OriginalFilename', 'BloxFruitsComboCreator.exe'),
         StringStruct('ProductName', 'Blox Fruits Combo Creator'),
         StringStruct('ProductVersion', '{full}')])
    ]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""
    destination = ROOT / "assets" / "version_info.txt"
    destination.write_text(text, encoding="utf-8")
    print(f"Wrote {destination} ({full})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
