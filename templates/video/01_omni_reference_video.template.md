# Video Template 01: Gemini Omni Model (`<= 10.0s` Reference-Materials Conditioned)

- **Target Model**: `Gemini Omni (gemini-omni-1.1-flash)` & Omni-class Reference-to-Video engines
- **Hard Duration Ceiling**: **<= 10.0 seconds** (`4s`, `6s`, `8s`, or `10s`)
- **Conditioning Paradigm**: **Reference Materials (`image_0..N` + `audio_0`)** — attaches Character 4-view Turnarounds (`@char_*`), Master Location Plates (`@loc_*`), Hero Prop Turnarounds (`@prop_*`), and Character Voice Anchors (`@voice_*`).

---

## Universal Placeholder Template (Single Performance Shot <= 10.0s)

```text
[MODEL TARGET]: Gemini Omni (gemini-omni-1.1-flash) | [DURATION]: {{duration_seconds}}s (Hard Ceiling: <= 10.0s)
[GOAL]: Generate a {{duration_seconds}}-second {{shot_type}} animated performance ({{narrative_intent}}).

[INPUT ROLES / REFERENCE MATERIALS]:
- image_0 / {{char_a_tag}} ({{char_a_uri}}): Strict character facial identity, eye color, headwear/hair silhouette, body proportions, and wardrobe anchor.
- image_1 / {{char_b_tag}} ({{char_b_uri}}): Secondary character identity, proportions, and wardrobe anchor (omit if single-character shot).
- image_2 / {{loc_tag}} ({{loc_uri}}): Use as environment reference only — do not use as a starting frame, do not inherit its camera angle; take only the architectural space, surface textures, and color palette.
- image_3 / {{prop_tag}} ({{prop_uri}}): Hero prop geometry, scale, and surface material anchor.
- audio_0 / {{voice_tag}} ({{voice_uri}}): Character vocal timbre, acoustic profile, and lip-sync cadence anchor ({{dialogue_duration_seconds}}s).

[CAMERA & LIGHTING]:
- Camera Setup: {{shot_size}}, {{focal_length}} lens equivalent, {{camera_angle}}, {{camera_movement}}, {{depth_of_field}}.
- 180-Degree Stage Axis: {{axis_and_screen_direction}}.
- Lighting Vector: Key light: {{key_light_vector}}; Fill light: {{fill_light_vector}}; Practical accents: {{practical_light_sources}}.

[SCENE & STAGING]:
{{concise_initial_staging_and_spatial_coordinates}}

[MOTION & TIMECODED BEATS (00:00 - 00:0{{duration_seconds}})]:
- [00:00 - {{beat_1_end}}]: {{beat_1_kinematics_with_spaced_inline_tags}}
- [{{beat_1_end}} - 00:0{{duration_seconds}}]: {{beat_2_kinematics_and_spoken_dialogue_in_double_quotes}}

[DIALOGUE & SOUNDSTAGE]:
- Dialogue Delivery: {{speaker_name}} ({{voice_tag}}) says in a {{vocal_delivery_style}} voice, "{{spoken_dialogue_line}}" — ensure the voice matches {{voice_tag}} .
- Audio Stems: Diegetic sound only — Ambience: {{ambience_stem_description}}; Foley/SFX: {{foley_stem_description}}.

[CONSTRAINTS & POSITIVE LOCK STACK]:
- Style lock: {{positive_style_assertion_held_in_every_frame}}
- Character lock: {{positive_character_identity_eye_and_wardrobe_assertion}}
- Blocking lock: {{positive_180_axis_position_lock_never_flips}}
- State lock: {{explicit_inert_vs_active_timing_for_state_change_props}}
- Reference lock: {{all_spaced_flow_tags}} are the exact supplied reference materials; preserve each asset's locked geometry, surface textures, and color benchmarks throughout the {{duration_seconds}}-second shot.
```
