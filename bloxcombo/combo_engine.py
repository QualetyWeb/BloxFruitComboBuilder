"""First-pass combo search over characterized moves and saved wiki examples.

The generated routes are candidates, not simulated proofs of hit timing. The
current move file leaves most timing and positional fields unknown, so those
steps are surfaced as unverified in the UI.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .paths import combo_cache_path, move_data_path


MIN_COMBO_LENGTH = 6

CATEGORY_GROUP = {
    "Fruit": "fruits",
    "Sword": "swords",
    "Gun": "guns",
    "Fighting Style": "fighting_styles",
}
GROUP_CATEGORY = {value: key for key, value in CATEGORY_GROUP.items()}
STUN_STRENGTH_NAMES = {0: "No", 1: "Low", 2: "Medium", 3: "High"}
# Boundary values belong to the higher strength band: 0.6s is Medium,
# and 1.5s is High, matching the user's tier definitions.
STUN_STRENGTH_SECONDS = {1: (0.2, 0.6), 2: (0.6, 1.5), 3: (1.5, 10.0)}
MAX_STUN_STRENGTH = max(STUN_STRENGTH_NAMES)

# Main-build policies applied by the route search. Sword/Gun builds require
# both weapon moves and two melee (fighting-style) moves. Fruit builds require
# two melee moves and 2–4 fruit moves; auxiliary sword/gun use is preferred.
MAIN_MODE_RULES = {
    "Fruit Main": {
        "focus_category": "fruits",
        "minimum_fighting_style_moves": 2,
        "preferred_fighting_style_moves": 3,
        "minimum_focus_moves": 2,
        "maximum_focus_moves": 4,
        "preferred_sword_moves": (1, 2),
        "preferred_gun_moves": (1, 1),
    },
    "Sword Main": {
        "focus_category": "swords",
        "minimum_fighting_style_moves": 2,
        "preferred_fighting_style_moves": 3,
        "required_focus_keys": ("z", "x"),
    },
    "Gun Main": {
        "focus_category": "guns",
        "minimum_fighting_style_moves": 2,
        "preferred_fighting_style_moves": 3,
        "required_focus_keys": ("z", "x"),
    },
}


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.casefold()).strip("_")


@dataclass(frozen=True, slots=True)
class ComboMove:
    category: str
    item_key: str
    item_name: str
    move_key: str
    characteristics: dict[str, Any] = field(compare=False, hash=False, repr=False)

    @property
    def identity(self) -> tuple[str, str, str]:
        return self.category, self.item_key, self.move_key


@dataclass(slots=True)
class ComboSuggestion:
    kind: str
    moves: list[ComboMove]
    title: str
    difficulty: str = ""
    item_switches: int | None = None
    notes: str = ""
    raw_text: str = ""
    source_urls: list[str] = field(default_factory=list)
    explanation: str = ""
    transition_notes: list[str] = field(default_factory=list)
    substitutions: list[str] = field(default_factory=list)
    score: float = 0.0

    @property
    def sequence_key(self) -> tuple[tuple[str, str, str], ...]:
        return tuple(move.identity for move in self.moves)

    @property
    def used_items(self) -> set[tuple[str, str]]:
        return {(CATEGORY_GROUP[move.category], move.item_key) for move in self.moves}


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as source:
        value = json.load(source)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path.name}")
    return value


def _name_records(move_data: dict[str, Any]) -> dict[tuple[str, str], str]:
    result: dict[tuple[str, str], str] = {}
    for group, items in move_data.get("items", {}).items():
        category = GROUP_CATEGORY.get(group)
        if not category or not isinstance(items, dict):
            continue
        for key, item in items.items():
            if isinstance(item, dict):
                result[(category, key)] = str(item.get("name") or key.replace("_", " ").title())
    return result


def _aliases(move_data: dict[str, Any]) -> tuple[re.Pattern[str], dict[str, tuple[str, str]]]:
    aliases: dict[str, tuple[str, str]] = {}
    for group, items in move_data.get("items", {}).items():
        category = GROUP_CATEGORY.get(group)
        if not category or not isinstance(items, dict):
            continue
        for key, item in items.items():
            if isinstance(item, dict) and item.get("name"):
                aliases[str(item["name"])] = (category, key)

    # Common shorthand and historical names found in the wiki combo tables.
    extra_aliases = {
        "GH": ("Fighting Style", "godhuman"),
        "God Human": ("Fighting Style", "godhuman"),
        "CDK": ("Sword", "cursed_dual_katana"),
        "Cursed Dual Katana": ("Sword", "cursed_dual_katana"),
        "TTK": ("Sword", "true_triple_katana"),
        "Sanguine": ("Fighting Style", "sanguine_art"),
        "Sang": ("Fighting Style", "sanguine_art"),
        "Sharkman": ("Fighting Style", "sharkman_karate"),
        "Electric": ("Fighting Style", "electric_claw"),
        "Soul Guitar": ("Gun", "skull_guitar"),
        "Foxlamp": ("Sword", "fox_lamp"),
        "Pole V2": ("Sword", "pole_2nd_form"),
    }
    available = set(_name_records(move_data))
    for alias, target in extra_aliases.items():
        group = CATEGORY_GROUP.get(target[0])
        item_key = target[1]
        if group and item_key in move_data.get("items", {}).get(group, {}) and (target[0], item_key) in available:
            aliases[alias] = target

    # Prefer longer names so "Spikey Trident" does not resolve as "Trident".
    pattern = re.compile(
        r"(?<![A-Za-z0-9])(?:" + "|".join(re.escape(name) for name in sorted(aliases, key=len, reverse=True)) + r")(?![A-Za-z0-9])",
        re.IGNORECASE,
    )
    lookup = {name.casefold(): target for name, target in aliases.items()}
    return pattern, lookup


def _parse_wiki_moves(
    text: str,
    move_data: dict[str, Any],
    item_names: dict[tuple[str, str], str],
    alias_pattern: re.Pattern[str],
    alias_lookup: dict[str, tuple[str, str]],
) -> list[ComboMove]:
    """Read item/key references, including inherited item names like `C, Z`."""
    if not text:
        return []

    # Slash/OR endings are alternatives in many wiki rows. Keep the first
    # route so they are not incorrectly shown as consecutive presses. A slash
    # directly between two item names ("Skull Guitar/Venom Bow [X]") is kept
    # as an item alternative and resolved to its first name below.
    key_pattern = re.compile(r"(?<![A-Za-z0-9])\[?\s*([ZXCVF])\s*\]?(?![A-Za-z0-9])", re.IGNORECASE)
    for separator in re.finditer(r"/|(?<!\w)OR(?!\w)", text):
        aliases_before = list(alias_pattern.finditer(text, 0, separator.start()))
        if not aliases_before:
            text = text[:separator.start()]
            break
        last_alias = aliases_before[-1]
        if key_pattern.search(text, last_alias.end(), separator.start()):
            text = text[:separator.start()]
            break

    tokens: list[tuple[int, int, str, object]] = []
    for match in alias_pattern.finditer(text):
        target = alias_lookup.get(match.group(0).casefold())
        if target:
            tokens.append((match.start(), match.end(), "item", target))
    for match in key_pattern.finditer(text):
        tokens.append((match.start(), match.end(), "move", match.group(1).casefold()))
    tokens.sort(key=lambda token: (token[0], 0 if token[2] == "item" else 1))

    current_item: tuple[str, str] | None = None
    pending_item: tuple[str, str] | None = None
    result: list[ComboMove] = []
    for _start, _end, token_type, token_value in tokens:
        if token_type == "item":
            target = token_value
            if pending_item is None:
                pending_item = target  # type: ignore[assignment]
            # Two names before a move are usually alternatives (e.g. `A/B X`).
            continue

        if pending_item is not None:
            current_item = pending_item
            pending_item = None
        if current_item is None:
            continue
        category, item_key = current_item
        group = CATEGORY_GROUP.get(category)
        item = move_data.get("items", {}).get(group, {}).get(item_key, {})
        move_key = str(token_value)
        move = item.get("moves", {}).get(move_key)
        if not isinstance(move, dict):
            continue
        result.append(ComboMove(
            category=category,
            item_key=item_key,
            item_name=item_names.get(current_item, item.get("name", item_key.replace("_", " ").title())),
            move_key=move_key,
            characteristics=move,
        ))
    return result


def _source_combos(
    wiki_data: dict[str, Any],
    move_data: dict[str, Any],
    item_names: dict[tuple[str, str], str],
) -> list[ComboSuggestion]:
    alias_pattern, alias_lookup = _aliases(move_data)
    unique: dict[tuple[tuple[str, str, str], ...], ComboSuggestion] = {}
    for group, items in wiki_data.get("items", {}).items():
        if not isinstance(items, dict):
            continue
        for entry in items.values():
            if not isinstance(entry, dict):
                continue
            source_url = str(entry.get("page_url") or "")
            for row in entry.get("combos", []):
                if not isinstance(row, dict):
                    continue
                raw_text = str(row.get("combo_text") or "").strip()
                moves = _parse_wiki_moves(raw_text, move_data, item_names, alias_pattern, alias_lookup)
                used = {(move.category, move.item_key) for move in moves}
                if len(used) < 2 or len(moves) < MIN_COMBO_LENGTH:
                    continue
                key = tuple(move.identity for move in moves)
                existing = unique.get(key)
                if existing:
                    if source_url and source_url not in existing.source_urls:
                        existing.source_urls.append(source_url)
                    note = str(row.get("notes") or "").strip()
                    if note and note not in existing.notes:
                        existing.notes = (existing.notes + "\n\n" + note).strip()
                    difficulty = str(row.get("difficulty") or "").strip()
                    if difficulty and difficulty not in existing.difficulty:
                        existing.difficulty = " / ".join(part for part in (existing.difficulty, difficulty) if part)
                    continue
                unique[key] = ComboSuggestion(
                    kind="wiki",
                    moves=moves,
                    title="Wiki combo",
                    difficulty=str(row.get("difficulty") or ""),
                    notes=str(row.get("notes") or ""),
                    raw_text=raw_text,
                    source_urls=[source_url] if source_url else [],
                    explanation="Archived combo from the Blox Fruits Wiki. The original route is shown as published.",
                )
    return list(unique.values())


def _selected_ids(selected: dict[str, str]) -> set[tuple[str, str]]:
    return {
        (category, _slug(name))
        for label, name in selected.items()
        if name and (category := CATEGORY_GROUP.get(label))
    }


def _count_selected_moves(moves: list[ComboMove], selected: dict[str, str], group: str) -> int:
    item_key = next((key for category, key in _selected_ids(selected) if category == group), None)
    if item_key is None:
        return 0
    category_label = GROUP_CATEGORY[group]
    return sum(move.category == category_label and move.item_key == item_key for move in moves)


def _main_mode_matches(moves: list[ComboMove], selected: dict[str, str], main_mode: str | None) -> bool:
    if not main_mode:
        return True
    rules = MAIN_MODE_RULES.get(main_mode)
    if not rules:
        return True

    focus_group = rules["focus_category"]
    focus_key = next((key for category, key in _selected_ids(selected) if category == focus_group), None)
    style_moves = _count_selected_moves(moves, selected, "fighting_styles")
    if focus_key is None or style_moves < rules["minimum_fighting_style_moves"]:
        return False

    focus_moves = [
        move for move in moves
        if CATEGORY_GROUP[move.category] == focus_group and move.item_key == focus_key
    ]
    if "required_focus_keys" in rules:
        return set(rules["required_focus_keys"]).issubset({move.move_key for move in focus_moves})

    return rules["minimum_focus_moves"] <= len(focus_moves) <= rules["maximum_focus_moves"]


def _projects_enemy(move: ComboMove) -> bool:
    return any(
        move.characteristics.get(field) is True
        for field in ("is_projecting_enemy_away", "is_projecting_enemy_closer")
    )


def _is_grab(move: ComboMove) -> bool:
    """A grabbing move can reach an enemy that the previous move threw away."""
    return move.characteristics.get("can_catch_enemy_when_projected") is True


def _followup_allowed(
    previous: ComboMove,
    following: ComboMove,
    following_is_last: bool = False,
) -> bool:
    """Whether ``following`` may come directly after ``previous``.

    After a move that projects the enemy away, the next move must be a
    grabbing move. The only exceptions are projectiles: one with maximum stun
    may follow anywhere, and any projectile may follow when it is the last
    move of the combo (``following_is_last``).
    """
    blocked = previous.characteristics.get("blocked_followups", [])
    following_identity = (
        CATEGORY_GROUP[following.category],
        following.item_key,
        following.move_key,
    )
    if isinstance(blocked, list) and any(
        isinstance(rule, dict)
        and (
            rule.get("item_group"),
            rule.get("item_key"),
            rule.get("move_key"),
        ) == following_identity
        for rule in blocked
    ):
        return False

    follower = following.characteristics
    is_projectile = follower.get("is_projectile") is True

    if previous.characteristics.get("is_projecting_enemy_away") is True:
        # The enemy has been thrown out of reach. Moving the player forward is
        # not enough (Godhuman C > Godhuman Z does not connect): the next move
        # has to grab, whatever item it belongs to.
        if _is_grab(following):
            return True
        if is_projectile and (
            follower.get("stun_strength") == MAX_STUN_STRENGTH or following_is_last
        ):
            return True
        return False

    if _projects_enemy(previous):
        # The enemy was pulled closer rather than thrown away.
        if following.category == "Gun" and not _is_grab(previous):
            # A gun follow-up needs the prior move to have caught the
            # displaced enemy back into range first.
            return False
        if is_projectile and follower.get("is_ender") is not True:
            # Projectiles can finish a route after enemy displacement, but
            # should not be used to continue it from the resulting distance.
            return False
    return True


def _previous_stun_requirement_met(move: ComboMove, previous: ComboMove | None) -> bool:
    minimum_strength = move.characteristics.get("extender_requires_previous_stun_strength")
    if minimum_strength is None:
        return True
    if previous is None:
        return False
    previous_strength = previous.characteristics.get("stun_strength")
    return previous_strength is not None and previous_strength >= minimum_strength


def _can_extend(state: _SearchState) -> bool:
    if state.must_end:
        return False
    last = state.moves[-1]
    if last.characteristics.get("is_extender") is False:
        return False
    previous = state.moves[-2] if len(state.moves) > 1 else None
    return _previous_stun_requirement_met(last, previous)


def _route_transitions_allowed(moves: list[ComboMove]) -> bool:
    for index in range(1, len(moves)):
        previous = moves[index - 1]
        following = moves[index]
        if not _followup_allowed(previous, following, index == len(moves) - 1):
            return False
        earlier = moves[index - 2] if index > 1 else None
        if not _previous_stun_requirement_met(previous, earlier):
            return False
    return True


def _wiki_matches(
    source_combos: list[ComboSuggestion],
    selected: dict[str, str],
    main_mode: str | None = None,
) -> tuple[list[ComboSuggestion], list[ComboSuggestion]]:
    equipped = _selected_ids(selected)
    wiki_matches: list[ComboSuggestion] = []
    similar: list[ComboSuggestion] = []
    selected_fruit = next((item for category, item in equipped if category == "fruits"), None)
    selected_style = next((item for category, item in equipped if category == "fighting_styles"), None)

    for source in source_combos:
        if not _route_transitions_allowed(source.moves):
            continue
        used = source.used_items
        if len(used) < 2:
            continue
        if used.issubset(equipped):
            suggestion = _copy_suggestion(source, kind="wiki")
            suggestion.title = "Wiki combo"
            profile_matches = _main_mode_matches(suggestion.moves, selected, main_mode)
            excluded_moves = [
                move for move in suggestion.moves
                if move.characteristics.get("is_combo_viable") is not True
            ]
            if excluded_moves:
                excluded = ", ".join(dict.fromkeys(
                    f"{move.item_name} {move.move_key.upper()}" for move in excluded_moves
                ))
                suggestion.explanation = (
                    "The wiki route matches your selected items, but includes move(s) marked unusable by your current rules: "
                    + excluded + ". Shown as a source reference; generated routes filter them out."
                )
            elif re.search(r"\bhold(?:ing)?\b", suggestion.raw_text, re.IGNORECASE):
                suggestion.explanation = (
                    "The wiki route matches your selected items. The original text includes held inputs, which are excluded from generated routes."
                )
            else:
                suggestion.explanation = (
                    "The wiki route matches your selected items and uses moves currently marked combo-viable. "
                    "Its individual timing and connections have not been independently validated."
                )
            if main_mode and not profile_matches:
                suggestion.explanation += f" It does not meet the selected {main_mode} move-count rules; shown as a wiki reference."
            elif main_mode:
                suggestion.explanation += f" It meets the selected {main_mode} move-count rules."
            suggestion.score = (
                (1000.0 if main_mode and profile_matches else 0.0)
                + (10.0 if selected_style and ("fighting_styles", selected_style) in used else 0.0)
                + (4.0 if selected_fruit and ("fruits", selected_fruit) in used else 0.0)
                + min(4, len(used))
                - len(suggestion.moves) * 0.05
            )
            wiki_matches.append(suggestion)
            continue

        # The similar section is intentionally narrow: same chosen fruit and
        # style, with a different sword and/or gun. Other fruits/styles do not qualify.
        if not selected_fruit or not selected_style:
            continue
        if ("fruits", selected_fruit) not in used or ("fighting_styles", selected_style) not in used:
            continue
        if any(category in {"fruits", "fighting_styles"} and (category, key) not in equipped for category, key in used):
            continue
        extras = used - equipped
        if not extras or any(category not in {"swords", "guns"} for category, _key in extras):
            continue
        if any(
            sum(1 for used_category, _key in used if used_category == category) > 1
            for category in {"swords", "guns"}
        ):
            continue
        suggestion = _copy_suggestion(source, kind="similar")
        suggestion.title = "Similar wiki combo"
        suggestion.explanation = "Uses your selected fruit and fighting style, but needs a different sword or gun."
        profile_matches = _main_mode_matches(suggestion.moves, selected, main_mode)
        if main_mode and not profile_matches:
            suggestion.explanation += f" It does not meet the selected {main_mode} move-count rules; shown as a reference only."
        elif main_mode:
            suggestion.explanation += f" It meets the selected {main_mode} move-count rules."
        suggestion.substitutions = [
            f"{GROUP_CATEGORY.get(category, category)}: {name}"
            for category, key in sorted(extras)
            if (name := _item_name(source.moves, category, key))
        ]
        similar.append(suggestion)
    if main_mode:
        wiki_matches.sort(key=lambda suggestion: (-suggestion.score, -len(suggestion.moves), suggestion.raw_text.casefold()))
        similar.sort(key=lambda suggestion: (_main_mode_matches(suggestion.moves, selected, main_mode) is False, -len(suggestion.moves), suggestion.raw_text.casefold()))
    else:
        wiki_matches.sort(key=lambda suggestion: (-len(suggestion.moves), -suggestion.score, suggestion.raw_text.casefold()))
        similar.sort(key=lambda suggestion: (-len(suggestion.moves), suggestion.raw_text.casefold()))
    return wiki_matches, similar


def _difficulty_bands(difficulty: str) -> tuple[str, ...]:
    """Normalize wiki labels, allowing easy/medium hybrids in either bucket."""
    label = re.sub(r"[^a-z]+", " ", difficulty.casefold()).strip()
    if not label or label in {"tba", "na", "n a", "unknown"}:
        return ()

    # The final quota accepts hard, medium-hard, very hard, super hard, etc.
    if re.search(r"\bhard\b|\binsan\w*\b|\bimpossible\b|\bdifficult\b", label):
        return ("hard",)
    if "extreme" in label and "easy" not in label:
        return ("hard",)
    has_medium = bool(re.search(r"\bmedium\b|\bmoderate\w*\b|\bmid\b|\bmed\b|\bnormal\b", label))
    has_easy = bool(re.search(r"\beasy\b", label))
    if has_easy and has_medium:
        return ("easy", "medium")
    if has_medium:
        return ("medium",)
    if has_easy:
        return ("easy",)
    return ()


def _limit_wiki_suggestions(
    wiki: list[ComboSuggestion],
    similar: list[ComboSuggestion],
    selected: dict[str, str],
    main_mode: str | None,
) -> tuple[list[ComboSuggestion], list[ComboSuggestion]]:
    """Keep up to 3 easy, 3 medium, and 2 hard-or-harder wiki routes total."""
    quotas = {"easy": 3, "medium": 3, "hard": 2}
    tagged = [
        (suggestion, False, index)
        for index, suggestion in enumerate(wiki)
    ] + [
        (suggestion, True, index)
        for index, suggestion in enumerate(similar)
    ]
    selected_sequences: set[tuple[tuple[str, str, str], ...]] = set()
    for band, quota in quotas.items():
        selected_in_band = 0
        candidates = [entry for entry in tagged if band in _difficulty_bands(entry[0].difficulty)]
        candidates.sort(key=lambda entry: (
            not _main_mode_matches(entry[0].moves, selected, main_mode),
            entry[1],
            len(_difficulty_bands(entry[0].difficulty)) > 1,
            entry[2],
        ))
        for suggestion, _is_similar, _index in candidates:
            sequence = suggestion.sequence_key
            if sequence in selected_sequences:
                continue
            selected_sequences.add(sequence)
            selected_in_band += 1
            if selected_in_band >= quota:
                break

    return (
        [suggestion for suggestion in wiki if suggestion.sequence_key in selected_sequences],
        [suggestion for suggestion in similar if suggestion.sequence_key in selected_sequences],
    )


def _item_name(moves: list[ComboMove], category: str, item_key: str) -> str:
    category_label = GROUP_CATEGORY.get(category, category)
    return next((move.item_name for move in moves if move.category == category_label and move.item_key == item_key), "")


def _copy_suggestion(source: ComboSuggestion, kind: str) -> ComboSuggestion:
    return ComboSuggestion(
        kind=kind,
        moves=list(source.moves),
        title=source.title,
        difficulty=source.difficulty,
        item_switches=source.item_switches,
        notes=source.notes,
        raw_text=source.raw_text,
        source_urls=list(source.source_urls),
        explanation=source.explanation,
        transition_notes=list(source.transition_notes),
        substitutions=list(source.substitutions),
        score=source.score,
    )


@dataclass(slots=True)
class _SearchState:
    moves: list[ComboMove]
    used_moves: frozenset[tuple[str, str, str]]
    used_items: frozenset[tuple[str, str]]
    uncertain_steps: int = 0
    # True when the last move is only legal as the final move of the combo
    # (a projectile after a knock-away), so the route cannot be extended.
    must_end: bool = False


def _near_duplicate(left: _SearchState, right: _SearchState) -> bool:
    """Treat same-opener routes with almost the same sequence as one idea."""
    left_sequence = [move.identity for move in left.moves]
    right_sequence = [move.identity for move in right.moves]
    if not left_sequence or not right_sequence or left_sequence[0] != right_sequence[0]:
        return False

    shared_prefix = 0
    for left_move, right_move in zip(left_sequence, right_sequence):
        if left_move != right_move:
            break
        shared_prefix += 1
    overlap = len(set(left_sequence) & set(right_sequence)) / max(1, min(len(left_sequence), len(right_sequence)))
    prefix_threshold = max(3, int(min(len(left_sequence), len(right_sequence)) * 0.6))
    return shared_prefix >= prefix_threshold or overlap >= 0.8


def _item_switch_count(moves: list[ComboMove]) -> int:
    """Count each change of equipped item between adjacent combo moves."""
    return sum(
        (previous.category, previous.item_key) != (following.category, following.item_key)
        for previous, following in zip(moves, moves[1:])
    )


def _switch_difficulty(switches: int) -> str:
    if switches <= 2:
        return "Easy"
    if switches <= 5:
        return "Medium"
    return "Hard"


def _difficulty_order(difficulty: str) -> int:
    return {"Easy": 0, "Medium": 1, "Hard": 2}.get(difficulty, 3)


def _state_score(
    state: _SearchState,
    selected_style: tuple[str, str] | None,
    main_mode: str | None,
    selected: dict[str, str],
) -> float:
    score = len(state.used_items) * 5.0 - len(state.moves) * 0.35 - state.uncertain_steps * 1.25
    if selected_style and selected_style in state.used_items:
        score += 12.0
    if state.moves and state.moves[-1].characteristics.get("is_ender") is True:
        score += 12.0
    opener_role = state.moves[0].characteristics.get("is_starter")
    score += 2.0 if opener_role is True else (-2.0 if opener_role is None else 0.0)
    for index, move in enumerate(state.moves):
        previous = state.moves[index - 1] if index > 0 else None
        if (
            move.characteristics.get("is_extender") is True
            and _previous_stun_requirement_met(move, previous)
        ):
            score += 1.5
        stun_strength = move.characteristics.get("stun_strength")
        if stun_strength in {1, 2, 3}:
            score += stun_strength * 0.5
    if main_mode in MAIN_MODE_RULES:
        rules = MAIN_MODE_RULES[main_mode]
        focus_count = _count_selected_moves(state.moves, selected, rules["focus_category"])
        style_count = _count_selected_moves(state.moves, selected, "fighting_styles")
        score += focus_count * (2.0 if main_mode == "Fruit Main" else 3.0)
        if style_count >= rules["preferred_fighting_style_moves"]:
            score += 5.0
        elif style_count >= rules["minimum_fighting_style_moves"]:
            score += 2.0
        if main_mode == "Fruit Main":
            sword_count = _count_selected_moves(state.moves, selected, "swords")
            gun_count = _count_selected_moves(state.moves, selected, "guns")
            if rules["preferred_sword_moves"][0] <= sword_count <= rules["preferred_sword_moves"][1]:
                score += 2.0
            if gun_count == rules["preferred_gun_moves"][0]:
                score += 1.5
        elif main_mode in {"Sword Main", "Gun Main"}:
            focus_group = rules["focus_category"]
            focus_item = next((key for group, key in _selected_ids(selected) if group == focus_group), None)
            used_focus_keys = {
                move.move_key for move in state.moves
                if focus_item and CATEGORY_GROUP[move.category] == focus_group and move.item_key == focus_item
            }
            if set(rules["required_focus_keys"]).issubset(used_focus_keys):
                score += 10.0
    return score


def _generated_combos(
    move_data: dict[str, Any],
    selected: dict[str, str],
    excluded_sequences: set[tuple[tuple[str, str, str], ...]],
    main_mode: str | None = None,
    limit: int = 10,
) -> list[ComboSuggestion]:
    names = _name_records(move_data)
    equipped = _selected_ids(selected)
    candidates_by_item: list[ComboMove] = []
    for group, item_key in sorted(equipped):
        category = GROUP_CATEGORY[group]
        item = move_data.get("items", {}).get(group, {}).get(item_key, {})
        if not isinstance(item, dict):
            continue
        for move_key, record in item.get("moves", {}).items():
            if isinstance(record, dict) and record.get("is_combo_viable") is True:
                candidates_by_item.append(ComboMove(
                    category=category,
                    item_key=item_key,
                    item_name=names.get((category, item_key), item.get("name", item_key)),
                    move_key=str(move_key),
                    characteristics=record,
                ))

    starters = [
        move for move in candidates_by_item
        if move.characteristics.get("is_kenbreaking") is True
        and move.characteristics.get("is_starter") is not False
        and move.category != "Gun"
    ]
    selected_style = next((pair for pair in equipped if pair[0] == "fighting_styles"), None)
    beam = [
        _SearchState(
            moves=[move], used_moves=frozenset({move.identity}),
            used_items=frozenset({(CATEGORY_GROUP[move.category], move.item_key)}),
        )
        for move in starters
    ]
    completed: dict[tuple[tuple[str, str, str], ...], _SearchState] = {}
    max_length = 10
    beam_width = 240

    for _depth in range(1, max_length + 1):
        following: list[_SearchState] = []
        for state in beam:
            last = state.moves[-1]
            if (
                len(state.moves) >= MIN_COMBO_LENGTH and len(state.used_items) >= 2
                and last.characteristics.get("is_ender") is True
                and _main_mode_matches(state.moves, selected, main_mode)
            ):
                completed.setdefault(tuple(move.identity for move in state.moves), state)
            if len(state.moves) >= max_length or not _can_extend(state):
                continue
            for next_move in candidates_by_item:
                if next_move.identity in state.used_moves:
                    continue
                must_end = False
                if not _followup_allowed(last, next_move):
                    if not _followup_allowed(last, next_move, following_is_last=True):
                        continue
                    if next_move.characteristics.get("is_ender") is not True:
                        # Only legal as the final move, but it cannot end a route.
                        continue
                    must_end = True
                if main_mode == "Fruit Main" and CATEGORY_GROUP[next_move.category] == "fruits":
                    fruit_limit = MAIN_MODE_RULES[main_mode]["maximum_focus_moves"]
                    if _count_selected_moves(state.moves, selected, "fruits") >= fruit_limit:
                        continue
                # Unknown extenders are allowed as conditional transitions. A
                # known non-extender cannot be followed by another move.
                uncertain = state.uncertain_steps
                if last.characteristics.get("is_extender") is None:
                    uncertain += 1
                stun_strength = last.characteristics.get("stun_strength")
                if stun_strength is None or stun_strength == 0:
                    uncertain += 1
                if last.characteristics.get("followup_window_seconds") is None:
                    uncertain += 1
                if next_move.characteristics.get("startup_time_seconds") is None:
                    uncertain += 1
                following.append(_SearchState(
                    moves=[*state.moves, next_move],
                    used_moves=state.used_moves | {next_move.identity},
                    used_items=state.used_items | {(CATEGORY_GROUP[next_move.category], next_move.item_key)},
                    uncertain_steps=uncertain,
                    must_end=must_end,
                ))

        if not following:
            break
        deduplicated: dict[tuple[tuple[str, str, str], ...], _SearchState] = {}
        for state in following:
            signature = tuple(move.identity for move in state.moves)
            old = deduplicated.get(signature)
            if old is None or state.uncertain_steps < old.uncertain_steps:
                deduplicated[signature] = state
        beam = sorted(
            deduplicated.values(),
            key=lambda state: (-_state_score(state, selected_style, main_mode, selected), tuple(move.identity for move in state.moves)),
        )[:beam_width]

    def route_order(entry: tuple[tuple[tuple[str, str, str], ...], _SearchState]) -> tuple[Any, ...]:
        sequence, state = entry
        switches = _item_switch_count(state.moves)
        difficulty = _switch_difficulty(switches)
        return (
            _difficulty_order(difficulty),
            -len(state.moves),
            -_state_score(state, selected_style, main_mode, selected),
            sequence,
        )

    ranked = sorted(completed.items(), key=route_order)
    available: list[tuple[tuple[tuple[str, str, str], ...], _SearchState]] = []
    seen = set(excluded_sequences)
    for sequence, state in ranked:
        if sequence in seen:
            continue
        seen.add(sequence)
        available.append((sequence, state))

    # Seed each allowed opener category, then prefer distinct openers before
    # filling remaining slots with genuinely different sequences.
    diverse: list[tuple[tuple[tuple[str, str, str], ...], _SearchState]] = []
    selected_openers: set[tuple[str, str, str]] = set()
    for opener_category in ("Fighting Style", "Sword", "Fruit"):
        category_route = next((
            (sequence, state) for sequence, state in available
            if state.moves[0].category == opener_category
            and state.moves[0].identity not in selected_openers
            and not any(_near_duplicate(state, chosen) for _key, chosen in diverse)
        ), None)
        if category_route is not None:
            sequence, state = category_route
            diverse.append((sequence, state))
            selected_openers.add(state.moves[0].identity)
    for sequence, state in available:
        opener = state.moves[0].identity
        if opener in selected_openers or any(_near_duplicate(state, chosen) for _key, chosen in diverse):
            continue
        diverse.append((sequence, state))
        selected_openers.add(opener)
        if len(diverse) >= limit:
            break
    if len(diverse) < limit:
        for sequence, state in available:
            if any(sequence == chosen_sequence for chosen_sequence, _chosen in diverse):
                continue
            if any(_near_duplicate(state, chosen) for _key, chosen in diverse):
                continue
            diverse.append((sequence, state))
            if len(diverse) >= limit:
                break

    diverse.sort(key=route_order)
    results: list[ComboSuggestion] = []
    for sequence, state in diverse:
        opener = state.moves[0]
        ender = state.moves[-1]
        item_switches = _item_switch_count(state.moves)
        style_used = selected_style in state.used_items if selected_style else False
        explanations = [f"Opens with {opener.item_name} {opener.move_key.upper()}, a Ken-breaking move."]
        if style_used:
            explanations.append("Includes your selected fighting style.")
        if ender.characteristics.get("is_ender") is True:
            explanations.append(f"Ends with {ender.item_name} {ender.move_key.upper()}, marked as an ender.")
        explanations.append("Move roles support this route; timing and exact move-to-move connections are not fully characterized yet.")
        transition_notes: list[str] = []
        for previous, following in zip(state.moves, state.moves[1:]):
            previous_name = previous.characteristics.get("display_name") or previous.move_key.upper()
            next_name = following.characteristics.get("display_name") or following.move_key.upper()
            details = [f"{previous.item_name} {previous_name} → {following.item_name} {next_name}"]
            if previous.characteristics.get("is_extender") is True:
                details.append("previous move is recorded as an extender")
            else:
                details.append("previous move's extender status is unknown")
            stun_strength = previous.characteristics.get("stun_strength")
            next_startup = following.characteristics.get("startup_time_seconds")
            if stun_strength == 0:
                details.append("no stun")
            elif stun_strength in STUN_STRENGTH_SECONDS:
                minimum_stun, maximum_stun = STUN_STRENGTH_SECONDS[stun_strength]
                if next_startup is None:
                    details.append(f"{STUN_STRENGTH_NAMES[stun_strength].lower()} stun; follow-up startup is unknown")
                elif minimum_stun >= next_startup:
                    details.append("stun range covers the next startup; travel and input time remain unknown")
                elif maximum_stun < next_startup:
                    details.append("stun range is shorter than the next startup")
                else:
                    details.append("stun range overlaps the next startup; timing is uncertain")
            else:
                details.append("stun strength is unknown")
            if previous.characteristics.get("is_projecting_enemy_away") is True:
                if _is_grab(following):
                    details.append("enemy is projected away; the next move is a grabbing move")
                elif following.characteristics.get("stun_strength") == MAX_STUN_STRENGTH:
                    details.append("enemy is projected away; the next move is a max-stun projectile")
                else:
                    details.append("enemy is projected away; the next move is a projectile that ends the combo")
            if following.characteristics.get("requires_aim") is True:
                details.append("next move requires aiming")
            transition_notes.append(" · ".join(details))
        result_title = f"{main_mode} candidate" if main_mode else "Generated candidate"
        if main_mode:
            explanations.append(f"Satisfies the {main_mode} move-count rules.")
        results.append(ComboSuggestion(
            kind="generated",
            moves=state.moves,
            title=result_title,
            difficulty=_switch_difficulty(item_switches),
            item_switches=item_switches,
            explanation=" ".join(explanations),
            transition_notes=transition_notes,
            score=_state_score(state, selected_style, main_mode, selected),
        ))
        if len(results) >= limit:
            break
    return results


def build_combo_results(selected: dict[str, str], main_mode: str | None = None) -> dict[str, Any]:
    """Return source-matched, generated, and similar suggestions for a loadout."""
    move_data = _load_json(move_data_path())
    wiki_data = _load_json(combo_cache_path())
    names = _name_records(move_data)
    source_combos = _source_combos(wiki_data, move_data, names)
    wiki_matches, similar = _wiki_matches(source_combos, selected, main_mode)
    generated = _generated_combos(move_data, selected, set(), main_mode)
    wiki_matches = [suggestion for suggestion in wiki_matches if len(suggestion.moves) >= MIN_COMBO_LENGTH]
    similar = [suggestion for suggestion in similar if len(suggestion.moves) >= MIN_COMBO_LENGTH]
    generated = [suggestion for suggestion in generated if len(suggestion.moves) >= MIN_COMBO_LENGTH]

    # Collapse the same move order across source and generated sections. Keep
    # the engine pick first while carrying its matching wiki citation with it.
    generated_by_sequence = {suggestion.sequence_key: suggestion for suggestion in generated}
    wiki_without_duplicates: list[ComboSuggestion] = []
    for suggestion in wiki_matches:
        generated_match = generated_by_sequence.get(suggestion.sequence_key)
        if generated_match is None:
            wiki_without_duplicates.append(suggestion)
            continue
        for source_url in suggestion.source_urls:
            if source_url not in generated_match.source_urls:
                generated_match.source_urls.append(source_url)
        wiki_context = []
        if suggestion.notes:
            wiki_context.append("Wiki notes: " + suggestion.notes)
        if suggestion.raw_text:
            wiki_context.append("Wiki source route: " + suggestion.raw_text)
        if re.search(r"\bhold(?:ing)?\b", suggestion.raw_text, re.IGNORECASE):
            wiki_context.append("The archived route mentions a held input; this engine candidate uses the current tap-only move model.")
        if wiki_context:
            generated_match.notes = (generated_match.notes + "\n\n" + "\n".join(wiki_context)).strip()
        generated_match.explanation += " The same move order is also listed in the wiki archive."
    wiki_matches = wiki_without_duplicates
    wiki_matches, similar = _limit_wiki_suggestions(wiki_matches, similar, selected, main_mode)

    return {
        "wiki": wiki_matches,
        "generated": generated,
        "similar": similar,
        "source_combo_count": len(source_combos),
        "selected_items": [name for name in selected.values() if name],
        "main_mode": main_mode,
    }
