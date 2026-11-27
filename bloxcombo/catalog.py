from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Iterable

import requests
from PySide6.QtGui import QImage

from .paths import catalog_path, ensure_user_data, icons_dir


WIKI_API = "https://blox-fruits.fandom.com/api.php"
WIKI_HOME = "https://blox-fruits.fandom.com/wiki/"
USER_AGENT = "BloxFruitsComboCreator/0.1 (desktop GUI; wiki icon catalog)"

CATEGORIES: tuple[tuple[str, str], ...] = (
    ("Fighting Style", "Fighting Styles"),
    ("Fruit", "Fruits"),
    ("Sword", "Swords"),
    ("Gun", "Guns"),
)

# This is the obtainable in-game equipment roster. Broad wiki categories also
# contain guide pages, aliases, retired names, and admin items, so they are not
# a safe source for the picker. Wiki images are refreshed for this roster on
# every launch.
SEED_CATALOG: dict[str, list[str]] = {
    "Fighting Style": [
        "Combat", "Dark Step", "Electric", "Water Kung Fu", "Dragon Breath",
        "Superhuman", "Death Step", "Electric Claw", "Sharkman Karate",
        "Dragon Talon", "Godhuman", "Sanguine Art",
    ],
    "Fruit": [
        "Rocket", "Spin", "Blade", "Spring", "Bomb", "Smoke", "Spike",
        "Flame", "Ice", "Sand", "Dark", "Eagle", "Diamond", "Light",
        "Rubber", "Ghost", "Magma", "Quake", "Buddha", "Love", "Creation",
        "Spider", "Sound", "Phoenix", "Portal", "Lightning", "Pain",
        "Blizzard", "Gravity", "Mammoth", "T-Rex", "Dough", "Shadow",
        "Venom", "Control", "Gas", "Spirit", "Tiger", "Yeti", "Kitsune",
        "Dragon", "Magnet",
    ],
    "Sword": [
        "Bisento", "Buddy Sword", "Canvander", "Cursed Dual Katana", "Cutlass",
        "Dark Blade", "Dark Dagger", "Dragon Trident", "Dragonheart", "Dual Katana",
        "Dual-Headed Blade", "Flail", "Fox Lamp", "Gravity Blade", "Hallow Scythe",
        "Iron Mace", "Katana", "Koko", "Longsword", "Midnight Blade", "Oroshi",
        "Pipe", "Pole (1st Form)", "Pole (2nd Form)", "Rengoku", "Saber", "Saishi",
        "Shark Anchor", "Shark Saw", "Shizu", "Soul Cane", "Spikey Trident",
        "Trident", "Triple Katana", "True Triple Katana", "Tushita", "Twin Hooks",
        "Wardens Sword", "Yama",
    ],
    "Gun": [
        "Acidum Rifle", "Bazooka", "Bizarre Revolver", "Cannon", "Dual Flintlock",
        "Dragonstorm", "Flintlock", "Kabucha", "Magma Blaster", "Musket",
        "Refined Slingshot", "Skull Guitar", "Slingshot", "Venom Bow",
    ],
}

# The wiki's broad weapon categories also contain unobtainable display or staff
# items. Keep those out of both the live catalog and the offline starter list.
EXCLUDED_EXACT = {
    "fishing trophy",  # one-time tournament trophy; no longer obtainable
    "triple dark blade",  # staff/admin-only sword
    "fruits", "swords", "guns", "fighting styles", "first sea",  # overview pages
    "shotgun", "bizarre rifle", "refined flintlock", "refined musket",  # admin/retired names
}
EXCLUDED_TERMS = (
    "admin only", "admin-only", "developer only", "dev only", "staff only",
    "unreleased", "upcoming", "concept", "test weapon", "test item",
)


@dataclass(slots=True)
class CatalogItem:
    category: str
    name: str
    article_url: str = ""
    image_url: str = ""
    image_path: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "CatalogItem":
        return cls(
            category=str(data.get("category", "")),
            name=str(data.get("name", "")),
            article_url=str(data.get("article_url", "")),
            image_url=str(data.get("image_url", "")),
            image_path=str(data.get("image_path", "")),
        )


def _normal_name(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace("_", " ")).strip().casefold()


def _is_eligible(name: str) -> bool:
    normalized = _normal_name(name)
    return normalized not in EXCLUDED_EXACT and not any(term in normalized for term in EXCLUDED_TERMS)


def _seed_items() -> list[CatalogItem]:
    return [
        CatalogItem(category=category, name=name, article_url=WIKI_HOME + name.replace(" ", "_"))
        for category, _ in CATEGORIES
        for name in SEED_CATALOG.get(category, [])
        if _is_eligible(name)
    ]


class CatalogClient:
    """Reads the local snapshot first, then refreshes wiki entries and icons."""

    def __init__(self) -> None:
        # Downloaded icons and the catalog snapshot live in Documents so the
        # user can find, back up, and keep them between app versions.
        self.cache_dir = ensure_user_data()
        self.asset_dir = icons_dir()
        self.manifest_path = catalog_path()
        self.asset_dir.mkdir(parents=True, exist_ok=True)

    def load_local_catalog(self) -> list[CatalogItem]:
        """Use the local icon backup with the current obtainable roster."""
        cached: dict[tuple[str, str], CatalogItem] = {}
        try:
            raw = json.loads(self.manifest_path.read_text(encoding="utf-8"))
            entries = raw.get("items", [])
            for entry in entries:
                item = CatalogItem.from_dict(entry)
                if item.image_path and not Path(item.image_path).is_file():
                    item.image_path = ""
                cached[(item.category, _normal_name(item.name))] = item
        except (OSError, ValueError, TypeError):
            pass
        items = _seed_items()
        for item in items:
            old = cached.get((item.category, _normal_name(item.name)))
            if old:
                item.article_url = old.article_url or item.article_url
                item.image_url = old.image_url
                item.image_path = old.image_path
        return items

    @staticmethod
    def _get_json(url: str, params: dict) -> dict:
        response = requests.get(url, params=params, headers={"User-Agent": USER_AGENT}, timeout=(4, 12))
        response.raise_for_status()
        return response.json()

    def _page_details(self, titles: list[str]) -> list[dict]:
        payload = self._get_json(WIKI_API, {
            "action": "query", "prop": "pageimages|images|info", "inprop": "url",
            "pithumbsize": 144, "imlimit": 50, "titles": "|".join(titles),
            "format": "json", "formatversion": 2,
        })
        return payload.get("query", {}).get("pages", [])

    def _image_file_details(self, titles: list[str]) -> dict[str, str]:
        found: dict[str, str] = {}
        for start in range(0, len(titles), 50):
            batch = titles[start:start + 50]
            if not batch:
                continue
            try:
                payload = self._get_json(WIKI_API, {
                    "action": "query", "prop": "imageinfo", "iiprop": "url|mime",
                    "iiurlwidth": 144, "titles": "|".join(batch), "format": "json",
                    "formatversion": 2,
                })
            except (requests.RequestException, ValueError, KeyError):
                continue
            for page in payload.get("query", {}).get("pages", []):
                image_info = page.get("imageinfo") or []
                if image_info:
                    url = image_info[0].get("thumburl") or image_info[0].get("url") or ""
                    if url:
                        found[_normal_name(str(page.get("title", "")))] = str(url)
        return found

    @staticmethod
    def _best_page_image(page: dict, item_name: str) -> str:
        """Choose the item's own file from its article when no page thumbnail is set."""
        files = [entry if isinstance(entry, dict) else {"title": str(entry)} for entry in (page.get("images") or [])]
        if not files:
            return ""
        normalized_item = _normal_name(item_name)

        def rank(file_info: dict) -> tuple[int, int]:
            title = str(file_info.get("title", ""))
            stem = re.sub(r"\.(png|jpe?g|webp|gif|svg)$", "", title.rsplit(":", 1)[-1], flags=re.I)
            normalized_stem = _normal_name(stem)
            if normalized_stem == normalized_item:
                score = 0
            elif normalized_item in normalized_stem:
                score = 1
            else:
                score = 2
            return score, files.index(file_info)

        return str(min(files, key=rank).get("title", ""))

    def _request_image(self, item: CatalogItem) -> tuple[str, str] | None:
        if not item.image_url:
            return None
        try:
            response = requests.get(
                item.image_url,
                headers={"User-Agent": USER_AGENT, "Referer": "https://blox-fruits.fandom.com/wiki/"},
                timeout=(4, 12),
            )
            response.raise_for_status()
            if len(response.content) > 5_000_000:
                return None
            image = QImage.fromData(response.content)
            if image.isNull():
                return None
            key = hashlib.sha1(f"{item.category}:{item.name}".encode("utf-8")).hexdigest()
            target = self.asset_dir / f"{key}.png"
            with tempfile.NamedTemporaryFile(dir=self.asset_dir, delete=False, suffix=".png") as temporary:
                temp_path = Path(temporary.name)
            if not image.save(str(temp_path), "PNG"):
                temp_path.unlink(missing_ok=True)
                return None
            os.replace(temp_path, target)
            return item.name, str(target)
        except (requests.RequestException, OSError):
            return None

    def refresh(self, progress: Callable[[str, int], None]) -> tuple[list[CatalogItem], bool, str]:
        """Refresh every obtainable item's icon, preserving the local backup."""
        progress("Checking local icons and preparing the obtainable item roster…", 6)
        local_items = self.load_local_catalog()
        cached_by_key = {(item.category, _normal_name(item.name)): item for item in local_items}
        items = _seed_items()
        for item in items:
            old = cached_by_key.get((item.category, _normal_name(item.name)))
            if old:
                item.article_url = old.article_url or item.article_url
                item.image_url = old.image_url
                item.image_path = old.image_path

        progress("Finding item artwork on the wiki…", 12)
        # The API accepts batches of 50 page titles. Request batches concurrently.
        batches: list[list[CatalogItem]] = []
        for category, _ in CATEGORIES:
            category_items = [item for item in items if item.category == category]
            for start in range(0, len(category_items), 50):
                batches.append(category_items[start:start + 50])
        details: dict[tuple[str, str], dict] = {}
        with ThreadPoolExecutor(max_workers=6) as pool:
            futures = {
                pool.submit(self._page_details, [item.name for item in batch]): batch
                for batch in batches
            }
            for future in as_completed(futures):
                batch = futures[future]
                try:
                    for page in future.result():
                        details[(batch[0].category, _normal_name(str(page.get("title", ""))))] = page
                except (requests.RequestException, ValueError, KeyError):
                    continue

        image_file_for_item: dict[tuple[str, str], str] = {}
        previous_image_urls = {
            (item.category, _normal_name(item.name)): item.image_url
            for item in items
        }
        image_file_titles: list[str] = []
        for item in items:
            page = details.get((item.category, _normal_name(item.name)), {})
            item.article_url = str(page.get("fullurl") or item.article_url)
            thumb = page.get("thumbnail") or {}
            previous_image_url = item.image_url
            item.image_url = str(thumb.get("source") or "")
            if not item.image_url:
                file_title = self._best_page_image(page, item.name)
                if file_title:
                    image_file_for_item[(item.category, _normal_name(item.name))] = file_title
                    image_file_titles.append(file_title)
                else:
                    item.image_url = previous_image_url

        progress("Resolving wiki image files…", 17)
        image_urls: dict[str, str] = {}
        try:
            image_urls = self._image_file_details(list(dict.fromkeys(image_file_titles)))
        except (requests.RequestException, ValueError, KeyError):
            pass
        for item in items:
            if item.image_url:
                continue
            file_title = image_file_for_item.get((item.category, _normal_name(item.name)))
            if file_title:
                item.image_url = image_urls.get(_normal_name(file_title), "") or previous_image_urls.get(
                    (item.category, _normal_name(item.name)), ""
                )

        with ThreadPoolExecutor(max_workers=12) as pool:
            futures = {pool.submit(self._request_image, item): item for item in items if item.image_url}
            total = max(1, len(futures))
            for index, future in enumerate(as_completed(futures), start=1):
                requested_item = futures[future]
                result = future.result()
                if result:
                    _name, path = result
                    item = requested_item
                    if item:
                        item.image_path = path
                progress(f"Downloading {requested_item.name} icon… {index} of {total}", 20 + int(index / total * 76))

        self._save_snapshot(items)
        online = bool(details) or bool(image_urls)
        icon_count = sum(bool(item.image_path) for item in items)
        if online:
            message = f"Wiki checked · {icon_count} of {len(items)} icons cached · local backup saved"
        elif self.manifest_path.exists():
            message = f"Wiki is offline · showing the local catalog with {icon_count} cached icons"
        else:
            message = "Wiki is offline · showing the included obtainable item roster"
        if icon_count == 0:
            message = "No wiki icons downloaded · keeping the local backup; retry at next launch"
            online = False
        progress("Finishing up…", 100)
        return items, online, message

    def _save_snapshot(self, items: Iterable[CatalogItem]) -> None:
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        payload = {"version": 1, "items": [asdict(item) for item in items]}
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.cache_dir, delete=False, suffix=".tmp") as temporary:
            json.dump(payload, temporary, ensure_ascii=False, indent=2)
            temp_path = Path(temporary.name)
        os.replace(temp_path, self.manifest_path)
