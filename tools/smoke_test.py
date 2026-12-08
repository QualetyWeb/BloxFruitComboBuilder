"""Offline smoke test for the Documents data folder and combo engine.

Run from the project root:

    py tools/smoke_test.py
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def check_knock_away_rule() -> None:
    """After a move that throws the enemy away, the next move must grab.

    Exceptions: a max-stun projectile may follow anywhere, and any projectile
    may follow when it is the last move of the combo.
    """
    from bloxcombo.combo_engine import (
        MAX_STUN_STRENGTH,
        ComboMove,
        _followup_allowed,
        _is_grab,
        _route_transitions_allowed,
        build_combo_results,
    )

    def move(key: str, **traits) -> ComboMove:
        return ComboMove("Fruit", "test", "Test", key, traits)

    away = move("a", is_projecting_enemy_away=True)
    grab = move("g", can_catch_enemy_when_projected=True)
    dash = move("d", is_projecting_self={"bool": True, "is_phase_enemy": None})
    projectile = move("p", is_projectile=True, stun_strength=1, is_ender=True)
    max_stun_projectile = move("m", is_projectile=True, stun_strength=MAX_STUN_STRENGTH)

    assert _followup_allowed(away, grab), "a grabbing move must be allowed after a knock-away"
    assert not _followup_allowed(away, dash), "moving the player is not a grab"
    assert not _followup_allowed(away, projectile), "a projectile cannot continue a combo after a knock-away"
    assert _followup_allowed(away, projectile, following_is_last=True), "a projectile may end the combo"
    assert _followup_allowed(away, max_stun_projectile), "a max-stun projectile may follow a knock-away"
    assert _route_transitions_allowed([away, projectile])
    assert not _route_transitions_allowed([away, projectile, grab])

    # Regression: Godhuman C > Godhuman Z > Godhuman X was generated because
    # Godhuman Z moves the player. No generated route may break the rule.
    results = build_combo_results(
        {"Fruit": "Dough", "Sword": "Cursed Dual Katana", "Gun": "", "Fighting Style": "Godhuman"}
    )
    assert results["generated"], "no generated routes for the knock-away regression loadout"
    for suggestion in results["generated"]:
        moves = suggestion.moves
        for index in range(1, len(moves)):
            previous, following = moves[index - 1], moves[index]
            if previous.characteristics.get("is_projecting_enemy_away") is not True:
                continue
            traits = following.characteristics
            projectile_exception = traits.get("is_projectile") is True and (
                traits.get("stun_strength") == MAX_STUN_STRENGTH or index == len(moves) - 1
            )
            route = " > ".join(f"{m.item_name} {m.move_key.upper()}" for m in moves)
            assert _is_grab(following) or projectile_exception, f"knock-away rule broken in: {route}"
    print(f"knock-away rule: {len(results['generated'])} generated routes checked")


def main() -> int:
    data_dir = ROOT / "build" / "smoke-data"
    shutil.rmtree(data_dir, ignore_errors=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    os.environ["BLOXFRUITS_COMBO_DATA_DIR"] = str(data_dir)

    from bloxcombo.catalog import CatalogClient
    from bloxcombo.combo_engine import build_combo_results
    from bloxcombo.combo_library import WikiComboLibrary
    from bloxcombo.paths import ensure_user_data, move_data_path, user_data_dir

    assert ensure_user_data() == data_dir.resolve()
    assert (data_dir / "wiki_combos.json").is_file(), "missing seed file wiki_combos.json"

    # The engine reads the shipped data/move_characteristics.json and never
    # copies it into the data folder, from source or from the built app.
    shipped_move_data = ROOT / "data" / "move_characteristics.json"
    stale_copy = data_dir / "move_characteristics.json"
    assert move_data_path() == shipped_move_data, move_data_path()
    assert not stale_copy.exists(), "a second move file was seeded"

    sys.frozen = True
    try:
        ensure_user_data()
        assert not stale_copy.exists(), "the built app seeded a second move file"
        assert move_data_path() == shipped_move_data, move_data_path()
    finally:
        del sys.frozen

    # A copy left behind by an older install must not shadow the shipped file.
    stale_copy.write_text("{}", encoding="utf-8")
    assert move_data_path() == shipped_move_data, "a leftover copy shadowed the shipped move file"
    stale_copy.unlink()

    client = CatalogClient()
    items = client.load_local_catalog()
    assert len(items) == 107, len(items)
    assert client.manifest_path == data_dir / "catalog.json"
    assert client.asset_dir == data_dir / "icons"

    library = WikiComboLibrary()
    assert library.path == data_dir / "wiki_combos.json"
    assert library.is_complete(), "seeded combo cache should be complete"
    cache = library.load_local()
    pages = sum(len(group) for group in cache.get("items", {}).values())
    print(f"data folder: {user_data_dir()}")
    print(f"catalog items: {len(items)}")
    print(f"combo pages: {pages}")

    selected = {
        "Fruit": "Dough",
        "Sword": "Yama",
        "Gun": "Kabucha",
        "Fighting Style": "Godhuman",
    }
    results = build_combo_results(selected, "Fruit Main")
    total = len(results["wiki"]) + len(results["generated"]) + len(results["similar"])
    print(
        f"combo search: {len(results['wiki'])} wiki, "
        f"{len(results['generated'])} generated, "
        f"{len(results['similar'])} similar"
    )
    assert total > 0, "combo engine returned no results"

    check_knock_away_rule()

    print("files:", ", ".join(sorted(p.name for p in data_dir.iterdir())))
    print("SMOKE TEST PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
