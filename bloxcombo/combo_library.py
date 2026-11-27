from __future__ import annotations

import hashlib
import json
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable
from urllib.parse import quote

import requests

from .catalog import USER_AGENT, WIKI_API, WIKI_HOME
from .paths import combo_cache_path, move_data_path


SCHEMA_VERSION = 1
COMPLETE_PAGE_STATUSES = {"downloaded", "no_combo_rows", "not_found"}


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.casefold()).strip("_")


def _as_text(value) -> str:
    if isinstance(value, dict):
        return str(value.get("*", value.get("content", "")))
    return str(value or "")


def _plain(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


class _TableReader(HTMLParser):
    """Collect table rows from the parsed wiki page without extra dependencies."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tables: list[list[list[str]]] = []
        self._table: list[list[str]] | None = None
        self._row: list[str] | None = None
        self._cell: list[str] | None = None

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "table":
            self._table = []
            self.tables.append(self._table)
        elif tag == "tr" and self._table is not None:
            self._row = []
        elif tag in {"td", "th"} and self._row is not None:
            self._cell = []
        elif tag == "br" and self._cell is not None:
            self._cell.append(" ")
        elif tag == "img" and self._cell is not None:
            alt = dict(attrs).get("alt", "")
            if alt:
                self._cell.append(alt)

    def handle_startendtag(self, tag: str, attrs) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if self._cell is not None:
            self._cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"td", "th"} and self._cell is not None and self._row is not None:
            self._row.append(_plain("".join(self._cell)))
            self._cell = None
        elif tag == "tr" and self._row is not None and self._table is not None:
            if any(self._row):
                self._table.append(self._row)
            self._row = None
        elif tag == "table":
            self._table = None
            self._row = None
            self._cell = None


def _extract_combos(html: str) -> list[dict]:
    parser = _TableReader()
    parser.feed(html)
    combos: list[dict] = []

    for table in parser.tables:
        if not table:
            continue
        header_row_index = next(
            (index for index, row in enumerate(table[:3]) if any("combo" in cell.casefold() for cell in row)),
            None,
        )
        if header_row_index is None:
            continue
        headers = [re.sub(r"[^a-z]+", "", cell.casefold()) for cell in table[header_row_index]]
        combo_col = next((i for i, header in enumerate(headers) if "combo" in header), 0)
        difficulty_col = next((i for i, header in enumerate(headers) if "difficult" in header), None)
        notes_col = next((i for i, header in enumerate(headers) if "note" in header), None)

        for row in table[header_row_index + 1:]:
            if not row or combo_col >= len(row):
                continue
            combo_text = _plain(row[combo_col])
            if not combo_text:
                continue
            combos.append({
                "combo_text": combo_text,
                "difficulty": row[difficulty_col] if difficulty_col is not None and difficulty_col < len(row) else "",
                "notes": row[notes_col] if notes_col is not None and notes_col < len(row) else "",
                "source_cells": row,
            })
    return combos


def _read_roster() -> dict[str, list[str]]:
    raw = json.loads(move_data_path().read_text(encoding="utf-8"))
    names = {
        "fruits": "Fruit",
        "swords": "Sword",
        "guns": "Gun",
        "fighting_styles": "Fighting Style",
    }
    return {
        category: [str(item["name"]) for item in raw.get("items", {}).get(category, {}).values()]
        for category in names
    }


def _fingerprint(roster: dict[str, list[str]]) -> str:
    stable = {category: sorted(_slug(name) for name in names) for category, names in sorted(roster.items())}
    return hashlib.sha256(json.dumps(stable, sort_keys=True).encode("utf-8")).hexdigest()


@dataclass(slots=True)
class ComboDumpResult:
    complete: bool
    skipped: bool
    combos: int
    completed_pages: int
    total_pages: int
    message: str


class WikiComboLibrary:
    """Downloads and caches every roster item's /Combos page once complete."""

    def __init__(self) -> None:
        self.path = combo_cache_path()
        self.session_headers = {"User-Agent": USER_AGENT, "Referer": WIKI_HOME}

    def _read_cache(self) -> dict:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, dict) and raw.get("schema_version") == SCHEMA_VERSION and isinstance(raw.get("items"), dict):
                return raw
        except (OSError, ValueError, TypeError, AttributeError):
            pass
        return {}

    def load_local(self) -> dict:
        """Return the saved combo snapshot for later engine use."""
        return self._read_cache()

    @staticmethod
    def _expected(roster: dict[str, list[str]]) -> list[tuple[str, str, str]]:
        return [
            (category, _slug(name), name)
            for category, names in roster.items()
            for name in names
        ]

    def is_complete(self, roster: dict[str, list[str]] | None = None) -> bool:
        roster = roster or _read_roster()
        cache = self._read_cache()
        if not cache.get("complete") or cache.get("roster_fingerprint") != _fingerprint(roster):
            return False
        pages = cache.get("items", {})
        for category, item_key, _name in self._expected(roster):
            entry = pages.get(category, {}).get(item_key, {})
            if entry.get("status") not in COMPLETE_PAGE_STATUSES:
                return False
        return True

    def _fetch_page(self, category: str, item_key: str, item_name: str) -> tuple[str, str, str, dict]:
        title = f"{item_name}/Combos"
        page_url = WIKI_HOME + quote(title.replace(" ", "_"), safe="/()'")
        try:
            response = requests.get(
                WIKI_API,
                params={
                    "action": "parse", "page": title, "prop": "wikitext|text",
                    "format": "json", "formatversion": 2,
                },
                headers=self.session_headers,
                timeout=(5, 18),
            )
            if response.status_code == 404:
                return category, item_key, item_name, {
                    "name": item_name, "page_url": page_url, "status": "not_found",
                    "combo_count": 0, "combos": [], "raw_wikitext": "",
                }
            response.raise_for_status()
            payload = response.json()
            error = payload.get("error") or {}
            if error:
                if error.get("code") in {"missingtitle", "invalidtitle"}:
                    status = "not_found"
                else:
                    status = "download_error"
                return category, item_key, item_name, {
                    "name": item_name, "page_url": page_url, "status": status,
                    "error": str(error.get("info", error.get("code", "Wiki API error"))),
                    "combo_count": 0, "combos": [], "raw_wikitext": "",
                }
            parsed = payload.get("parse") or {}
            if not isinstance(parsed, dict) or not parsed:
                raise ValueError("Wiki returned an empty parse result")
            wikitext = _as_text(parsed.get("wikitext"))
            html = _as_text(parsed.get("text"))
            combos = _extract_combos(html)
            return category, item_key, item_name, {
                "name": item_name,
                "page_url": page_url,
                "page_title": str(parsed.get("title") or title),
                "revision_id": parsed.get("revid"),
                "status": "downloaded" if combos else "no_combo_rows",
                "combo_count": len(combos),
                "combos": combos,
                "raw_wikitext": wikitext,
            }
        except requests.RequestException as error:
            return category, item_key, item_name, {
                "name": item_name, "page_url": page_url, "status": "download_error",
                "error": str(error), "combo_count": 0, "combos": [], "raw_wikitext": "",
            }
        except (ValueError, TypeError, KeyError) as error:
            return category, item_key, item_name, {
                "name": item_name, "page_url": page_url, "status": "parse_error",
                "error": str(error), "combo_count": 0, "combos": [], "raw_wikitext": "",
            }

    def _save(self, cache: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent, delete=False, suffix=".tmp") as temporary:
            json.dump(cache, temporary, ensure_ascii=False, indent=2)
            temp_path = Path(temporary.name)
        temp_path.replace(self.path)

    def download_if_needed(self, progress: Callable[[str, int], None]) -> ComboDumpResult:
        roster = _read_roster()
        expected = self._expected(roster)
        fingerprint = _fingerprint(roster)
        old = self._read_cache()

        if self.is_complete(roster):
            combo_count = sum(
                int(entry.get("combo_count", 0))
                for group in old.get("items", {}).values()
                for entry in group.values()
            )
            progress("Wiki combo pages already saved locally · skipping download", 100)
            return ComboDumpResult(True, True, combo_count, len(expected), len(expected), "Combo library cached · download skipped")

        items: dict[str, dict] = {category: {} for category in roster}
        old_items = old.get("items", {})
        pending: list[tuple[str, str, str]] = []
        for category, item_key, name in expected:
            existing = old_items.get(category, {}).get(item_key)
            if existing and existing.get("status") in COMPLETE_PAGE_STATUSES and existing.get("name") == name:
                items[category][item_key] = existing
            else:
                pending.append((category, item_key, name))

        progress(f"Downloading wiki combo pages · {len(pending)} pages need fetching", 0)
        total = len(expected)
        completed = sum(len(group) for group in items.values())
        saved_since_write = 0
        with ThreadPoolExecutor(max_workers=8) as pool:
            futures = {
                pool.submit(self._fetch_page, category, item_key, name): (category, item_key, name)
                for category, item_key, name in pending
            }
            for future in as_completed(futures):
                category, item_key, name = futures[future]
                try:
                    result_category, result_key, _result_name, entry = future.result()
                except Exception as error:
                    result_category, result_key = category, item_key
                    entry = {
                        "name": name,
                        "page_url": WIKI_HOME + quote(f"{name}/Combos".replace(" ", "_"), safe="/()'"),
                        "status": "download_error", "error": str(error),
                        "combo_count": 0, "combos": [], "raw_wikitext": "",
                    }
                items[result_category][result_key] = entry
                completed += 1
                saved_since_write += 1

                cache = self._make_cache(roster, fingerprint, items, complete=False)
                if saved_since_write >= 5:
                    self._save(cache)
                    saved_since_write = 0

                progress(
                    f"Downloading {name}/Combos · {completed} of {total} pages",
                    int(completed / max(1, total) * 100),
                )

        complete = all(
            items.get(category, {}).get(item_key, {}).get("status") in COMPLETE_PAGE_STATUSES
            for category, item_key, _name in expected
        )
        cache = self._make_cache(roster, fingerprint, items, complete=complete)
        self._save(cache)
        combo_count = sum(
            int(entry.get("combo_count", 0))
            for group in items.values()
            for entry in group.values()
        )
        if complete:
            message = f"Combo library saved · {combo_count} combos across {total} item pages"
        else:
            successful = sum(
                entry.get("status") in COMPLETE_PAGE_STATUSES
                for group in items.values()
                for entry in group.values()
            )
            message = f"Combo library partial · {successful}/{total} pages saved; failed pages will retry next launch"
        return ComboDumpResult(complete, False, combo_count, completed, total, message)

    @staticmethod
    def _make_cache(roster: dict[str, list[str]], fingerprint: str, items: dict, complete: bool) -> dict:
        return {
            "schema_version": SCHEMA_VERSION,
            "source": "Blox Fruits Wiki combo pages",
            "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
            "complete": complete,
            "roster_fingerprint": fingerprint,
            "roster_counts": {category: len(names) for category, names in roster.items()},
            "items": items,
        }
