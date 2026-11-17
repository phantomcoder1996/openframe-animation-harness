# Video Template 02: Google Veo 3.1 (`Start Frame + End Frame` Interpolation & Ordered Cinematographic Prompt)

- **Target Model**: `Google Veo 3.1 (veo-3.1-generate / Vertex AI & Google Flow)`
- **Duration**: **<= 10.0 seconds** via API (`4s`, `6s`, `8s`); **fixed 8s in Google Flow** (Lite 10 / Fast 20 / Quality 100 credits). For 4–10 s frame-to-frame drafts in Flow, `Omni 1.1 Flash` is the cheaper default.
- **Conditioning Paradigm**: **Start Frame (`first_frame: Frame 0`) + End Frame (`last_frame: Frame N`)** generated via `04_veo_shot_start_frame.template.md` and `05_veo_shot_end_frame.template.md`.
- **Craft rules**: see `skills/generative-film-craft/SKILL.md`. The `Frame 0` → `Frame N` delta must be achievable with **one** camera move and **one** action; otherwise split the shot.

---

## Universal Placeholder Template

```text
[MODEL TARGET]: Google Veo 3.1 (veo-3.1-generate) | [DURATION]: {{duration_seconds}}s
[KEYFRAME CONDITIONING INPUTS]:
- first_frame (Frame 0 at 00:00): {{start_frame_uri}} (Prompt: keyframes/{{shot_id}}_frame_0_start.txt)
- last_frame (Frame N at 00:{{duration_seconds_2digit}}): {{end_frame_uri}} (Prompt: keyframes/{{shot_id}}_frame_N_end.txt)
- Chained From Prior Shot (RAG Continuity Link): {{chained_from_shot_uid_or_none}}
- Join Type to Prior Shot: {{continuous_take | deliberate_cut}} | Prior Clip End Camera Direction: {{prior_camera_direction_or_none}}

======================================================================
MODE A — VEO 3.1 FIRST & LAST FRAME INTERPOLATION PROMPT (PRIMARY):
======================================================================
[Transition & Kinematics: Starting from the exact initial pose in Frame 0, {{character_with_tag}} {{one_action_with_visible_beginning_and_end_using_pacing_verbs}}, resolving fluidly into the target pose of Frame N] + [Camera Trajectory: {{shot_size}}, {{focal_length}} lens, {{camera_angle}}, {{depth_of_field}}; camera {{one_camera_trajectory_verb_matching_F0_to_FN_delta}} smoothly bridging Frame 0 to Frame N{{, continuing the prior clip's camera direction if chained}}] + [Micro-Physics & Lighting Delta: {{cloth_hair_physics_and_lighting_shift_between_F0_and_FN}}] + [Timed Audio: 0.0–{{t1}} s: {{speaker}} says "{{line}}" {{body_state_while_speaking}}; {{t1}}–{{duration_seconds}} s: only after speaking, {{completes_action}}. SFX: {{tactile_foley_at_seconds}}. Ambient noise: {{continuous_environmental_room_tone}}.] Reference lock — Interpolate strictly along a physically natural trajectory between Frame 0 and Frame N while preserving the locked geometry and textures of {{all_spaced_flow_tags}}.

======================================================================
MODE B — ORDERED CINEMATOGRAPHIC PROMPT (INGREDIENTS FALLBACK):
======================================================================
[Subject & Action: {{full_subject_physical_and_wardrobe_description_with_spaced_tags}} {{one_action_with_visible_beginning_and_end}}] + [Shot & Camera: {{shot_size}}, {{focal_length}} lens, {{camera_angle}}, {{depth_of_field}}, ONE camera behaviour: {{camera_movement}}] + [Location: {{full_location_description_present_from_second_0_with_loc_tag}}] + [Style: {{visual_style_lock}}] + [Lighting: {{lighting_vector}}] + [Timed Sound & Dialogue: 0.0–{{t1}} s: {{speaker}} says "{{line}}" {{body_state}}; {{t1}}–{{duration_seconds}} s: only after speaking, {{completes_action}}. SFX: {{tactile_foley_at_seconds}}. Ambient noise: {{continuous_environmental_room_tone}}.] Reference lock — {{all_spaced_flow_tags}} are the exact supplied assets: preserve each asset's locked geometry, textures, and color benchmarks throughout the shot.
```

---

## Flow Routing Notes

- **Frames and Ingredients are mutually exclusive** in Flow's composer: `first_frame`/`last_frame` drops `reference_images`. When a start frame **and** a character lock are both needed, use `flow_continue`: `mode: "exact"` (invisible join, default) or `mode: "likeness"` (character held, small jump at the cut).
- **Dead air at the end of the prior take?** Set `first_frame_at` to the second where speech/action ends, and trim the prior clip at the same point in `flow_assemble`.
- **Long chains** (3+ `chain_previous` hops) soften and ghost the watermark. Re-anchor from a fresh `Frame 0` still or a deliberate cut.
