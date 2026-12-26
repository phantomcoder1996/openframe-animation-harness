# Template 01: Character 4-View Turnaround Reference Sheet (`16:9`, `#FFFFFF`)

- **Target Models**: `Nano Banana 3` / `Nano Banana 2.1` / `Nano Banana Pro`, `Imagen 3`, `GPT Image 2`
- **Canonical Layout Reference Image**: `assets/character_sheet_layout_ref.jpg` *(bundled in the plugin — attach as a **layout-only** reference when the image model supports reference images!)*
- **Conditioning Role**: Canonical Character Identity Anchor (`@char_<name>`) for Kling 4.5 / Omni reference conditioning and Veo `Frame 0` / `Frame N` multi-image fusion.
- **Why This Structure Works Best**: Across the **left three-quarters** of the `16:9` pure-white canvas sit four full-body views (`front`, `three-quarter turned left`, `left profile`, `back`) in one horizontal row at identical scale; occupying its own dedicated **upper-right column beside the back view** sits a large **front-facing head-and-shoulders close-up cut at the bottom by a circular arc** (with clean empty white space underneath). This locks both body proportions and fine facial detail without overlap. Keep the sheet **style-agnostic**: always plug in the project's own Master Style Lock — never copy the identity, clothing, or anime style of `assets/character_sheet_layout_ref.jpg`.

---

## Universal Placeholder Template

```text
{{visual_style_lock}} character turnaround sheet, 16:9, pure white background (#FFFFFF): {{rendering_traits_matching_project_style}}. Match ONLY the 16:9 pure-white five-zone layout, spacing, view angles, and upper-right circular-arc close-up placement of the attached layout reference image (do not copy its character, clothes, or art style). Across the left three-quarters of the canvas, four full-body views of the same {{character_subject}} from head to shoes in one horizontal row, same scale, arms relaxed at the sides: front, three-quarter turned left, left profile, back. In the dedicated upper-right column beside the back view (with clean empty white space below it), a large front-facing head-and-shoulders close-up of the same character cut cleanly at the bottom by a smooth circular arc. {{identity_dna_age_build_face_hair_expression}}. {{wardrobe_top_to_bottom_and_distinctive_details}}. Uniform even lighting, identical proportions and costume across all four views and the close-up, crisp silhouettes, pure white background. No text, no labels.
```

---

## Field Notes

- **Layout Reference Attachment:** Pass `<plugin_root>/assets/character_sheet_layout_ref.jpg` as a layout-only reference (leaving room for up to 2 character identity seed images under Nano Banana's `max_refs: 3` cap).
- **Canvas & Background:** `16:9`, solid pure white (`#FFFFFF`).
- **Left ~75% (4 Full-Body Views, one row, same scale, head to shoes):** `front`, `three-quarter turned left`, `left profile`, `back`.
- **Right ~25% (Dedicated 5th Column, upper half):** Large **front-facing head-and-shoulders close-up** cut at the bottom by a smooth circular arc, with clean white space beneath.
- **Pose & Hygiene:** Arms relaxed at the sides; **no text, no labels**.
- **Style Lock:** Always fill `{{visual_style_lock}}` and `{{rendering_traits_matching_project_style}}` from the active project's Master Style Lock.
- **Multi-Character Collage (for tight reference caps, e.g., Kling 6-ref budget):** Combine **2 characters per 16:9 pure-white sheet** (left/right halves on a shared ground baseline or top/bottom rows, generous white gutter, true relative scale, no text/labels) and describe each character's region in `REFERENCES`.
