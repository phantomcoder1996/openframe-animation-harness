# Template 06: Multi-Panel Scene Storyboard Previs Sheet

- **Target Models**: `Gemini 2.5 Flash Image (Nano Banana Pro)`, `GPT Image 2`, `Imagen 3`
- **Conditioning Role**: Generates a single composite multi-panel storyboard sheet (`3x2` 6-panel or `4x4` 16-panel grid) for directorial pre-visualization.

---

## Universal Placeholder Template

```text
Professional animation production storyboard presentation sheet for "{{scene_title}}" ({{scene_id}}), featuring {{panel_count}} sequential cinematic panels arranged in a clean {{grid_dimensions}} grid layout on a neutral dark-grey studio presentation board (#2B2B2B) with crisp white panel borders and technical shot labels beneath each frame, widescreen {{aspect_ratio}} panels.

[VISUAL STYLE & LIGHTING PROGRESSION]:
{{visual_style_lock}}. Lighting evolves sequentially across the sheet: {{lighting_progression_summary}}.

[CHARACTER & ASSET DNA]:
- {{character_a_summary_with_tag}}
- {{character_b_summary_with_tag}}
- {{location_and_prop_summary_with_tags}}

[SEQUENTIAL PANEL BREAKDOWN]:
- Panel 1 ({{shot_1_timecode}} | {{shot_1_size}}, {{shot_1_lens}}, {{shot_1_angle}}, {{shot_1_move}}): {{shot_1_visual_description_and_arrows}}.
- Panel 2 ({{shot_2_timecode}} | {{shot_2_size}}, {{shot_2_lens}}, {{shot_2_angle}}, {{shot_2_move}}): {{shot_2_visual_description_and_arrows}}.
- Panel 3 ({{shot_3_timecode}} | {{shot_3_size}}, {{shot_3_lens}}, {{shot_3_angle}}, {{shot_3_move}}): {{shot_3_visual_description_and_arrows}}.
- Panel 4 ({{shot_4_timecode}} | {{shot_4_size}}, {{shot_4_lens}}, {{shot_4_angle}}, {{shot_4_move}}): {{shot_4_visual_description_and_arrows}}.
- Panel 5 ({{shot_5_timecode}} | {{shot_5_size}}, {{shot_5_lens}}, {{shot_5_angle}}, {{shot_5_move}}): {{shot_5_visual_description_and_arrows}}.
- Panel 6 ({{shot_6_timecode}} | {{shot_6_size}}, {{shot_6_lens}}, {{shot_6_angle}}, {{shot_6_move}}): {{shot_6_visual_description_and_arrows}}.

[ART DIRECTION FOOTER]:
Consistent character proportions, wardrobe colors, and 180-degree spatial axis across all {{panel_count}} panels; subtle red directional arrows indicating camera movement; studio-grade pre-production storyboard quality.
```
