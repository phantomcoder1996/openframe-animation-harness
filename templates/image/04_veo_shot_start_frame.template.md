# Template 04: Veo Shot Start Frame (`Frame 0` at $t=0.0\text{s}$ — Multi-Image Reference Fusion)

- **Target Models**: `Gemini 2.5 Flash Image (Nano Banana Pro)`, `Imagen 3`
- **Conditioning Role**: Generates the exact **Start Frame (`Frame 0`)** image (`<SHOT_ID>_frame_0.png`) for **Google Veo 3.1**'s `first_frame` slot and serves as the baseline for `Frame N`.

---

## Universal Placeholder Template

```text
[TASK]: Generate Shot {{shot_id}} Start Keyframe (Frame 0 at t=0.0s) via multi-image reference fusion, widescreen {{aspect_ratio}} format.

[REFERENCE INPUTS & ROLE BINDINGS]:
- Character Reference(s): {{char_tags_and_uris}} — Lock exact facial structure, eye color, hair/headwear silhouette, body proportions, and wardrobe textures.
- Environment Reference: {{loc_tag}} ({{loc_uri}}) — Lock architectural geometry, wall/floor materials, and furniture design; re-frame the space to match the exact [CAMERA & OPTICS] specification below.
- Prop Reference(s): {{prop_tags_and_uris}} — Lock exact prop scale, proportions, and material finish in State: {{frame_0_prop_state}}.
- Continuity Chain Reference (Optional — from Movie RAG DB): {{prior_shot_end_frame_uri_and_note}}

[CAMERA & OPTICS (t=0.0s)]:
- Shot Size & Framing: {{shot_size}} ({{framing_composition_notes}})
- Focal Length & Depth of Field: {{focal_length}} lens equivalent, {{depth_of_field}}
- Camera Angle & Height: {{camera_angle_and_height}}
- 180-Degree Stage Axis: {{screen_direction_lock}}

[STAGING & INITIAL POSE AT t=0.0s]:
{{detailed_frame_0_staging_posture_gaze_hand_positions_and_prop_placement}}

[LIGHTING VECTOR & COLOR PALETTE AT t=0.0s]:
- Lighting Stage: {{lighting_stage_name}}
- Key Light: {{key_light_vector_and_hex}}
- Fill Light: {{fill_light_vector_and_hex}}
- Practical / Prop Glow: {{practical_and_prop_light_at_t0}}

[POSITIVE STYLE & ANTI-FUSION LOCKS]:
{{visual_style_lock}}. Maintain crisp geometric boundary separation between hands, fingers, and {{prop_tags}}. Crisp, still, razor-sharp focus on {{focal_target}}, anatomically correct hands, a clean unlabeled frame. Fixed-orientation props are shown in the exact orientation they keep for the whole shot (e.g. cap at the top).
```
