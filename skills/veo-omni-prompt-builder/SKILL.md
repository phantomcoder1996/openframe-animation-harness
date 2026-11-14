---
name: veo-omni-prompt-builder
description: Construct empirically optimized production video prompts adhering to the distinct conditioning paradigms of Gemini Omni (<= 10.0s window conditioned on Reference Materials with timecoded sub-beats and Positive Lock Stack) and Google Veo 3.1 (Start Frame Frame 0 + End Frame Frame N interpolation syntax plus 5-part cinematographic formula).
---

# Veo 3.1 & Gemini Omni Directorial Prompt Builder Skill

This skill formats video generation prompts tailored to the distinct architectures and conditioning inputs of **Gemini Omni** (`gemini-omni-1.1-flash`) and **Google Veo 3.1**, integrating Google Flow `@tag` handles, **Movie Continuity RAG Database** media links, and positive-only lock stacks.

---

## 1. Model Paradigm Comparison & Routing Rules

| Parameter | **Gemini Omni (`gemini-omni-1.1-flash`)** | **Google Veo 3.1 (`veo-3.1-generate`)** |
| :--- | :--- | :--- |
| **Hard Duration Ceiling** | **$\le 10.0$ seconds** (single performance or 2–3 timecoded cuts within 10s) | **$\le 10.0$ seconds** (4s, 6s, 8s discrete clips or 10s timestamp compound) |
| **Primary Visual Conditioning** | **Reference Materials (`image_0..N`)**: Character 4-view turnaround (`@char_*`), Empty Location Plate (`@loc_*`), Hero Prop Sheet (`@prop_*`), Voice Anchor (`@voice_*`). | **Start Frame (`Frame 0`) + End Frame (`Frame N`)**: Pre-composited shot keyframes generated via Multi-Image Fusion (`Frame 0`) and Delta-Edit (`Frame N`). |
| **What the Text Prompt Must Do** | Bind reference roles, protect the location plate from being cloned as a start frame, choreograph timecoded `[MM:SS - MM:SS]` sub-beats, and enforce the Positive Lock Stack. | Direct the **camera trajectory, pacing verbs, physical transition delta, and native synchronous audio** bridging `Frame 0` $\to$ `Frame N` without re-describing static pixels. |
| **Best Shot Types (Hybrid Routing)** | Character acting, lip-synced dialogue, multi-character emotional exchanges, and multi-reference 10s sequences. | Complex mechanical camera arcs (cranes, orbits, tracking), macro prop physics, lighting/state transitions, and precision match cuts. |

---

## 2. Gemini Omni Prompt Architecture ($\le 10.0\text{s}$ + Reference Materials)

### Why This Structure Works Best for Omni:
1. **`environment-reference-only` Directive**: Without explicit instructions, attaching a Master Location Plate causes the video model to clone the location plate's wide camera angle as Frame 0. Specifying *"use as environment reference only: do not inherit its camera angle, take only the architectural space and textures"* lets Omni frame close-ups and reverse angles freely inside the locked room.
2. **Timecoded Sub-Beats (`[00:00 - 00:03]`, `[00:03 - 00:07]`)**: Explicitly partitioning the $\le 10\text{s}$ clip into 2–3 timed beats prevents the model from rushing all motion into the first 2 seconds.
3. **Positive-Only Lock Stack**: Modern attention heads anchor on named nouns even when negated (*"no blue eyes"* summons blue). State every identity, blocking, and prop-state boundary **positively**.

### Canonical Omni Structured Template:
```text
[GOAL]: Generate a <DURATION>-second <SHOT_TYPE> animated performance (<NARRATIVE_INTENT>).

[INPUT ROLES / REFERENCE MATERIALS]:
- image_0 / @char_tag (<char_uri>): Strict character facial identity, hair silhouette, proportions, and wardrobe anchor.
- image_1 / @loc_tag (<loc_uri>): Use as environment reference only — take architectural space, surface textures, and color palette; do not use as a starting frame or inherit its camera angle.
- image_2 / @prop_tag (<prop_uri>): Hero prop geometry, scale, and material finish anchor.
- audio_0 / @voice_tag (<audio_uri>): Vocal timbre, acoustic profile, and lip-sync cadence anchor.

[CAMERA & LIGHTING]:
- Camera Setup: <Shot Size>, <Focal Length> lens equivalent, <Camera Angle>, <Camera Movement>.
- 180° Stage Axis: <Screen direction and gaze vector>.
- Lighting Vector: <Key light direction & color>, <Fill light>, <Practical light sources>.

[SCENE & STAGING]:
<Concise physical staging of characters, props, and spatial coordinates at shot start>.

[MOTION & TIMECODED BEATS (00:00 - 00:0<DURATION>)]:
- [00:00 - 00:0<BEAT_1>]: <First kinematic beat with inline @tags padded by spaces on both sides>.
- [00:0<BEAT_1> - 00:0<DURATION>]: <Second kinematic beat + lip-synced dialogue delivery in double quotes>.

[DIALOGUE & SOUNDSTAGE]:
- Dialogue Delivery: <Character> says in a <delivery style> voice, "<Spoken dialogue line>" — ensure the voice matches @voice_tag .
- Audio Stems: Diegetic sound only — <Ambience room tone> + <Tactile Foley SFX>.

[CONSTRAINTS & POSITIVE LOCK STACK]:
- Style lock: <Positive assertion of animation rendering style and palette>.
- Character lock: <Positive assertion of immutable facial/eye/wardrobe traits>.
- Blocking lock: <Positive assertion of screen-left / screen-right positions that never flip>.
- State lock: <Explicit inert-vs-active timing for any glowing or moving prop>.
- Reference lock: @char_tag , @loc_tag , and @prop_tag are the exact supplied reference materials; preserve each asset's locked geometry, surface textures, and color benchmarks throughout.
```

---

## 3. Google Veo 3.1 Prompt Architecture (`Frame 0` + `Frame N` Interpolation & 5-Part Formula)

### A. Primary Mode: First & Last Frame Interpolation (`veo_interpolation_prompt`)
When supplying `first_frame` (`Frame 0`) and `last_frame` (`Frame N`) to Veo 3.1:
- **Do NOT bloat the prompt re-describing static background furniture or clothing colors**—Veo already reads those from the `Frame 0` and `Frame N` pixels.
- **DO focus 100% of the prompt on**:
  1. **Camera Trajectory & Optical Shift** matching the visual delta between `Frame 0` and `Frame N`.
  2. **Pacing & Transition Verbs** (*"smoothly pivots"*, *"gradually pushes in"*, *"fluidly shifts posture from X in Frame 0 to Y in Frame N"*).
  3. **Secondary Micro-Physics** (fabric drape, dust motes, water ripples, lighting color shift).
  4. **Native Synchronous Audio** (spoken dialogue in quotes `"..."`, `SFX: ...`, `Ambient noise: ...`).

```text
[CAMERA TRAJECTORY]: <Shot Size>, <Focal Length> lens, <Camera Angle>, <Depth of Field>; camera executes a <smooth pacing verb + movement trajectory> bridging Start Frame (Frame 0) to End Frame (Frame N).
[TRANSITION & KINEMATICS]: Starting from the exact composition of Frame 0 (<start_frame_uri>), <Character @char_tag> <fluidly executes single focused action with pacing verbs>, resolving seamlessly into the target pose of Frame N (<end_frame_uri>).
[MICRO-PHYSICS & LIGHTING DELTA]: <Subtle cloth/hair physics, volumetric dust/light shift from Frame 0 to Frame N>.
[NATIVE AUDIO]: <Character says in a [delivery] voice, "[Spoken line]".> SFX: <Tactile material sound triggers>. Ambient noise: <Continuous environmental room tone>.
Reference lock — Interpolate strictly along a physically plausible trajectory between Frame 0 and Frame N while preserving the locked identity of @char_tag , @loc_tag , and @prop_tag .
```

### B. Companion Mode: 5-Part Cinematographic Prompt (`generation_prompt`)
For Ingredients-to-Video or text-led pre-visualization, front-load optical specifications within the first 15 words:
$$\text{Veo 3.1 5-Part Prompt} = [\text{Cinematography}] + [\text{Subject}] + [\text{Action}] + [\text{Context}] + [\text{Style \& Ambiance + Audio}]$$

---

## 4. Google Flow MCP Execution (`flow_*`)

When executing video generation through the `flow` MCP server:
1. **Pre-Flight Check**: Call `flow_status` to confirm session sign-in, active project, and credit balance. Call `flow_techniques` if you want to append one of Flow's 39 preset camera/transition `technique` IDs.
2. **Credit Cap & Polling**: Queue clips via `flow_generate` with an explicit `max_credits` cap (default 25) and poll with `flow_wait` until `finished: true`. If a clip completes in Flow without downloading locally, call `flow_download` (free)—**never** regenerate and pay twice.
3. **Composer Constraint (`first_frame` vs `reference_images`)**:
   - Flow's composer accepts **either** `first_frame` / `last_frame` (Veo `Frame 0` $\to$ `Frame N` interpolation, or `chain_previous`) **or** `reference_images` (Omni / locked character & environment), **never both**.
   - Whenever a shot needs a start frame (or continuation from a prior clip's last frame) **and** a locked character/avatar together, call `flow_continue` instead (which drives Flow's agent mode and supports both).
4. **Video-to-Video Restyle**: Use `flow_edit` to relight, change weather, or remove objects from an existing Flow video clip.
