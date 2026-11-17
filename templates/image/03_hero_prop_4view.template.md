# Template 03: Hero Prop 4-View Reference Sheet (`#808080`)

- **Target Models**: `Gemini 2.5 Flash Image (Nano Banana Pro)`, `Imagen 3`
- **Conditioning Role**: Object Permanence & Anti-Fusion Anchor (`@prop_<name>`) for Omni `image_2` conditioning and Veo `Frame 0` / `Frame N` fusion.
- **Why This Structure Works Best**: Documenting both the **Inert State** and **Active State** prevents props from pre-activating in video diffusion attention heads.

---

## Universal Placeholder Template

```text
Prop reference sheet — four views on a flat neutral studio grey background (#808080):
[VIEW 1 — ISOMETRIC 3/4 VIEW]: Full three-quarter perspective view showing overall 3D form, thickness, and structural proportions, entire object centered.
[VIEW 2 — TOP-DOWN ORTHOGRAPHIC]: Flat 90-degree overhead view showing exact face layout, engravings, dials, or display surface geometry.
[VIEW 3 — SIDE PROFILE]: 90-degree side profile view showing exact thickness, bevels, hinges, or mounting hardware.
[VIEW 4 — MACRO SURFACE & STATE DETAIL]: Extreme macro close-up focusing on material textures, micro-scratches, and the distinction between Inert State ({{inert_state_brief}}) and Active State ({{active_state_brief}}).

Lighting & presentation: Clean neutral studio product lighting — soft key upper left, even fill right. Consistent scale, proportions, and materials across all four panels. The prop stands alone on the plain backdrop, presented as an unlabeled, clean product reference.

PROP DNA ({{prop_name}} — Google Flow Tag: {{flow_tag}} | Classification: {{prop_classification}}):
{{visual_style_lock}}. Physical form & scale: {{exact_dimensions_and_silhouette}}. Primary materials & hex colors: {{casing_surface_textures_and_hex_codes}}.
- INERT STATE (Default when unpowered/closed): {{detailed_inert_appearance}}.
- ACTIVE STATE (When triggered in shot): {{detailed_active_appearance}}.
Anti-fusion handling rule: Rigid solid boundary; when held by a character, fingers rest strictly on {{grip_zone}} without overlapping or warping {{functional_face_zone}}.
```
