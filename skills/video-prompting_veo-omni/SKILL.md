---
name: video-prompting_veo-omni
description: Derived video prompting skill for Google Veo 3.1 (8s fixed) and Gemini Omni Flash (Omni 1.1 <=10s, Omni 1.2 <=15s). Extends generative-film-craft and shot-transition-planner with scenario-based conditioning selection, Mode A/B Flow Composer formatting, and Positive Lock Stacks (zero API calls).
---

# Video Prompting — Google Veo 3.1 & Gemini Omni (`1.1` / `1.2`)

Derived model-group skill extending **`generative-film-craft`** and **`shot-transition-planner`** for Google's video models. Execution is handled separately by **`exec-google-flow`** (`flow` MCP).

---

## 1. Model Capabilities & Time Windows (`model_registry.json`)

| Model | Max Duration | Discrete Durations | Conditioning Modes | Best For |
| :--- | :--- | :--- | :--- | :--- |
| **`veo-3.1`** (`Lite` / `Fast` / `Quality`) | `10.0s` (`8s` discrete) | `8s` | `start_end_frames`, `start_frame_only` | Rich physical camera arcs, precision `Frame 0 -> Frame N` interpolation |
| **`omni-1.1-flash`** | `10.0s` | `4, 6, 8, 10s` | `reference_images`, `start_end_frames`, `start_frame_only`, `chain_continue` | UI/state interpolation (`720p`), short acting beats, drafts (`360p`) |
| **`omni-1.2`** | **`15.0s`** | `4, 6, 8, 10, 12, 15s` | `reference_images`, `start_end_frames`, `start_frame_only`, `chain_continue` | Extended dialogue, multi-beat character acting, 2-character scenes up to `15s` |

---

## 2. Scenario-Based Conditioning Guidebook (Mandatory Selection)

Choose the conditioning mode per shot based on the scenario—never default blindly to one mode:

1. **`first_frame` + `last_frame` (`start_end_frames` — Mode A):**
   - **Intent — Use when endpoint geometry or layout cannot drift:** Before/after UI or prop state changes (`COST: $0.00 -> $12.00`, code -> red error, button vanishing), wide camera arcs (`orbit`/crane sweeps) that must land on an exact angle, locked-off static holds where background figures must stay still, or climax beats that must freeze/hold on a specific final pose.
   - **Watch-Out (Why NOT to default to Mode A for fast action):** Interpolating between two fixed stills dampens snappy kinetic velocity (the model smoothly morphs between poses instead of snapping) and adds 0-credit keyframe generation overhead (`2` stills per shot).
   - **Composer Prompt (Mode A):** Focus on **camera move + timed kinematics/physics + native sound/dialogue timeline** (`From 0 to 3 seconds... At 5 seconds...`). Keep mouths closed and silent during external V.O.
2. **`reference_images` (`Omni 1.1` / `Omni 1.2` — Mode B, max `7` `asset:<title>` refs, NO Start/End frames; `Veo 3.1` max `3` refs):**
   - **Intent — Default for kinetic, character-driven, and acting shots:** Use for character entrances/exits, multi-character interactions, POV reactions/impacts, chases/lunges, expressive lip-sync dialogue, and multi-beat acting (`4–15s` on `Omni 1.2`) where dynamic motion, timing, and character/prop likeness matter more than a rigid End Frame.
   - **Mandatory Visible-Character, Hero-Prop & Location Attachment:** Every character visible anywhere in-frame (including blurred foreground OTS shoulders) MUST have their character sheet (`asset:CHAR_*`) attached in `reference_images`—if a character is not attached, keep them strictly off-screen (clean single shot). Always attach **every active Hero Prop (`asset:PROP_*`)** alongside visible Characters (`asset:CHAR_*`) and Location/Angle/Depth references (`asset:LOC_*`) inside `reference_images` (up to `7` total on Omni `1.1`/`1.2`) so character likeness and prop scale never drift across cuts.
   - **Explicit Scene-View & Spatial Anchoring:** State the exact scene/camera view (e.g., `"framed strictly from VIEW B of asset:LOC_*_MULTI_ANGLE"`) and anchor every character's exact position relative to foreground, midground, and background objects (tables, shelves, windows, walls) from the first second. When referencing a multi-angle sheet with opposite diagonal views, explicitly specify the **screen-edge entry corner, diagonal slope direction, and parallel/perpendicular relationship to the rear wall** for any foreground furniture so the video model does not borrow the mirror diagonal from another quadrant.
   - **Natural Ballistic Trajectory for Thrown Props:** When a character tosses a prop toward an off-screen receiver, describe a natural forward-arcing parabolic throw (realistic weight, wrist flick, gravity curve) aimed directly along the character's eyeline toward the receiver's screen edge (e.g., exiting mid-to-upper screen-right toward the off-screen listener, never drifting straight up).
   - **Static Background Artwork Lock:** Explicitly state that wall drawings, chalkboard diagrams, posters, and background fixtures remain **completely static and motionless** throughout the shot so background illustrations never animate or morph.
   - **Composer Prompt (Mode B):** Follow `generative-film-craft` canonical 6-part order in full (`Subject & Action → Shot Size & Camera Move → Location → Visual Style → Lighting → Timed Sound & Dialogue`). If `@loc_*` is attached (only on `wide_location_plate`), include *"use as environment reference only: do not inherit its camera angle"*.
3. **`chain_continue` (`flow_continue`):**
   - **Use for:** Invisible continuous takes (`mode: "exact"`, `first_frame_at` to trim dead air) or shots needing **both** a Start Frame and a locked character reference (`mode: "likeness"`). Re-anchor after 2–3 hops.
4. **`first_frame` only (`start_frame_only`):**
   - **Use for:** Open-ended establishing or reaction beats locked to the incoming cut while letting the ending pose resolve organically.
5. **3D Previs Video Reference (`video_ref` on `Omni 1.2`, inside `reference_images`, max `7` total ingredients):**
   - **Use for:** Styling an animated 3D previs/blocking `.mp4` clip into final 2D/stylized animation while keeping mathematically exact multi-angle room architecture, furniture orientation, and snappy blocking timing.
   - **Mandatory Skill:** Always load **`previs-to-video`** to bind `[previs.mp4, asset:CHAR_*, asset:PROP_*, asset:LOC_*]`, map every 3D dummy/proxy explicitly to its final sheet, restrict `asset:LOC_*` to textures/palette only, layer facial acting & secondary cloth/hair motion over the blocking, and sync dialogue/SFX timestamps to the exact previs beats.

### Quick Mode A vs. Mode B Rule of Thumb
- **Pick Mode B (`reference_images`)** whenever the shot's intent is **kinetic motion, dynamic interaction, or expressive performance** (entrances, chases, physical clashes, POV reactions, dialogue) — **zero keyframes needed**.
- **Pick Mode A (`start_end_frames`)** only when the shot's intent requires **pixel-locked start AND end layout/poses** (UI/2D state transforms, large camera arcs, frozen-background static wides, or held final poses).

---

## 3. Clean `[FLOW COMPOSER EXECUTION]` Rules
- Keep `[FLOW COMPOSER PROMPT]` as **single-paragraph English prose** with **zero `#hex` codes, `@tags`, or `[brackets]`**.
- Reference assets exclusively via short `asset:<title>` handles.
- Set `on_screen_text: false` unless diegetic in-world text/UI (`COST: $12.00`) is intentionally animated in-frame.
