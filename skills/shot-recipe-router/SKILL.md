---
name: shot-recipe-router
description: Scans the plugin's recipes/ library during cinematographer Pass A to check whether a generic directing recipe matches a single shot or multi-shot sequence, applies its choreography and model-adaptation rules if matched, or cleanly falls back to the standard shot-transition-planner flow.
---

# Shot & Sequence Recipe Router (`shot-recipe-router`)

This skill gives `cinematographer` Pass A a deterministic way to detect when a shot or multi-shot sequence benefits from a specialized directing recipe in `recipes/`—and when to skip recipes and use the standard pipeline. *(Zero API calls.)*

---

## 1. When to Run
Run this check at the start of **`cinematographer` Pass A** (before finalizing `04a_cinematographer_shot_plan.md`), after reading the approved scene beats/screenplay and `SERIES_BIBLE.md`'s Project Model Allowlist.

---

## 2. Routing Algorithm

1. **Discover Available Recipes:**
   Inspect all `recipes/*.md` files (excluding `recipes/README.md`) and read each file's YAML frontmatter:
   - `id`, `name`
   - `scope` (`single_shot`, `multi_shot`, `sequence`)
   - `triggers` (dramatic/visual keywords and beat types)
   - `compatible_models`
   - `preferred_take_shapes`
   - `optional_art_assets`

2. **Evaluate Scope (Single Shot vs. Multi-Shot Span):**
   - First check whether an **entire scene or contiguous multi-shot span** (e.g., `SCENE_02_SHOT_01..SHOT_04`) matches a recipe's `triggers` and "When to Activate" criteria.
   - Next check **individual shots** that have distinct kinetic or stylistic needs (e.g., a single sudden combat burst inside an otherwise dialogue-driven scene).
   - Never force a recipe onto a beat that fails its "When to Activate vs. Skip" gate.

3. **Verify Model Compatibility (Allowlist Gate):**
   - Cross-check the recipe's `compatible_models` against **`SERIES_BIBLE.md`'s Project Model Allowlist**.
   - If the active model is listed, load that model's row from the recipe's **Model Adaptation Matrix** (e.g., `kling-4.5-preview` long-take vs. `omni-1.2` / `veo-3.1` micro-shot decomposition).
   - If multiple recipes match the same shot/span, select **at most one primary recipe** with the strongest dramatic fit.

4. **Apply or Fallback:**
   - **Match Found (`recipe_id != none`):**
     1. Record `recipe: <recipe_id>` and `recipe_span: <shot_id or shot_range>` in `04a_cinematographer_shot_plan.md`.
     2. Inject the recipe's choreography, pacing, camera, lighting, VFX, and audio rules into Pass A's shot decomposition and Pass B's video prompts.
     3. If `optional_art_assets` is non-empty (e.g., `character_action_sheet_3zone`) and characters are not yet locked, flag `art_director` so those optional panels (`ATTACK`, `POWER`) can be included on the character sheet.
   - **No Match (`recipe: none`) or User Declines:**
     - **Fallback cleanly** to the standard flow: `shot-transition-planner` + `generative-film-craft` + the active `video-prompting_<model_group>` skill.

---

## 3. Pass A Shot-Plan Tagging Format

Include a `Recipe` column (or metadata field) in `04a_cinematographer_shot_plan.md`:

| Shot ID | Duration | Model | Conditioning | Recipe | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SCENE_01_SHOT_01` | `4.0s` | `omni-1.2` | `reference_images` | `none` | Standard dialogue opening |
| `SCENE_01_SHOT_02..04` | `30.0s` (or `3x10s`) | `kling-4.5-preview` | `reference_images` | `action-fight` | Wave rhythm + 3-beat strike + impact frame at `14.2s` |

---

## 4. Extensibility
Adding a new recipe requires **zero code changes**: drop a new `recipes/<new-recipe>.md` file following `recipes/README.md`'s frontmatter contract, and `shot-recipe-router` will automatically discover and evaluate it on the next Pass A run.
