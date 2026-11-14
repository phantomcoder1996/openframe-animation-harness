---
name: character-locking
description: Lock recurring character visual identity, facial contours, proportions, hair topology, costume architecture, and Google Flow @tag handles. Generates 4-view turnaround sheet image prompts on neutral grey (#808080) and establishes Reference Locks to prevent generative character drift across scenes.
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

## 3. The 4-View Character Turnaround Sheet Prompt

Reference turnaround sheets are generated on a neutral grey background (`#808080`) using an image engine (Gemini 2.5 Flash Image / Nano Banana Pro / Midjourney) before video generation begins.

### Turnaround Sheet Prompt Template:

```
A professional animation character model sheet turnaround on a neutral grey studio backdrop (#808080).
Arranged in a precise 4-column lineup:
- Column 1: Full-body front-facing standing pose with matching front-facing portrait.
- Column 2: Full-body left profile view (90-degree left) with left profile portrait.
- Column 3: Full-body right profile view (90-degree right) with right profile portrait.
- Column 4: Full-body rear view directly from behind with rear cranial portrait.

SUBJECT: [Detailed Character Name]
[Deterministic Facial Geometry: e.g. Stylized 3D character, soft heart-shaped jawline, high cheekbones, wide-set circular emerald-green eyes, short upturned button nose, subtle dusting of copper freckles across the bridge.]
[Hair Topology: e.g. Volumetric chestnut-brown hair sculpted in chunky stylized 3D locks, swept diagonally from right to left, side tufts extending over the ears, matte texture.]
[Costume Architecture: e.g. Heavy mustard-yellow chunky cable-knit wool sweater, thick ribbed turtle neck collar, worn beneath an unbuttoned moss-green heavy canvas utility vest with dual bronze snap-closure pockets, dark charcoal straight-cut trousers, rugged brown leather work boots with brass eyelets.]
[Distinctive Visual Anchors: e.g. Oversized round brass-framed flight goggles resting high on the forehead with tinted cyan lenses and a distressed dark brown leather strap.]

LIGHTING & RENDER:
Uniform neutral studio key lighting, soft even fill, zero harsh shadows. Neutral relaxed expression, mouth closed, hands resting at sides. Pristine stylized 3D animation aesthetic with soft subsurface scattering, clean sharp silhouettes, no perspective fish-eye distortion, no text labels, no watermarks, no background clutter.
```

## 4. World-State Timeline & Wardrobe Variations

When a character undergoes a physical change (wardrobe change, injury, aging, or disguises), **do not describe it inline in a random shot**. Generate a dedicated **Variation Sheet** keyed to that appearance state (e.g. `@Barnaby_StealthSuit`) and record the state change in `world_state_timeline.json`.

---

## 5. Google Flow MCP Integration (`flow_*`, 0 Credits)

When the `flow` MCP server is available:
1. **Check Existing Cast**: Call `flow_characters` and `flow_assets` before creating a duplicate character.
2. **Create Reusable Flow Character**: Call `flow_character` with the character's visual description or rendered turnaround image. Flow creates a reusable cast member referenceable as `asset:<name>`.
3. **In-Place Restyling**: Use `flow_character_edit` (with `look`) to restyle an existing character's portrait for free while preserving their name, personality, and voice across all referencing scenes.
4. **Render 4-View Sheet**: Use `flow_generate` (image mode, 0 credits) or `flow_agent_images` to render the `#808080` turnaround sheet, poll with `flow_wait`, and link the downloaded file into `movie_memory.db`.
