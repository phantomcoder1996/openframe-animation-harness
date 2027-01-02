---
name: previs-to-video
description: Directs cinematographer Pass B when styling a 3D blocking/previs video (.mp4) into final animation via video-reference conditioning (Omni 1.2 Flash, Seedance 2.0, Kling 3.0 Omni). Covers reference attachment priority, dummy-to-character & proxy-to-asset role binding, preserving exact 3D camera/geometry/motion timing while completely replacing 3D primitive surfaces with locked 2D/stylized art, layering facial acting & secondary cloth/hair motion over rigid blocking, and syncing dialogue/SFX timestamps to exact previs beats (zero API calls).
---

# 3D Previs-to-Final Video Prompting (`previs-to-video`)

Use this skill during **`cinematographer` Pass B** whenever a shot is conditioned on a rendered **3D blocking / previs video clip** (`.mp4` from Blender or Three.js/Remotion) alongside locked character, prop, and location style sheets (`video_ref` / `reference_images` video mode).

> **Core Principle:** The 3D previs clip owns **camera angle, focal length, 3D room architecture, furniture orientation, spatial proportions, prop trajectories, and frame-by-frame motion timing**. The attached character/prop/location sheets + Master Style Lock own **character identity, facial performance, textures, lighting mood, brushwork, and final rendering medium**. Never let the two fight each other.

---

## 1. Mandatory Reference Attachment Priority (`reference_images`)

Attach references in strict priority order within the active model's `max_refs` cap (e.g., `<= 7` on `Omni 1.2 Flash`):

1. **3D Previs Video Clip (`.mp4` or `video:<title>`):** Exactly one previs clip matching the shot's duration and camera view.
2. **Every Visible Character Sheet (`asset:CHAR_<NAME>`):** Attach one sheet for **every** 3D dummy visible in the previs clip (never leave a visible dummy unmapped).
3. **Every Active Hero Prop Sheet (`asset:PROP_<NAME>`):** Attach sheets for any foreground/manipulated hero props represented by 3D proxies.
4. **Master Location / Texture Style Plate (`asset:LOC_<NAME>`):** Attach for painted materials, color script, brushwork, and lighting reference—**explicitly instructing** the model to inherit **camera angle and layout strictly from the 3D previs video**, using `asset:LOC_<NAME>` solely for surface textures, palette, and rendering style.

---

## 2. Five Mandatory Prompt Rules (Zero Dummy-Bleed & Zero Drift)

Every previs-guided video prompt still follows `generative-film-craft`'s canonical 6-part order (`Subject & Action → Shot Size & Camera Move → Location → Visual Style → Lighting → Timed Sound & Dialogue`) and MUST include these five explicit bindings:

1. **Explicit Dummy-to-Character Binding:**
   - Map every color-coded 3D dummy in the previs video unambiguously to its attached character sheet by silhouette/color and screen position (e.g., *"Transform the green-and-gold 3D mannequin on screen-left into `<Character A>` from `asset:CHAR_<A>`"*).
   - Repeat the character's key visual features (face, eyes, hair/headwear, wardrobe) positively so the model fully replaces the faceted 3D mannequin head and cylindrical limbs with expressive, on-model anatomy.
2. **Explicit Proxy-to-Prop & Room Reskinning (Preserve Geometry, Replace Surfaces):**
   - State positively: *"Follow the exact camera angle, framing, room layout, furniture orientation, spatial proportions, and frame-by-frame motion timing of the attached 3D previs video, completely replacing every untextured 3D primitive, faceted surface, and mannequin with richly rendered `<Master Style Lock>` artwork matching the textures and color palette of `asset:LOC_<NAME>` and `asset:PROP_<NAME>`."*
   - Explicitly lock background wall art, diagrams, shelving contents, and architectural fixtures from the 3D previs as **completely static and motionless**.
3. **Positive Final-Medium Override (No 3D-Toy / Low-Poly Carryover):**
   - Emphasize the final medium positively (e.g., *"100% hand-painted 2D storybook animation with organic expressive anatomy, soft painted folds, and crisp value contrast—smooth organic proportions throughout"*) so the video model paints over the 3D proxy instead of keeping plastic shading or rigid mannequin joints.
4. **Layer Expressive Performance & Secondary Motion Over Rigid Blocking:**
   - 3D previs dummies carry gross body timing (`anticipation → accent → overshoot → settle`) but lack faces, fingers, and cloth dynamics.
   - Explicitly direct **facial acting** (eyebrow arches, eye darts, smiles, startled widening, lip-synced speech), **natural articulated hands/fingers** (clean rigid separation from props), **secondary cloth/hair/hijab/garment follow-through**, and **stylized VFX** (replacing any glowing 3D previs light cones or solid arc tubes with luminous painterly energy matching the Master Style Lock).
5. **Strict Previs-Synced Timeline (`0.0s .. N.Ns`):**
   - Inspect the rendered 3D previs video (or its animation script) to read the **exact second** of every key blocking event (anticipation dip, release, flight exit, catch impact, switch click, flash ignition, energy arc retract, head turn).
   - Place every spoken line, lip-sync beat, and SFX cue inside the prompt's timeline at those **exact previs timestamps**—never write conflicting action timings that fight the reference clip's motion. State real-time speed cadence (`on 1s` for fast kinetic accents, `on 2s` for dialogue, `on 3s`/held for suspense pauses).

---

## 3. Pre-Dispatch Audit Checklist (Before Coordinator Spends Credits)

```text
[ ] 3D previs clip inspected frame-by-frame (framing, furniture orientation, lighting, snappy timing verified)
[ ] Previs clip duration matches the video model's discrete duration window (e.g., 4s / 6s / 8s)
[ ] Every visible 3D dummy has its asset:CHAR_* sheet attached and mapped by color/position in prose
[ ] Every active 3D prop proxy has its asset:PROP_* sheet attached and mapped in prose
[ ] asset:LOC_* is restricted explicitly to texture/palette/style (camera & layout locked to previs clip)
[ ] All dialogue and SFX timestamps match the exact seconds of the 3D previs blocking beats
[ ] Expressive facial acting, articulated hands, secondary cloth/hair motion, and painterly VFX layered over blocking
[ ] Background diagrams/fixtures locked static and motionless; prompt ends with "No music." (when external score is planned)
```
