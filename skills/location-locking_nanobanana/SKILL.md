---
name: location-locking_nanobanana
description: Derived location-locking prompting rules for Google Nano Banana (2.1 / Pro / 2 Lite). Extends location-locking for empty 16:9 Master Location Plates, spatial landmark anchoring, and day/night lighting variants (zero API calls).
---

# Location Locking — Nano Banana (`2.1` / `Pro` / `2 Lite`)

Extends base `location-locking` for the **Nano Banana** image model group. Execution is handled separately by `exec-google-flow`.

## Model-Specific Rules
1. **Empty Set Mandate:**
   - Explicitly prompt an **empty, unoccupied** room/set with **zero characters** so the plate acts purely as an architectural anchor (`180°` stage axis + cardinal landmarks).
2. **Style & Day/Night Variants (`reference_previous`):**
   - Generate the primary daylight Master Location Plate first (`16:9`), then generate night/evening lighting variants referencing the daylight plate (`asset:<loc_day_title>`) so desk geometry, window placement, and props remain 100% identical while only lighting changes.
3. **Clean Composer Prose:**
   - Keep `[FLOW COMPOSER PROMPT]` free of `#hex`, `@tags`, and `[brackets]`. Restate the exact visual style lock (e.g., bold-ink 2D vector comic illustration, crisp ink-black outlines, flat cel-shading).
4. **Downstream `plate_scope` Warning:**
   - Nano Banana tends to copy the wide camera framing of an attached location plate. Downstream `shot-keyframe-builder_nanobanana` must ONLY attach the location plate on `wide_location_plate` shots and omit it on `tight_no_wide_plate` close-ups/OTS shots—**unless** you first generate an empty **Angle-Specific Location Plate** (`LOC_<NAME>_<ANGLE>`) with an explicit tight-crop override (*"DO NOT copy the wide camera framing; zoom in to fill 100% of the frame with ONLY [target zone]"*) while preserving 3D furniture-to-wall orientation, exact multi-part anchor-prop geometry, and explicit `MG` lower-body visibility whenever open floor is visible beside an `FG` surface.
