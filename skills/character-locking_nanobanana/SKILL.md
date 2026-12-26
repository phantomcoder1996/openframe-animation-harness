---
name: character-locking_nanobanana
description: Derived character-locking prompting rules for Google Nano Banana (2.1 / Pro / 2 Lite). Extends character-locking with Nano Banana reference limits (max 3 refs), 16:9 pure-white (#FFFFFF) 4-view turnaround + top-right circular-arc close-up formatting, and Flow-ready asset:<title> prompt rules (zero API calls).
---

# Character Locking — Nano Banana (`2.1` / `Pro` / `2 Lite`)

Extends base `character-locking` for the **Nano Banana** image model group. Execution is handled separately by `exec-google-flow` (`flow` MCP) or another image provider skill.

## Model-Specific Rules
1. **Model Selection:**
   - Default to **`Nano Banana 2.1`** for fast, 0-credit character turnarounds and stylized 2D/3D sheets.
   - Use **`Nano Banana Pro`** when fine facial anatomy, intricate textile patterns, or a sharper top-right circular-arc close-up inset needs extra detail.
2. **Reference Budget (`max_refs: 3`) & Bundled Layout Reference:**
   - Attach at most **3** references (`asset:<title>` or local paths).
   - **Always attach `<plugin_root>/assets/character_sheet_layout_ref.jpg`** as a **layout-only reference** (`1` of the `3` ref slots) when generating a standard single-character turnaround sheet, leaving up to `2` slots for prior identity/style seed images. Explicitly instruct in prose: *"Copy ONLY the five-zone layout, spacing, view angles, and upper-right circular-arc close-up placement from the layout reference; use the project's own art style, character identity, and wardrobe."*
3. **Turnaround Prompt Format:**
   - Single-paragraph clean prose (no `#hex`, `@tags`, or `[brackets]` inside `[FLOW COMPOSER PROMPT]`).
   - Specify **16:9, pure white background** (`#FFFFFF` in the technical spec, `"pure white background"` in the composer prompt) with **four full-body views from head to shoes in one row across the left three-quarters, same scale**: `front`, `three-quarter turned left`, `left profile`, `back`, and **in the dedicated upper-right column beside the back view (with empty white space below it), a large front-facing head-and-shoulders close-up cut cleanly at the bottom by a smooth circular arc**, arms relaxed at the sides, ending with `"No text, no labels."`.
   - Keep the art style driven by the project's Master Style Lock (do not hardcode an unrelated style or inherit the layout reference's anime style when producing a different medium).
   - For stick-figure / stylized mascots, explicitly state exact limb/hand geometry (e.g., *"thin ink-black stick arms and thin ink-black stick legs ending in crisp white mitten hands"*).
4. **Real-Person Safety:**
   - Create cast characters via text `describe` (0-credit Nano Banana portrait), never by uploading photos of real-looking people (which can trigger downstream video refusals).
5. **Flow Character Registration (`exec-google-flow`):**
   - After the `16:9` pure-white (`#FFFFFF`) 4-view turnaround sheet (`asset:CHAR_<NAME>`) is generated and approved at `0` credits, register the character in the active Google Flow project via `flow_character` (`name`, `image: "asset:CHAR_<NAME>"`, concise `look`, and `personality`) so it is reusable across all scenes and episodes via `asset:<name>`.
