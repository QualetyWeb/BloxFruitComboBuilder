"""Build the editable move-characteristics JSON from the app's current roster."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "bloxcombo" / "catalog.py"
OUTPUT_PATH = ROOT / "data" / "move_characteristics.json"


# Move keys and movement / transformation notes copied from the user's
# BloxFruitsData1.txt attachment. Keys are listed in the same order as the note.
FRUIT_MOVES = {
    "Rocket": ["z", "x", "c", "f"],
    "Spin": ["z", "f", "x", "c"],
    "Blade": ["z", "x", "c", "f"],
    "Spring": ["z", "x", "c", "f", "v"],
    "Bomb": ["z", "f", "x", "c", "v"],
    "Smoke": ["z", "f", "x", "c"],
    "Spike": ["z", "x", "c", "v"],
    "Flame": ["z", "f", "x", "c", "v"],
    "Ice": ["f", "z", "x", "c", "v"],
    "Sand": ["z", "f", "x", "c", "v"],
    "Dark": ["f", "z", "x", "c", "v"],
    "Eagle": ["z", "x", "c", "v", "f"],
    "Diamond": ["z", "x", "c", "v"],
    "Light": ["z", "f", "x", "c", "v"],
    "Rubber": ["z", "x", "f", "c", "v"],
    "Ghost": ["z", "x", "f", "c", "v"],
    "Magma": ["z", "f", "x", "c", "v"],
    "Quake": ["z", "x", "c", "v"],
    "Buddha": ["z", "x", "c", "v"],
    "Love": ["z", "x", "f", "c", "v"],
    "Creation": ["z", "f", "x", "c", "v"],
    "Spider": ["z", "f", "x", "c", "v"],
    "Sound": ["z", "x", "c", "f", "v"],
    "Phoenix": ["z", "f", "x", "c", "v"],
    "Portal": ["z", "x", "f", "c", "v"],
    "Lightning": ["z", "f", "x", "c", "v"],
    "Pain": ["z", "f", "x", "c", "v"],
    "Blizzard": ["z", "f", "x", "c", "v"],
    "Gravity": ["z", "f", "x", "c", "v"],
    "T-Rex": ["z", "x", "c", "f", "v"],
    "Mammoth": ["z", "x", "c", "f", "v"],
    "Dough": ["z", "f", "x", "c", "v"],
    "Shadow": ["z", "f", "x", "c", "v"],
    "Gas": ["z", "f", "x", "c", "v"],
    "Spirit": ["z", "f", "x", "c", "v"],
    "Venom": ["z", "f", "x", "c", "v"],
    "Yeti": ["z", "x", "c", "f", "v"],
    "Tiger": ["z", "x", "c", "f", "v"],
    "Magnet": ["z", "f", "x", "c", "v"],
    "Kitsune": ["z", "x", "c", "f", "v"],
    "Control": ["z", "f", "x", "c", "v"],
    "Dragon": ["z", "f", "x", "c", "v"],
}

FRUIT_MOVEMENT = {
    "Rocket": ["f"], "Spin": ["f"], "Blade": ["f"], "Spring": ["f"],
    "Bomb": ["f"], "Smoke": ["f"], "Flame": ["f"], "Ice": ["f"],
    "Sand": ["f"], "Dark": ["f"], "Eagle": ["f"], "Light": ["f"],
    "Rubber": ["f"], "Ghost": ["f"], "Magma": ["f"], "Love": ["f"],
    "Creation": ["f"], "Spider": ["f"], "Sound": ["f"], "Phoenix": ["f"],
    "Portal": ["f", "x", "v", "c"], "Lightning": ["f"], "Pain": ["f"],
    "Blizzard": ["f"], "Gravity": ["f"], "T-Rex": ["f"], "Mammoth": ["f"],
    "Dough": ["f"], "Shadow": ["f"], "Gas": ["f"], "Spirit": ["f"],
    "Venom": ["f"], "Dragon": ["f"],
}

FRUIT_TRANSFORMATIONS = {
    "Diamond": ["z"], "Rubber": ["v"], "Ghost": ["v"], "Buddha": ["z"],
    "T-Rex": ["v"], "Mammoth": ["v"], "Gas": ["v"], "Venom": ["v"],
    "Yeti": ["v"], "Tiger": ["v"], "Magnet": ["v"], "Kitsune": ["v"],
    "Control": ["v"], "Dragon": ["v"],
}

FRUIT_COMBO_EXCLUSIONS = {
    "Control": ["z", "v"],  # Domain activation / Domain-only move.
}

FRUIT_ENDER_ONLY = {"Creation": ["v"]}

FIGHTING_STYLE_MOVES = {
    "Combat": ["z", "x"],
    "Dark Step": ["z", "x", "c", "v"],
    "Death Step": ["z", "x", "c", "v"],
}


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.casefold()).strip("_")


def read_catalog() -> dict[str, list[str]]:
    tree = ast.parse(CATALOG_PATH.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", None) == "SEED_CATALOG":
            return ast.literal_eval(node.value)
    raise RuntimeError("SEED_CATALOG was not found in bloxcombo/catalog.py")


def move_record(category: str, item: str, key: str) -> dict:
    is_fruit = category == "Fruit"
    movement = key in FRUIT_MOVEMENT.get(item, []) if is_fruit else None
    transformation = key in FRUIT_TRANSFORMATIONS.get(item, []) if is_fruit else False
    excluded_by_user = is_fruit and key in FRUIT_COMBO_EXCLUSIONS.get(item, [])
    ender_only = is_fruit and key in FRUIT_ENDER_ONLY.get(item, [])
    setup_move = category == "Fighting Style" and item in {"Dark Step", "Death Step"} and key == "v"

    if is_fruit:
        combo_viable = not movement and not transformation and not excluded_by_user
        projection = True if movement else None
        if item == "Tiger" and key == "f":
            # The note says Tiger has no movement move, but the user's prose
            # separately cites Tiger F as self-projecting. Preserve both facts.
            projection = True
            combo_viable = True
            status = "needs_review"
            notes = "Attachment says this fruit has no movement move; request text cites Tiger F as self-projecting."
        else:
            status = "user_notes_applied"
            notes = "Listed as a movement move in the supplied attachment; excluded from combo generation regardless of incidental damage." if movement else None
    else:
        combo_viable = not setup_move
        projection = None
        status = "needs_characterization"
        notes = ""

    record = {
        "display_name": None,
        "is_combo_viable": combo_viable,
        "is_kenbreaking": None,
        "ken_break_count": None,
        "is_starter": None,
        "is_extender": None,
        "is_ender": None,
        "stun_strength": None,
        "can_catch_enemy_when_projected": None,
        "is_special": {
            "enabled": None,
            "behavior": None,
            "required_followup_input": None,
            "required_turn_degrees": None,
        },
        "is_projecting_self": {
            "bool": projection,
            "is_phase_enemy": None,
        },
        "is_projecting_enemy_away": None,
        "is_projecting_enemy_closer": None,
        "is_projectile": False if projection else None,
        "can_hit_airborne": None,
        "requires_grounded_target": None,
        "is_movement": movement,
        "is_transformation": transformation,
        "is_setup_move": True if setup_move else None,
        "is_multi_hit": None,
        "requires_aim": None,
        "is_holdable": False,
        "startup_time_seconds": None,
        "recovery_time_seconds": None,
        "followup_window_seconds": None,
        "data_status": status,
        "notes": notes,
    }

    if category == "Sword" and item == "Cursed Dual Katana" and key == "z":
        record.update({
            "display_name": "Revolving Ravager",
            "is_combo_viable": True,
            "is_kenbreaking": False,
            "ken_break_count": 0,
            "is_starter": False,
            "is_extender": True,
            "stun_strength": 3,
            "is_special": {
                "enabled": False,
                "behavior": None,
                "required_followup_input": None,
                "required_turn_degrees": None,
            },
            "is_projecting_self": {"bool": False, "is_phase_enemy": None},
            "is_projecting_enemy_away": False,
            "is_projecting_enemy_closer": True,
            "is_projectile": True,
            "can_hit_airborne": True,
            "requires_grounded_target": False,
            "is_movement": False,
            "is_setup_move": False,
            "is_multi_hit": True,
            "requires_aim": True,
            "is_holdable": False,
            "data_status": "user_confirmed_partial",
            "notes": "User correction: CDK Z does not break Ken. On tap it throws a vortex that can trap a target after Ken has been broken, holding them for about 1–2 seconds; the midpoint estimate is recorded as 1.5 seconds. Held variants are excluded from combo routes. The follow-up window remains unknown.",
        })
    if ender_only:
        record.update({"is_starter": False, "is_extender": False, "is_ender": True})
        record["notes"] = "User rule: Creation V may be used only as a combo ender; never as a starter or extender."
        record["data_status"] = "user_confirmed_partial"
    return record


def main() -> None:
    roster = read_catalog()
    try:
        existing = json.loads(OUTPUT_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        existing = {}

    item_categories: dict[str, dict] = {
        "fruits": {}, "swords": {}, "guns": {}, "fighting_styles": {},
    }
    category_key = {
        "Fruit": "fruits", "Sword": "swords", "Gun": "guns",
        "Fighting Style": "fighting_styles",
    }

    for category, names in roster.items():
        for item in names:
            if category == "Fruit":
                keys = FRUIT_MOVES[item]
            elif category == "Fighting Style":
                keys = FIGHTING_STYLE_MOVES.get(item, ["z", "x", "c"])
            else:
                keys = ["z", "x"]
            group_key = category_key[category]
            old_item = existing.get("items", {}).get(group_key, {}).get(slug(item), {})
            old_moves = old_item.get("moves", {}) if isinstance(old_item, dict) else {}
            moves = {
                key: old_moves.get(key, move_record(category, item, key))
                for key in keys
            }
            # Characterization is hand researched and must survive regeneration.
            for record in moves.values():
                record["is_holdable"] = False
            item_record = dict(old_item) if isinstance(old_item, dict) else {}
            item_record.update({
                "name": item,
                "availability": "obtainable",
                "source_url": "https://blox-fruits.fandom.com/wiki/" + item.replace(" ", "_"),
                "moves": moves,
            })
            item_categories[group_key][slug(item)] = item_record

    default_metadata = {
        "game": "Blox Fruits",
        "purpose": "Combo move characterization data",
        "status": "in_progress",
        "null_semantics": "Unknown or not yet measured; null is not false.",
        "move_slot_source": "BloxFruitsData1.txt",
        "move_exclusion_rule": "Every move listed as a movement move in the supplied attachment is excluded from combo generation, even if it can deal damage. Transformation and user-specific exclusions also apply.",
        "move_damage_policy": "Attachment-listed movement moves remain unusable in combos even if they deal damage. Magnet F is an explicit user-confirmed exception because it is an attack, not a movement move.",
        "characterized_fields": "Move slots, movement/transformation exclusions, Ken-break flags and counts, selected move names and conditions, user-confirmed Magnet mechanics, and positive roles observed in the saved combo archive. Other mechanics remain null until characterized.",
        "additional_fields": "ken_break_count records direct Ken/Instinct breaks only: 1 for a break and 0 for a nonbreaking move. Dodge drain without a direct break is irrelevant. can_hit_airborne and requires_grounded_target capture vertical hit restrictions.",
        "special_field_guide": "is_special.enabled is a boolean; behavior is a short description; required_followup_input and required_turn_degrees describe the input needed to continue.",
        "source_wiki": "https://blox-fruits.fandom.com/wiki/Blox_Fruits",
        "ken_break_source_url": "https://blox-fruits.fandom.com/wiki/Instinct/Break",
        "combo_role_source": "data/wiki_combos.json",
        "characterization_policy": {
            "fruit_state": "Awakened moves only where awakenings exist; fruit form transformations are excluded, with the explicit Creation V ender-only exception.",
            "control_state": "Control Base Mode only. Z Domain activation and V Domain-only move are excluded; X/C/F remain available.",
            "hold_inputs": "Held variants are excluded from combo routes; is_holdable is false for the engine.",
            "starter_rule": "A combo starter must directly break Ken/Instinct. Nonbreaking moves can only be used after a combo has started.",
            "ken_break_count": "Count only direct Ken/Instinct breaks: temporary breaks count as one; dodge drain without a break counts as zero.",
            "unlisted_ken_moves": "Moves omitted from the consulted Instinct/Break chart are recorded as nonbreaking, per user decision.",
            "movement_slots": "Every move marked as a movement move in BloxFruitsData1.txt is non-viable for combos regardless of incidental damage; explicit user exceptions take precedence.",
            "creation_v": "Creation V is combo-viable only as an ender; it cannot start or extend a combo.",
            "sword_versions": "Use V2 as the default state for upgradeable swords; where mechanics differ, keep a nested variants.v1 record. Pole forms remain separate catalog items.",
            "combo_roles": "Positive roles are inferred from observed order in the saved community combo corpus; absence of an observed role remains unknown.",
            "is_projectile": "is_projectile means the move shoots a projectile; self projection is recorded separately in is_projecting_self.",
        },
    }
    metadata = {**default_metadata, **existing.get("metadata", {})}
    metadata["characterization_policy"] = {
        **default_metadata["characterization_policy"],
        **existing.get("metadata", {}).get("characterization_policy", {}),
    }
    document = {
        "schema_version": 1,
        "metadata": metadata,
        "items": item_categories,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total_items = sum(len(group) for group in item_categories.values())
    total_moves = sum(len(item["moves"]) for group in item_categories.values() for item in group.values())
    print(f"Wrote {total_items} items and {total_moves} moves to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
