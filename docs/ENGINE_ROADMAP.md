# Combo Engine Roadmap

This roadmap describes how the app will turn an equipped loadout into ordered PvP move sequences. The engine will consume the values you enter in `data/move_characteristics.json`; it will not infer missing move properties. A JSON `null` stays unknown and must never be treated as `false`.

The app will also cache source examples from `data/wiki_combos.json`. These wiki combos are reference material, not automatically verified combos for the current selected items or game patch.

## Core model

- A loadout is the set of enabled equipment slots. Disabled slots are unavailable; enabled slots must be selected in the GUI.
- A combo is an ordered list of individual move presses. Grouping moves by weapon is only shorthand: the engine may switch between items at every step and may return to an item later.
- An equipped item does not have to appear in every combo. For example, the Godhuman / Magnet / CDK sequence can leave the selected gun unused.
- A move is identified by `(category, item_key, move_key)`, such as `("swords", "cursed_dual_katana", "z")`.
- Combo requirements are request settings, not facts baked into move records. Examples: “first move breaks Ken,” “use the gun at least once,” or “show only combos with characterized transitions.”

## Engine flow

```mermaid
flowchart TD
    A[Load selected items and combo requirements] --> B[Load and validate move JSON]
    B --> C[Filter unavailable and non-combo moves]
    C --> D[Choose legal opening moves]
    D --> E[Expand the sequence one move at a time]
    E --> F[Check hit, stun, Ken, position, and timing state]
    F -->|legal or conditional| E
    F -->|cannot follow| G[Close candidate]
    G --> H[Rank and explain candidates]
    H --> I[Show combos in the GUI]
```

## Build phases

### 1. Make the move data usable

- Add a loader that reads `data/move_characteristics.json` and creates typed item and move records.
- Validate item keys, move keys, booleans, time values, and nested fields such as `is_projecting_self` and `is_special`.
- Preserve `null` as “unknown.” Report incomplete fields without silently replacing them.
- Add request-level settings for rules such as Ken-breaking first, maximum sequence length, required item use, and strict versus permissive handling of unknown values.

**Deliverable:** A validated in-memory loadout and a clear list of missing data.

### 2. Cache the wiki's existing combo pages

- At startup, check `data/wiki_combos.json` and skip the download when it covers the current item roster.
- Fetch missing `/Combos` pages, retain the combo text, difficulty, notes, source URL, and raw wiki text, and retry failed pages on a later launch.
- Keep this corpus separate from move characteristics. Community combo notes can be outdated, conditional, or tied to a particular build.

**Deliverable:** A local, source-attributed combo corpus available to later search and ranking work.

### 3. Implement one-step combo rules

Create a transition evaluator that answers: “Given the current move and fight state, can this next move plausibly connect?” It should return `valid`, `conditional`, or `invalid`, plus a short explanation.

Check, in this order:

1. The move belongs to an enabled, selected item and is combo-viable.
2. It meets any opening rule, such as breaking Ken on the first move.
3. The current move leaves a usable follow-up window: stun duration must cover the next move’s startup, input time, and projectile travel time when those values are known.
4. The target and player positions are compatible with the next move, including pulls, knockback, self-projection, and phase-through behavior.
5. The move can hit the target’s current vertical state and its special input conditions can be met.
6. The move is available at that point in the sequence, considering cooldown and whether it has already been used.

Do not assume `is_extender: true` guarantees every next move will connect. It makes the move a follow-up candidate; the transition check still decides whether a particular next move fits.

**Deliverable:** A move-to-move evaluator that explains why a transition works, is conditional, or fails.

### 4. Generate sequences

- Start from moves marked as starters. If a request requires Ken-breaking first, restrict openings to moves with `is_kenbreaking: true`.
- Expand by considering combo-viable moves from every selected item, not just the item used in the previous step.
- Permit switching back to an item later in the combo. The examples use Sanguine Art more than once.
- Track used moves and cooldowns so the same weapon can be reused while an unavailable move is not repeated too soon.
- End a candidate when it reaches an ender, reaches the configured length, or has no legal continuation.
- Use bounded depth-first search or beam search so the engine can explore many move combinations without enumerating every possible sequence.
- Preserve uncertain sequences as conditional candidates when permissive mode is enabled; strict mode requires characterized fields for every transition.

**Deliverable:** A set of ordered candidate combos for the chosen loadout.

### 5. Rank and explain results

Initially rank candidates using only fields you have characterized:

- Meets the selected requirements, including the opening Ken rule.
- Uses starter, extender, and ender roles as appropriate.
- Has enough known follow-up time and fewer conditional transitions.
- Avoids self-knockback or target displacement that makes the next move miss.
- Uses fewer unknown fields and fewer difficult special inputs.

Later, add damage, hit probability, execution difficulty, and preferred combo length if you want the engine to optimize for those goals. Each result should show the move order, item and key, hold/aim instructions, and why each transition was accepted. Unknown or conditional steps should be labeled.

**Deliverable:** Ranked combos with an explanation instead of an unexplained list.

### 6. Connect the engine to the GUI

- Replace the current placeholder action on **Create Combo** with a combo request built from the four slots.
- Add settings for first-move Ken-breaking, maximum length, required item use, and strict/permissive data handling.
- Show a progress state while candidates are generated.
- Display each combo as a chronological sequence, with a copy button and a detail view for transition explanations.
- If no combo is found, report the specific constraint or missing characterization that blocked it.

**Deliverable:** The loadout screen produces explainable combo suggestions.

## Reference sequences

Keep these as known examples to compare against as the move data is filled. They demonstrate that moves are ordered individually, an item can contribute several consecutive moves, and a sequence can return to an item later.

1. Portal Z → Pole (2nd Form) X → Pole (2nd Form) Z → Venom Bow X → Venom Bow Z → Sanguine Art Z → Sanguine Art C → Sanguine Art X
2. Gravity Blade Z → Kabucha Z → Kabucha X → Sanguine Art Z → Sanguine Art C → Portal Z → Sanguine Art X
3. Godhuman C → Magnet F → Magnet X → Magnet Z → Cursed Dual Katana X → Cursed Dual Katana Z → Godhuman Z → Godhuman X

Treat these as reference sequences, not guaranteed-valid output until their individual move properties and timing are entered. The first-move Ken-breaking rule should be an option: these examples are not all stated to meet it.

## Suggested package layout

```text
bloxcombo/
  engine/
    loader.py        # JSON loading and schema checks
    models.py        # Move, loadout, request, and fight-state records
    transitions.py   # One-step legality and state updates
    search.py        # Candidate generation
    ranking.py       # Candidate scoring and explanations
    service.py       # Public entry point called by the GUI
```

The first implementation should finish phases 1 through 3 before adding search. That gives us a small, reviewable rule surface to tune against your manually characterized moves and reference combos.
