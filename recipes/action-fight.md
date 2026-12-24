---
id: action-fight
name: High-Velocity Action & Fight Choreography
scope: [single_shot, multi_shot, sequence]
triggers:
  - fight
  - duel
  - combat
  - boss battle
  - battle
  - power-up
  - transformation
  - sakuga
  - kinetic clash
  - sword fight
  - martial arts
compatible_models: [kling-4.5-preview, omni-1.2, veo-3.1, seedance-2.0]
preferred_take_shapes: [ONE_TAKE, CUTS]
optional_art_assets: [character_action_sheet_3zone]
---

# Recipe: High-Velocity Action & Fight Choreography (`action-fight`)

A model-agnostic directing recipe for kinetic combat, duels, power-up reveals, and sakuga-style action bursts. Derived from field-tested pro animation and high-velocity generative clips, adapted to work across both long-take models (`kling-4.5-preview`) and micro-shot models (`omni-1.2`, `veo-3.1`, `seedance-2.0`).

---

## 1. When to Activate vs. Skip
- **Activate** when a shot or multi-shot span centers on physical combat, a kinetic duel, a power-up/transformation burst, or high-speed evasive choreography where impact weight, scale contrast, and rhythm govern the beat.
- **Skip (Fallback to standard flow)** for calm dialogue, investigative blocking, UI/product demos, or slow emotional beats.

---

## 2. Core Choreography & Visual Rules (Model-Agnostic)

1. **Open Mid-Action (No Walk-In):** Start on a strike, dodge, or visual mystery. First contact lands early (within the opening 3–7 seconds of a sequence).
2. **Wave Rhythm (`Hold -> Burst -> Hold`):** Place one quiet, still beat (`3–4s`) directly before the biggest move. Keep the peak burst **under `2.0s`**: pose before → one smear frame → pose after.
3. **3-Beat Strike Physics:** Every blow must show **(a) clear wind-up/prepare**, **(b) crisp contact**, and **(c) physical cost/result** (target is thrown/slides, cracked stone, dropped prop). **What breaks stays broken** across subsequent shots.
4. **Impact Frames (Explicit & Scoped):** Only place impact frames at explicitly named timestamps:
   - *Small hit:* 2 frames of flat black-and-white inverted brush lines.
   - *Big hit:* 2–3 frames of stark contrast/sparks (or black-and-white with one accent color) resolving immediately into full color in the new physical situation.
   - Never allow unprompted strobe flashes; explicitly state `"flashes only on the named impact"`.
5. **Explain Power Close, Show Power Wide:** Introduce a weapon, energy charge, or ability in a tight close-up before cutting wide to show its scale and blast radius.
6. **God Mode / Power-Up Palette Shift:** When a character activates a power-up, shift the **entire scene's color palette at once**, hold for the named interval (`start s` to `end s`), then snap back cleanly. Keep energy to **one unified color**.
7. **Drone / Moving Camera Tied to Architecture:** In active fight beats, the camera never sits static—it pushes in with the attack, whips after the strike, or drops with the fall. Tie camera motion to architectural landmarks (pillars, windows, beams passing through frame) to sell velocity. Each impact jolts the frame; moves start half a beat late and overshoot slightly.
8. **Off-Center Composition & Scale Contrast:** Compose off-center (camera at least 30° off the axis of action; never flat symmetry). In wide shots against a giant foe or massive environment, keep the hero at **1/5 of the frame height or smaller**.
9. **70 / 20 / 10 Light & Color Discipline:** Keep ~70% of the frame in deep unified shadow with one primary light source; make the **brightest element in frame** the power or the strike itself. Name the three palette colors explicitly.
10. **Flat Cel VFX & Unified Line Weight:** Render VFX as crisp flat cel shapes (flat white/orange light, solid dark foreground rubble, flat grey smoke, clean ribbon trails)—never soft airbrushed/pasted glows. Keep ink line weight consistent between wide shots and close-ups.
11. **Readable Resolution Ending:** End the sequence on an unmistakable physical result—a landing, a skid to a halt, a fall, or a still wide shot showing environmental damage.
12. **Audio & Score Discipline:**
    - *Single long take (native audio):* One continuous score inside the action with a deliberate **silence beat right before the power-up/peak**.
    - *Multi-clip assembly (external 4-stem mix):* Keep clips on live Foley/ambience (or quiet dry audio) and lay the continuous score + silence drop in post via `sound_designer`.

---

## 3. Model Adaptation Matrix

| Active Allowlisted Model | How to Apply This Recipe |
| :--- | :--- |
| **`kling-4.5-preview`** (`3–45s`, `<=10` refs) | Can execute an entire 30–45s bout in one `ONE_TAKE` (chained 4–8s segments ending in `"no cut"`) or a `CUTS` sequence (`9–16` timed shots with explicit count). Attach character sheets + location plate + up to 3–4 style/impact keyframe refs (`<<<image_1>>>..<<<image_10>>>`). Draft at `480p` (`2x precision` + `1x director`), pick best, upscale to `1080p`. |
| **`omni-1.2`** (`<=15s`, `<=6` refs) | Decompose the bout into 2–4 linked shots (`6–12s` each) using **`reference_images` (Mode B)** so kinetic velocity stays snappy without keyframe morph-dampening. Split strikes across cuts via `cut_on_action` at peak velocity. |
| **`veo-3.1`** (`8s` fixed) | Decompose into crisp `8s` micro-beats: Setup/Hold (`8s`) → Strike/Impact (`8s`, `cut_on_action`) → Aftermath/Landing (`8s`). Use `start_end_frames` only for locked pose-to-landing holds; imply sparks/debris through lighting flash + sound rather than tiny particles. |
| **`seedance-2.0`** (`<=15s`, `<=9` imgs) | Leverage `@Image` multi-ref locks with explicit camera-vector steering (`push-in`, `whip`, `drop`) and feed prior clip tails as video references for continuous momentum. |

---

## 4. Optional Art Director Handoff
When `action-fight` is selected for a project during pre-production or Pass A, notify `art_director` that **`templates/image/06_character_action_sheet_3zone.template.md`** is recommended for combatant characters—its dedicated **`ATTACK`** (signature move) and **`POWER`** (power-up bust) panels give video models direct pose and energy references.
