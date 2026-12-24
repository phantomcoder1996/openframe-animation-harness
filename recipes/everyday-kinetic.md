---
id: everyday-kinetic
name: Everyday Real-Life Kinetic Storytelling
scope: [single_shot, multi_shot, sequence]
triggers:
  - everyday
  - real-life
  - slice of life
  - daily routine
  - street
  - cafe
  - commute
  - mundane action
  - comedy beat
compatible_models: [kling-4.5-preview, omni-1.2, veo-3.1, seedance-2.0]
preferred_take_shapes: [CUTS, ONE_TAKE]
optional_art_assets: []
---

# Recipe: Everyday Real-Life Kinetic Storytelling (`everyday-kinetic`)

A model-agnostic directing recipe for turning grounded, real-life settings (a street, a home, a café, a workplace) into vivid, high-craft animated sequences with strong visual contrast and personality.

---

## 1. When to Activate vs. Skip
- **Activate** when a grounded, non-fantasy scene benefits from elevating mundane objects and everyday environments into dynamic, expressive animation (e.g., morning rush, café mishap, street chase, workplace comedy).
- **Skip (Fallback to standard flow)** for straight talking-head explainers, pure UI demos, or fantasy/combat sequences (use `action-fight` instead).

---

## 2. Core Directing & Visual Rules (Model-Agnostic)

1. **Everyday Object as Hero Shot:** Pick one tangible everyday object (a coffee cup, a ball, a keycard, a frying pan) and push it huge into the foreground lens to anchor the beat and create instant depth.
2. **Choreograph Using the Environment:** Let characters interact physically with real architectural furniture—pivoting around a lamp post, dodging at a crosswalk, bracing against a doorway or glass partition—rather than acting in empty space.
3. **Dual Drawing / Motion Modes:** Contrast visual energy deliberately:
   - *Calm beats:* Simple, clean, restrained poses and still/locked-off framing.
   - *Sudden kinetic beats:* Snap into full sakuga energy (exaggerated foreshortening, smear frame, rapid camera push-in) to sell comedic or dramatic contrast.
4. **Simplified Place with One Real Light:** Simplify the real-world location into clean painted color shapes with one directional natural/practical light source (morning window slant, streetlamp pool, fluorescent hum)—never photoreal clutter.
5. **Human Punchline Ending:** Close the sequence on a small, relatable human reaction or visual joke (a spilled drop, a deadpan blink, an awkward recovery) in a clean medium or close-up shot.

---

## 3. Model Adaptation Matrix

| Active Allowlisted Model | How to Apply This Recipe |
| :--- | :--- |
| **`kling-4.5-preview`** (`3–45s`, `<=10` refs) | Run as a `CUTS` sequence (`4–8` timed shots) alternating locked calm beats with 1–2 high-energy sakuga bursts, closing on a `2–3s` deadpan reaction shot. |
| **`omni-1.2`** (`<=15s`, `<=6` refs) | Pair a `reference_images` (Mode B) kinetic shot with locked-off reaction shots; use `start_end_frames` (Mode A) for the macro hero-object push-in if exact framing is critical. |
| **`veo-3.1`** (`8s` fixed) | Split calm setup (`8s`), kinetic burst (`8s`), and punchline reaction (`8s`) into separate shots joined by `cut_on_action` or clean hard cuts. |
| **`seedance-2.0`** (`<=15s`, `<=9` imgs) | Combine hero-prop reference image + character sheet + simplified location plate for smooth foreground-to-midground camera pushes. |
