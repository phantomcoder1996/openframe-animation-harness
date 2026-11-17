# Video Template 01: Gemini Omni Model (`<= 10.0s` Reference-Materials Conditioned)

- **Target Model**: `Gemini Omni (gemini-omni-1.1-flash)` & Omni-class Reference-to-Video engines
- **Hard Duration Ceiling**: **<= 10.0 seconds** (`4s`, `6s`, `8s`, or `10s`)
- **Conditioning Paradigm**: **Reference Materials (`image_0..N` + `audio_0`)** — attaches Character 4-view Turnarounds (`@char_*`), Master Location Plates (`@loc_*`), Hero Prop Turnarounds (`@prop_*`), and Character Voice Anchors (`@voice_*`).
- **Style-agnostic**: `{{project_style_lock}}` carries the look (anime cel-shading, stylized 3D, photoreal 35 mm film, claymation, etc.). Repeat it verbatim in every shot.
- **Craft rules**: see `skills/generative-film-craft/SKILL.md`. One shot, one named camera move, one action with a beginning and an end; dialogue **inside** the timeline at its exact second; positive-only phrasing.

---

## Universal Placeholder Template (Single Performance Shot <= 10.0s)

```text
[MODEL TARGET]: Gemini Omni (gemini-omni-1.1-flash) | [DURATION]: {{duration_seconds}}s (Hard Ceiling: <= 10.0s)
[GOAL]: Generate a {{duration_seconds}}-second {{shot_type}} in {{project_style_lock}} ({{narrative_intent}}): {{subject}} {{single_action_with_visible_beginning_and_end}}.

[INPUT ROLES / REFERENCE MATERIALS]:
- image_0 / {{char_a_tag}} ({{char_a_uri}}): Strict character facial identity, eye color, headwear/hair silhouette, body proportions, and wardrobe anchor.
- image_1 / {{char_b_tag}} ({{char_b_uri}}): Secondary character identity, proportions, and wardrobe anchor (omit if single-character shot).
- image_2 / {{loc_tag}} ({{loc_uri}}): Use as environment reference only — do not use as a starting frame, do not inherit its camera angle; take only the architectural space, surface textures, and color palette.
- image_3 / {{prop_tag}} ({{prop_uri}}): Hero prop geometry, scale, and surface material anchor.
- audio_0 / {{voice_tag}} ({{voice_uri}}): Character vocal timbre, acoustic profile, and lip-sync cadence anchor ({{dialogue_duration_seconds}}s).

[CAMERA — ONE NAMED BEHAVIOUR]:
- Camera Setup: {{shot_size}}, {{focal_length}} lens equivalent, {{camera_angle}}, {{depth_of_field}}; camera: {{one_camera_behaviour}} (locked-off static | slow push-in | slow pull-back | orbit | crane up | tracking alongside).
- 180-Degree Stage Axis: {{axis_and_screen_direction}}.
- Continuation Momentum (chained shots only): {{continue_previous_clip_camera_direction_or_none}}.

[LOCATION — PRESENT FROM 00:00]:
{{full_location_description_restated_every_prompt}}

[STYLE & LIGHTING]:
- Style: {{project_style_lock}}.
- Lighting Vector: Key light: {{key_light_vector}}; Fill light: {{fill_light_vector}}; Practical accents: {{practical_light_sources}}.

[SCENE & STAGING AT 00:00]:
{{full_character_description_face_hair_wardrobe}}. {{initial_staging_and_spatial_coordinates}}

[TIMELINE — ACTION, DIALOGUE & SOUND (00:00 - 00:{{duration_seconds_2digit}})]:
- [00:00 - {{beat_1_end}}]: {{beat_1_action_or_line}} — e.g. {{char_a_tag}} says "{{line_1}}" with {{hands_body_state_while_speaking}}; {{visual_implied_by_line_if_any}}.
- [{{beat_1_end}} - 00:{{duration_seconds_2digit}}]: {{beat_2}} — e.g. only after saying it, {{char_a_tag}} {{completes_action}}; the action finishes visibly before the clip ends. SFX: {{foley_at_this_second}}.

[VOICE & SOUNDSTAGE]:
- Voice: {{speaker_name}} speaks in a {{vocal_delivery_style}} voice matching {{voice_tag}} ; every line is spoken exactly as quoted in the timeline, at the stated seconds.
- Audio Stems: Diegetic sound only — Ambience: {{ambience_stem_description}}; Foley/SFX: {{foley_stem_description}}.

[CONSTRAINTS & POSITIVE LOCK STACK]:
- Style lock: {{positive_style_assertion_held_in_every_frame}}
- Character lock: {{positive_character_identity_eye_and_wardrobe_assertion}}
- Blocking lock: {{positive_180_axis_positions_held_for_whole_shot}}
- State lock: {{explicit_inert_vs_active_timing_and_fixed_prop_orientation}}
- Reference lock: {{all_spaced_flow_tags}} are the exact supplied reference materials; preserve each asset's locked geometry, surface textures, and color benchmarks throughout the {{duration_seconds}}-second shot.
```

---

## Authoring Checklist

- [ ] The `[GOAL]` line names the subject and its **single** action up front.
- [ ] Exactly one camera behaviour. If a Flow `technique` preset is passed, the prose doesn't add a second move.
- [ ] Every quoted line sits in a timeline beat; the order of speech vs. action is stated ("only after saying it…").
- [ ] Any visual the dialogue implies is described in the same beat.
- [ ] No negated visible nouns anywhere. Exclusions are written as positive descriptions.
- [ ] The location is described from 00:00. A timestamped location change appears only where a hard cut is wanted.
- [ ] The action is renderable (see the renderability matrix in `generative-film-craft`): no throws/catches, hand-offs, debris, crowds, or turns during tracking.
- [ ] Full character, wardrobe, and location descriptions are repeated. Nothing relies on memory from earlier shots.
