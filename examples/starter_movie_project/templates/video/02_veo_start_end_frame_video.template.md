# Video Template 02: Google Veo 3.1 (`Start Frame + End Frame` Interpolation & 5-Part Cinematographic)

- **Target Model**: `Google Veo 3.1 (veo-3.1-generate / Vertex AI & Google Flow)`
- **Hard Duration Ceiling**: **<= 10.0 seconds** (`4s`, `6s`, `8s` discrete clips, or `10s` compound timestamp)
- **Conditioning Paradigm**: **Start Frame (`first_frame: Frame 0`) + End Frame (`last_frame: Frame N`)** generated via `04_veo_shot_start_frame.template.md` and `05_veo_shot_end_frame.template.md`.

---

## Universal Placeholder Template

```text
[MODEL TARGET]: Google Veo 3.1 (veo-3.1-generate) | [DURATION]: {{duration_seconds}}s (Hard Ceiling: <= 10.0s)
[KEYFRAME CONDITIONING INPUTS]:
- first_frame (Frame 0 at 00:00): {{start_frame_uri}} (Prompt: keyframes/{{shot_id}}_frame_0_start.txt)
- last_frame (Frame N at 00:0{{duration_seconds}}): {{end_frame_uri}} (Prompt: keyframes/{{shot_id}}_frame_N_end.txt)
- Chained From Prior Shot (RAG Continuity Link): {{chained_from_shot_uid_or_none}}

======================================================================
MODE A — VEO 3.1 FIRST & LAST FRAME INTERPOLATION PROMPT (PRIMARY):
======================================================================
[Camera Trajectory: {{shot_size}}, {{focal_length}} lens, {{camera_angle}}, {{depth_of_field}}; camera {{camera_trajectory_verb_matching_F0_to_FN_delta}} smoothly bridging Start Frame (Frame 0) to End Frame (Frame N)] + [Transition & Kinematics: Starting from the exact initial pose in Frame 0, {{character_with_tag}} {{pacing_verb_and_physical_transition_action}}, resolving fluidly into the target pose of Frame N] + [Micro-Physics & Lighting Delta: {{cloth_hair_particle_physics_and_lighting_shift_between_F0_and_FN}}] + [Native Audio: {{veo_spoken_dialogue_in_quotes}} SFX: {{tactile_foley_triggers}}. Ambient noise: {{continuous_environmental_room_tone}}.] Reference lock — Interpolate strictly along a physically natural trajectory between Frame 0 and Frame N while preserving the locked geometry and textures of {{all_spaced_flow_tags}}.

======================================================================
MODE B — VEO 3.1 5-PART CINEMATOGRAPHIC PROMPT (INGREDIENTS FALLBACK):
======================================================================
[Cinematography: {{shot_size}}, {{focal_length}} lens, {{camera_angle}}, {{depth_of_field}}, {{camera_movement}}] + [Subject: {{subject_physical_and_wardrobe_description_with_spaced_tags}}] + [Action: {{single_focused_kinematic_action_with_prop_tags}}] + [Context: {{set_architecture_cardinal_anchors_and_lighting_vector_with_loc_tag}}] + [Style & Ambiance: {{visual_style_lock}}. {{veo_spoken_dialogue_in_quotes}} SFX: {{tactile_foley_triggers}}. Ambient noise: {{continuous_environmental_room_tone}}. Reference lock — {{all_spaced_flow_tags}} are the exact supplied assets: preserve each asset's locked geometry, textures, and color benchmarks throughout the shot.]
```
