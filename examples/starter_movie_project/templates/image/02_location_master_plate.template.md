# Template 02: Master Location Plate (Empty Architectural Set)

- **Target Models**: `Gemini 2.5 Flash Image (Nano Banana Pro)`, `Imagen 3`
- **Conditioning Role**: Spatial & Architectural Anchor (`@loc_<name>`) for Omni `image_1` (`environment-reference-only`) and Veo `Frame 0` / `Frame N` background conditioning.
- **Why This Structure Works Best**: Declaring `EMPTY SET WITH ZERO CHARACTERS OR FIGURES PRESENT` prevents baking random people into the environment. Cardinal landmarks and directional lighting vectors lock the 180-degree axis across shots.

---

## Universal Placeholder Template

```text
Master cinematic environment reference plate for animation production, widescreen {{aspect_ratio}} format.
EMPTY SET WITH ZERO CHARACTERS OR FIGURES PRESENT.

[SET IDENTITY & OPTICAL FRAMING]:
Location Name: {{location_name}} (Google Flow Tag: {{flow_tag}} | Variant State: {{time_of_day_or_lighting_state}})
Camera & Lens: Wide establishing architectural view, {{focal_length}} lens equivalent, {{camera_height_and_angle}}, deep focus from foreground floor to far wall.
Architectural & Visual Style: {{visual_style_lock}}. {{architectural_materials_and_era_description}}.

[CARDINAL SPATIAL LAYOUT & 180-DEGREE STAGE AXIS]:
- North Boundary (Background Anchor): {{north_wall_landmarks}}
- South Boundary (Foreground / Camera Side): {{south_foreground_landmarks}}
- East Boundary (Camera-Right Anchor): {{east_wall_landmarks}}
- West Boundary (Camera-Left Anchor): {{west_wall_landmarks}}
- Center Staging Zone (Primary Action Axis): {{center_furniture_and_staging_area}}

[LIGHTING VECTORS & COLOR PALETTE BENCHMARKS]:
- Primary Key Light: {{key_light_source_angle_and_color_temp}}
- Secondary Fill Light: {{fill_light_source_and_color_temp}}
- Practical Lights (In-Scene Sources): {{practical_lamps_glowing_channels_or_screens}}
- Hex Palette Benchmarks: {{surface_1_name}} ({{hex_1}}), {{surface_2_name}} ({{hex_2}}), {{surface_3_name}} ({{hex_3}}), {{accent_light_name}} ({{hex_4}}).

[ATMOSPHERE & POSITIVE RENDER RULES]:
{{volumetric_atmosphere_dust_motes_or_reflections}}. Razor-sharp architectural geometry across all planes, authentic material textures ({{key_textures}}), the space is completely empty and still, an unoccupied set, a clean unlabeled plate.
```
