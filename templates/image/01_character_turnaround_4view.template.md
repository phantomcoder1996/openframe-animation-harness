# Template 01: Character 4-View Turnaround Reference Sheet (`16:9`, `#FFFFFF`)

- **Target Models**: `Gemini 2.5 Flash Image (Nano Banana 2.1 / Pro)`, `Imagen 3`, `GPT Image 2`
- **Conditioning Role**: Canonical Character Identity Anchor (`@char_<name>`) for Omni/Kling reference conditioning and Veo `Frame 0` / `Frame N` multi-image fusion.
- **Why This Structure Works Best**: A single horizontal row of four full-body views (`front`, `three-quarter turned left`, `left profile`, `back`) at identical scale keeps body proportions and costume aligned, while the **top-right head-and-shoulders close-up cut at the bottom by a circular arc** locks fine facial features, eyes, and hair without cluttering the turnaround. Keep the sheet strictly **style-agnostic**: plug in the project's own Master Style Lock.

---

## Universal Placeholder Template

```text
{{visual_style_lock}} character turnaround sheet, 16:9, pure white background (#FFFFFF): {{rendering_traits_matching_project_style}}. Four full-body views of the same {{character_subject}} from head to shoes in one horizontal row, same scale: front, three-quarter turned left, left profile, back, and in the top right corner a head-and-shoulders close-up cut at the bottom by a circular arc. {{identity_dna_age_build_face_hair_expression}}. {{wardrobe_top_to_bottom_and_distinctive_details}}, arms relaxed at the sides. Uniform even lighting, identical proportions and costume across all four views and the close-up, crisp silhouettes, pure white background. No text, no labels.
```

---

## Field Notes

- **Canvas & Background:** `16:9`, solid pure white (`#FFFFFF`).
- **4 Full-Body Views (one row, same scale, head to shoes):** `front`, `three-quarter turned left`, `left profile`, `back`.
- **Top-Right Inset:** Head-and-shoulders close-up cut at the bottom by a circular arc.
- **Pose & Hygiene:** Arms relaxed at the sides; **no text, no labels**.
- **Style Lock:** Always fill `{{visual_style_lock}}` and `{{rendering_traits_matching_project_style}}` from the active project's Master Style Lock (e.g., 2D hand-drawn cel, stylized 3D, stop-motion, comic ink, etc.). Never hardcode a different project's style.
- **Multi-Character Collage (for tight reference caps, e.g., Kling 6-ref budget):** Combine **2 characters per 16:9 pure-white sheet** (top/bottom rows or left/right halves, generous white gutter, same scale, no text/labels) and describe each character's region in `REFERENCES`.
