---
name: shot-keyframe-builder
description: Compose per-shot Start Frame (Frame 0) and End Frame (Frame N) image generation prompts for Google Veo 3.1 interpolation using Gemini 2.5 Flash Image (Nano Banana Pro) and Imagen 3. Applies Multi-Image Reference Fusion for Frame 0, the Delta-Edit Method anchored on Frame 0 for Frame N, and cross-shot keyframe chaining.
---

# Shot Keyframe Builder (`Frame 0` & `Frame N` Image Prompting Skill)

This skill bridges **isolated reference assets** (the Art Director's `16:9` `#FFFFFF` 4-view character turnarounds, `#808080` prop turnarounds, and empty Master Location Plates) and **shot cinematography** (the Cinematographer's camera angle, focal length, lighting vector, and blocking) into paired **Start Frame (`Frame 0`)** and **End Frame (`Frame N`)** still keyframe prompts for **Google Veo 3.1**.

---

## 1. Why Independent Start/End Prompts Fail (And How the Delta-Edit Method Solves It)

When `Frame 0` and `Frame N` are generated from two independent text prompts, the image model re-samples background architecture, furniture placement, lens distortion, and lighting vectors. When Veo 3.1 is forced to interpolate between two geometrically inconsistent frames, it resorts to an unnatural "dreamscape dissolve" or severe warping.

**The Golden Rule of Keyframe Pairs**:
1. **`Frame 0` (Start Frame at $t=0.0\text{s}$)** is generated via **Multi-Image Reference Fusion**, combining the locked `@char_*` turnaround, `@loc_*` empty master plate, and `@prop_*` turnaround (or chaining directly from the previous shot's `Frame N` when consecutive shots share an unbroken camera setup).
2. **`Frame N` (End Frame at $t=N\text{s}$)** is generated via the **Delta-Edit Method** anchored directly on `Frame 0`: feed `Frame 0` as the base image into Gemini 2.5 Flash Image (`Nano Banana Pro`) and instruct the model to keep all background geometry, wardrobe textures, and lighting vectors immutable while modifying **only** the camera trajectory delta and the character/prop end-state pose.

---

## 2. `Frame 0` (Start Frame) Multi-Image Fusion Prompt Formula

Use this exact structure when prompting `Frame 0`:

```text
[TASK]: Generate Shot <SHOT_ID> Start Keyframe (Frame 0 at t=0.0s) via multi-image reference fusion in 16:9 widescreen.
[REFERENCE INPUTS]:
- @char_tag (<char_uri>): Strict character facial identity, hair silhouette, proportions, and wardrobe anchor.
- @loc_tag (<loc_uri>): Master environment architecture, cardinal layout, and surface material anchor (use architectural space only; re-frame to the exact shot camera below).
- @prop_tag (<prop_uri>): Exact prop geometry, scale, and material finish anchor.
[CAMERA & OPTICS]: <Shot Size>, <Focal Length> lens equivalent, <Camera Angle>, <Depth of Field>, 180-degree stage axis compliant (<Screen Direction>).
[STAGING & INITIAL POSE AT t=0.0s]: <Detailed physical staging, character posture, gaze vector, hand-prop contact state, and spatial coordinates at the exact start of the shot>.
[LIGHTING & PALETTE]: <Primary Key Light vector>, <Secondary Fill Light vector>, <Practical lights>, <Hex color benchmarks>.
[POSITIVE CONTINUITY & ANTI-FUSION LOCKS]: <Style Lock>. Maintain crisp geometric separation between character hands and held props. Anatomically correct hands and limbs; fixed-orientation props shown in the orientation they keep for the whole shot; a clean unlabeled frame.
```

---

## 3. `Frame N` (End Frame) Delta-Edit Prompt Formula

Use this exact structure when prompting `Frame N` from `Frame 0`:

```text
[TASK]: Generate Shot <SHOT_ID> End Keyframe (Frame N at t=<DURATION>s) using the Delta-Edit Method anchored on <SHOT_ID>_Frame_0.
[BASELINE IMAGE ANCHOR]: Use <SHOT_ID>_Frame_0 (<start_frame_uri>) as the strict spatial, architectural, identity, and lighting baseline.
[IMMUTABLE ELEMENTS]: Retain the exact background architecture, shelf/wall alignment, character facial geometry, wardrobe colors, and primary lighting setup from Frame 0 without re-sampling.
[CAMERA TRAJECTORY DELTA (t=0.0s -> t=<DURATION>s)]: <Exact optical/framing shift from Frame 0 to Frame N, e.g., "Camera has pushed in 20% closer on a 35mm axis" or "Camera remains locked on the identical tripod framing">.
[SUBJECT & PROP POSE DELTA AT t=<DURATION>s]: Modify only the subject and prop state to their resolved end-of-shot pose: <Exact posture, gaze shift, facial expression, and prop state at t=<DURATION>s>.
[LIGHTING / STATE DELTA]: <Any in-shot lighting shift, e.g., "The photonic slate glow has shifted from emerald (#10B981) in Frame 0 to pulsing amber (#F59E0B) in Frame N, casting warm amber catchlights across the character's cheekbones">.
[POSITIVE CONTINUITY LOCK]: <Style Lock>. Preserve exact pixel-level architectural continuity with Frame 0 outside the specified camera and pose delta.
```

---

## 4. Cross-Shot Keyframe Chaining Protocol

Before drafting `Frame 0` for Shot $K$, check the **Movie Continuity RAG Database** (`continuity-rag-memory` skill) and the shot transition type:
1. **Direct Continuation / Continuous Camera Arc**: Reference `Shot K-1`'s `Frame N` (`end_frame_image_uri`) directly as the baseline anchor for `Shot K`'s `Frame 0`.
2. **Cut-on-Action (e.g., Medium Reach $\to$ Macro Hand Insert)**: Anchor `Shot K`'s `Frame 0` on the exact limb angle, lighting direction, and prop state established in `Shot K-1`'s `Frame N`, starting `Shot K` with the hand already closed around the prop to prevent finger-object fusion.
3. **Recurring Camera Setup (Shot-Reverse-Shot)**: When alternating between Character A (`Shot K`) and Character B (`Shot K+1`) and returning to Character A (`Shot K+2`), retrieve `Shot K`'s `Frame N` from the RAG database as the spatial/lighting baseline for `Shot K+2`'s `Frame 0`.
4. **Re-Anchor Long Chains**: Video last-frames soften over ~10 s and can carry a ghosted watermark. After 2–3 consecutive continuation hops, build `Frame 0` from the clean locked references (Multi-Image Fusion) instead of from an extracted video frame, and place a deliberate cut there.
5. **Dead-Air Endings**: If the prior clip ends with idle time, extract its continuation frame at the moment speech/action ends (`first_frame_at`), and note the matching trim for the editor.

---

## 5. Keyframe Rules That Prevent Video Failures

Keyframes are the video model's contract. Anything ambiguous in the still becomes a morph in the clip (see `generative-film-craft`):

1. **One-Move Pair**: The `Frame 0` → `Frame N` delta must be reachable with **one** camera move and **one** subject action. Two moves or a location change means two shots.
2. **Still ↔ Video Parity**: Every physical detail the video prompt depends on must already be true in the still, and stated identically in both prompts: opaque (not clear) straws/cups, the prop's orientation ("cap at the top"), which hand holds what, and wardrobe after an `outfit` change.
3. **Fixed Orientation for Rigid Props**: Bottles, phones, books, blades, and wands keep the same orientation in `Frame 0` and `Frame N`. Never design a pair that requires the object to flip end-over-end.
4. **Describe the Camera Positively**: Exclude unwanted elements by describing the setup, e.g. *"a fixed camera at her eye level, about 70 cm away"*, not *"she isn't holding the phone"*.
5. **Face in Frame**: The acting character's face stays visible in both frames unless the shot is a deliberate insert.
6. **Renderable End-States**: `Frame N` shows the action *completed* (door shut, switch off, cup set down), not mid-throw, mid-fall, or mid-handoff.

---

## 6. Google Flow MCP Integration (`flow_*`, 0 Credits)

Stills cost **0 credits** in Google Flow—lock every `Frame 0` and `Frame N` visually before spending any video credits:
1. **Batch `Frame 0` Stills**: Use `flow_agent_images` with `references` (attaching locked `@char_*`, `@loc_*`, `@prop_*` assets from `flow_assets` / `flow_characters`) and `scene_references` to render up to 50 on-model `Frame 0` keyframes in parallel at 0 credits, or `flow_generate` (image mode) for single frames.
2. **Delta-Edit `Frame N` Stills**: Generate `Frame N` anchored on `Frame 0`'s Flow asset (`asset:<Frame_0_title>`) via `flow_generate` (image mode) or `flow_agent_images` so background geometry and lighting stay immutable.
3. **Wait & Link**: Always poll with `flow_wait` until `finished: true`, verify titles with `flow_assets`, and link both `Frame 0` and `Frame N` paths into `movie_memory.db` (`cli.py db-link-media`).
4. **Inherit a Still's Look**: For sequential stills (storyboards, keyframe series), set `reference_previous: true` on scene *N* to pass scene *N−1*'s finished image as a reference and inherit its drawing, lighting, and palette.
5. **Wardrobe Changes on Locked Cast**: When `asset:<name>` triggers `CHARACTER LOCK` but the character is wearing something new, pass `outfit: "..."` so face/hair/build stay locked while clothing changes.
6. **Iterate While Free**: Fix composition, wardrobe, prop orientation, and lighting at the still stage. Video credits are spent only on approved keyframe pairs.
