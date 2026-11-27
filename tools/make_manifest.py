"""Create the latest.json manifest consumed by BloxFruitsComboLauncher.

Example:
    python tools/make_manifest.py ^
        --version 1.0.0 ^
        --zip dist/BloxFruitsComboCreator-win64.zip ^
        --url https://github.com/OWNER/REPO/releases/download/v1.0.0/BloxFruitsComboCreator-win64.zip ^
        --out dist/latest.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the launcher update manifest.")
    parser.add_argument("--version", required=True, help="Version without the leading v, e.g. 1.0.1")
    parser.add_argument("--zip", required=True, help="Folder-build zip to publish")
    parser.add_argument("--url", required=True, help="Public download URL of that zip")
    parser.add_argument("--out", required=True, help="Where to write latest.json")
    parser.add_argument("--notes", default="", help="Release notes shown by the launcher")
    parser.add_argument(
        "--min-launcher-version",
        default="1.0.0",
        help="Oldest launcher allowed to install this payload",
    )
    args = parser.parse_args()

    payload = Path(args.zip).resolve()
    if not payload.is_file():
        raise SystemExit(f"Payload not found: {payload}")
    version = args.version.strip().lstrip("vV")
    if not version:
        raise SystemExit("Version is empty")

    manifest = {
        "schema_version": 1,
        "version": version,
        "payload_url": args.url,
        "sha256": sha256_file(payload),
        "size": payload.stat().st_size,
        "min_launcher_version": args.min_launcher_version,
        "published_at": datetime.now(timezone.utc).isoformat(),
        "notes": args.notes,
    }
    destination = Path(args.out)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {destination}")
    print(f"  version: {manifest['version']}")
    print(f"  sha256:  {manifest['sha256']}")
    print(f"  size:    {manifest['size']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
