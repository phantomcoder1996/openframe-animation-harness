---
name: shot-keyframe-builder_nanobanana
description: Derived shot-keyframe prompting rules for Google Nano Banana (2.1 / Pro / 2 Lite). Extends shot-keyframe-builder with max_refs=3 budgeting, plate_scope gating, Frame 0 Multi-Image Fusion, and Frame N Delta-Edit rules (zero API calls).
---

# Shot Keyframe Builder — Nano Banana (`2.1` / `Pro` / `2 Lite`)

Extends base `shot-keyframe-builder` for the **Nano Banana** image model group. Execution is handled separately by `exec-google-flow`.

## Model-Specific Rules
1. **Reference Budget (`max_refs: 3`) & `plate_scope` Gating:**
   - Nano Banana accepts at most **3** `reference_images` (`asset:<title>`).
   - **`wide_location_plate` shots:** Attach `[asset:<char>, asset:<loc_plate>, asset:<hero_prop>]` (max 3).
   - **`tight_no_wide_plate` shots** (OTS, close-up, reverse 3/4, macro): **Omit `<loc_plate>`** so Nano Banana obeys the tight camera angle instead of cloning the wide room layout; attach `[asset:<char>, asset:<prop1>, asset:<prop2>]` and describe the background lighting/wall positively in prose.
2. **`Frame 0` (Start Frame) Multi-Image Fusion:**
   - Lead with subject, pose, and exact camera angle/lens; restate the full Master Style Lock phrase positively (e.g., *"Bold-ink 2D stick-figure comic illustration with crisp ink-black outlines..."*).
3. **`Frame N` (End Frame) Delta-Edit Anchored on `Frame 0`:**
   - Attach **only** `["asset:<Frame_0_title>"]` (or `Frame 0` + 1 changed prop if needed) so background geometry and lighting stay locked.
   - **Explicit Text/State Changes:** If `Frame 0` has readable UI text/numbers (e.g., `COST: $0.00`) that must change in `Frame N` (e.g., `COST: $12.00`), state the **exact replacement text** in quotes/digits in `Frame N`'s prompt—never just "the badge glows".
4. **Clean Composer Prose:**
   - Zero `#hex`, `@tags`, or `[brackets]` inside `[FLOW COMPOSER PROMPT]`.
