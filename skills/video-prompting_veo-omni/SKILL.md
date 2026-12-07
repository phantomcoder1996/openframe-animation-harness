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
   - **Use for:** Before/after UI or prop state changes (`COST: $0.00 -> $12.00`, code -> red error, button vanishing), exact pose-to-pose transitions or camera arcs, and strict 2D layout-locked shots where endpoint geometry cannot drift.
   - **Composer Prompt (Mode A):** Focus on **camera move + timed kinematics/physics + native sound/dialogue timeline** (`From 0 to 3 seconds... At 5 seconds...`). Keep mouths closed and silent during external V.O.
2. **`reference_images` (`Omni 1.1` / `Omni 1.2` — Mode B, max 3 `asset:<title>` refs, NO Start/End frames):**
   - **Use for:** Character entrances/exits, multi-character interactions (e.g. Adam entering with a sandwich), expressive lip-sync dialogue, and multi-beat acting (`4–15s` on `Omni 1.2`) where dynamic character/prop likeness matters more than a rigid End Frame.
   - **Composer Prompt (Mode B):** Follow `generative-film-craft` canonical 6-part order in full (`Subject & Action → Shot Size & Camera Move → Location → Visual Style → Lighting → Timed Sound & Dialogue`). If `@loc_*` is attached (only on `wide_location_plate`), include *"use as environment reference only: do not inherit its camera angle"*.
3. **`chain_continue` (`flow_continue`):**
   - **Use for:** Invisible continuous takes (`mode: "exact"`, `first_frame_at` to trim dead air) or shots needing **both** a Start Frame and a locked character reference (`mode: "likeness"`). Re-anchor after 2–3 hops.
4. **`first_frame` only (`start_frame_only`):**
   - **Use for:** Open-ended establishing or reaction beats locked to the incoming cut while letting the ending pose resolve organically.

---

## 3. Clean `[FLOW COMPOSER EXECUTION]` Rules
- Keep `[FLOW COMPOSER PROMPT]` as **single-paragraph English prose** with **zero `#hex` codes, `@tags`, or `[brackets]`**.
- Reference assets exclusively via short `asset:<title>` handles.
- Set `on_screen_text: false` unless diegetic in-world text/UI (`COST: $12.00`) is intentionally animated in-frame.
