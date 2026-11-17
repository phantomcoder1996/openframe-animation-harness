# Template 05: Veo Shot End Frame (`Frame N` at $t=N\text{s}$ — The Delta-Edit Method)

- **Target Models**: `Gemini 2.5 Flash Image (Nano Banana Pro)` (Image-to-Image / Conversational Edit Mode), `Imagen 3`
- **Conditioning Role**: Generates the exact **End Frame (`Frame N`)** image (`<SHOT_ID>_frame_N.png`) for **Google Veo 3.1**'s `last_frame` slot.
- **Why This Structure Works Best**: Anchoring directly on `Frame 0` and modifying *only* the delta (camera shift, character pose shift, lighting shift) preserves background geometry and prevents Veo from dissolving or morphing.

---

## Universal Placeholder Template

```text
[TASK]: Generate Shot {{shot_id}} End Keyframe (Frame N at t={{duration_seconds}}s) using the Delta-Edit Method anchored directly on {{shot_id}}_Frame_0, widescreen {{aspect_ratio}} format.

[BASELINE IMAGE ANCHOR]:
- Primary Input Image: {{shot_id}}_Frame_0 ({{start_frame_uri}}) — Use this exact image as the strict spatial, architectural, wardrobe, and identity baseline.
- Additional Asset Reference (if a new prop/character enters frame): {{optional_new_asset_tags_and_uris}}

[IMMUTABLE ELEMENTS (DO NOT ALTER FROM FRAME 0)]:
Retain the exact background architecture ({{immutable_background_landmarks}}), 180-degree screen positions ({{screen_direction_lock}}), character facial structure, headwear/hair geometry, and garment folds outside the moving limbs.

[CAMERA TRAJECTORY DELTA (t=0.0s -> t={{duration_seconds}}s)]:
{{camera_delta_instruction}}

[SUBJECT & PROP POSE DELTA AT t={{duration_seconds}}s]:
Modify only the character posture, facial expression, and prop state to their resolved end-of-shot positions:
- {{character_a_delta}}
- {{character_b_delta}}
- {{prop_state_delta}}

[LIGHTING & ATMOSPHERIC DELTA AT t={{duration_seconds}}s]:
{{lighting_shift_delta_description}}

[POSITIVE CONTINUITY LOCK]:
{{visual_style_lock}}. Outside the specified camera, pose, and lighting deltas above, preserve pixel-accurate architectural and character continuity with {{shot_id}}_Frame_0. Anatomically correct hands and limbs, a clean unlabeled frame.
```
