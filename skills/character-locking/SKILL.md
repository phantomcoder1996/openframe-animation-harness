---
name: character-locking
description: Lock recurring character visual identity, facial contours, proportions, hair topology, costume architecture, and Google Flow @tag handles. Generates 16:9 pure-white (#FFFFFF) 4-view turnaround sheets (front, three-quarter turned left, left profile, back) with a top-right circular-arc head-and-shoulders close-up, plus multi-character collage guidance for tight reference budgets.
---

# Character Consistency & Locking Skill

This skill creates deterministic, reproducible visual specifications and multi-angle turnaround reference sheets for recurring characters, preventing character drift across video diffusion models (Veo 3.1, Gemini Omni Flash, Seedance, Wan).


## 1. The Anatomy of Character Locking

Single-prompt video generation inherently suffers from anatomical morphing and facial drift. To achieve visual ground truth, characters must never be described with vague adjectives like "handsome young man" or "cute girl". They must be defined via **Deterministic Character DNA**:

1. **Facial Geometry & Proportions**: Explicit cranial shape, jaw contour, eye spacing, nose profile, and chin structure.
2. **Hair Topology**: Exact volumetric geometry, strand texture, parting direction, and color highlights under lighting.
3. **Costume Architecture**: Garment cut, fabric weight, seam construction, layering order, and exact hex/pantone benchmarks.
4. **Distinctive Visual Anchors**: High-contrast unique visual markers (e.g. oversized brass goggles, a notched ear, a patterned vest) that force diffusion attention heads to anchor identity.

## 2. Google Flow `@tag` Handle Convention & Tag Hygiene

In Google Flow and multimodal conditioning platforms, uploaded assets are bound to prompt tokens via `@tag` references (e.g. `@Barnaby_Turnaround`, `@Layan_Casual`).

### Rules for Flow Tags:
- **Format**: `@CharacterName_Descriptor` (e.g., `@Barnaby_Turnaround`, `@Barnaby_Injured`).
- **Tag Hygiene**: Always leave **whitespace on both sides** of an `@tag` reference within prompts (e.g., `Barnaby @Barnaby_Turnaround steps forward`, never `Barnaby@Barnaby_Turnaround`).
- **Reference Lock Mandate**: In any video prompt using an `@tag`, enforce a canonical Reference Lock block in the prompt metadata:
  ```
  Reference lock — @Barnaby_Turnaround is the exact supplied character identity anchor; maintain identical facial topography, hair volume, goggle geometry, and sweater knit texture in every frame.
  ```

## 3. The 4-View Character Turnaround Sheet Prompt (`16:9`, `#FFFFFF`)

Reference turnaround sheets are generated on a **pure white background (`#FFFFFF`)** in **`16:9`** before video generation begins, matching the bundled plugin layout reference **`assets/character_sheet_layout_ref.jpg`**. This **5-zone layout structure** is fixed regardless of animation style (always insert the active project's own Master Style Lock — never copy the identity, clothing, or art style of the layout reference):

- **Left ~75% of canvas (4 full-body views, one horizontal row, identical height scale, head to shoes):** `front`, `three-quarter turned left`, `left profile`, `back`, arms relaxed at the sides.
- **Right ~25% of canvas (dedicated 5th column beside the back view, upper half):** a large **front-facing head-and-shoulders close-up cut cleanly at the bottom by a smooth circular arc**, with clean empty white space below it.
- **No text, no labels.**
- **Layout-Only Reference Rule:** Attach `<plugin_root>/assets/character_sheet_layout_ref.jpg` as a layout-only reference whenever generating a character turnaround sheet (budgeting 1 slot of the image model's reference limit), and explicitly state in prose that it governs **layout, view angles, spacing, and circular-arc close-up placement only**.

### Turnaround Sheet Prompt Template:

```
[PROJECT STYLE LOCK: medium, line weight/surface, shading/fills, proportions, palette discipline] character turnaround sheet, 16:9, pure white background (#FFFFFF): [rendering traits matching project style]. Follow ONLY the five-zone layout, view angles, spacing, and upper-right circular-arc close-up placement of the attached layout reference image (keeping the project's own style, character, and wardrobe). Across the left three-quarters of the canvas, four full-body views of the same [character subject] from head to shoes in one row, same scale: front, three-quarter turned left, left profile, back, arms relaxed at the sides. In the dedicated upper-right column beside the back view with empty white space beneath it, a large front-facing head-and-shoulders close-up of the same character cut cleanly at the bottom by a smooth circular arc. [Deterministic Identity DNA: age, build, skin tone, facial geometry, hair topology, expression]. [Costume Architecture: top-to-bottom garments, colors, footwear, distinctive visual anchors]. No text, no labels.
```

### Multi-Character Collage (For Tight Reference Caps)

When a video model or UI caps reference images (e.g., **Kling 4.5's common 6-reference budget**), pack **2 characters onto a single 16:9 pure-white (`#FFFFFF`) composite sheet** — side-by-side (`LEFT` / `RIGHT`) or stacked (`TOP` row / `BOTTOM` row), same scale, generous white gutter so silhouettes never touch, **no text, no labels**. In the video prompt's `REFERENCES` block, explicitly map each character to its region inside the composite image.

## 4. World-State Timeline & Wardrobe Variations

When a character undergoes a physical change (wardrobe change, injury, aging, or disguises), **do not describe it inline in a random shot**. Generate a dedicated **Variation Sheet** keyed to that appearance state (e.g. `@Barnaby_StealthSuit`) and record the state change in `world_state_timeline.json`.

- **In Google Flow**, a saved cast member referenced as `asset:<name>` triggers `CHARACTER LOCK`, which pins face, hair, build, proportions, rendering style, **and the saved wardrobe**. For a wardrobe change, pass `outfit: "<new wardrobe description>"` on that scene so the lock keeps identity while replacing the clothing. Otherwise the lock fights your prompt.

## 5. Identity Rules for Video Prompts

1. **Repeat the full DNA in every prompt.** Separate generations share no memory. Restate face, hair, wardrobe, and distinctive anchors in every keyframe and video prompt, even with the reference attached.
2. **Design from description, not real-person photos.** Create cast with `flow_character` + `describe` (a free Nano Banana portrait) or from your own turnaround. Uploaded photos of real-looking people may work for stills, but Flow can refuse **every video** with them under its prominent-people policy. This applies to photoreal projects too: describe the person rather than uploading one.
3. **Keep the face in frame** while the character performs an action. Identity drifts fastest when the face leaves and re-enters the frame.
4. **Positive-only identity locks.** Write *"emerald-green eyes"*, never *"not blue eyes"*.
5. **One consistent character per clip is safest.** For multi-character dialogue, prefer shot-reverse-shot coverage over long two-shots (see `shot-transition-planner`).

---

## 6. Google Flow MCP Integration (`flow_*`, 0 Credits)

When the `flow` MCP server is available:
1. **Check Existing Cast**: Call `flow_characters` and `flow_assets` before creating a duplicate character.
2. **Create Reusable Flow Character**: Call `flow_character` with the character's visual description (`describe`, preferred) or your rendered turnaround image. Avoid uploading photos of real-looking people (video refusals). Flow creates a reusable cast member referenceable as `asset:<name>`.
3. **In-Place Restyling**: Use `flow_character_edit` (with `look`) to restyle an existing character's portrait for free while preserving their name, personality, and voice across all referencing scenes.
4. **Render 4-View Sheet**: Use `flow_generate` (image mode, 0 credits) or `flow_agent_images` to render the `16:9` pure-white (`#FFFFFF`) turnaround sheet, poll with `flow_wait`, and link the downloaded file into `movie_memory.db`.
