---
name: veo-omni-prompt-builder
description: Construct empirically optimized production video prompts adhering to the distinct conditioning paradigms of Gemini Omni (<= 10.0s window conditioned on Reference Materials with timecoded sub-beats and Positive Lock Stack) and Google Veo 3.1 (Start Frame Frame 0 + End Frame Frame N interpolation syntax plus 5-part cinematographic formula).
---

# Veo 3.1 & Gemini Omni Directorial Prompt Builder Skill

This skill formats video generation prompts tailored to the distinct architectures and conditioning inputs of **Gemini Omni** (`gemini-omni-1.1-flash`) and **Google Veo 3.1**, integrating Google Flow `@tag` handles, **Movie Continuity RAG Database** media links, and positive-only lock stacks.

> [!IMPORTANT]
> Load `generative-film-craft` first. Its rules (one camera move, one action with a beginning and end, dialogue inside the timeline, positive-only phrasing, renderability matrix, continuity modes) are **mandatory** for every prompt this skill produces, whatever the genre or art style.

---

## 1. Model Paradigm Comparison & Routing Rules

| Parameter | **Gemini Omni (`gemini-omni-1.1-flash`)** | **Google Veo 3.1 (`veo-3.1-generate`)** |
| :--- | :--- | :--- |
| **Hard Duration Ceiling** | **$\le 10.0$ seconds** (single performance or 2–3 timecoded cuts within 10s) | **$\le 10.0$ seconds** (4s, 6s, 8s discrete clips or 10s timestamp compound) |
| **Primary Visual Conditioning** | **Reference Materials (`image_0..N`)**: Character 4-view turnaround (`@char_*`), Empty Location Plate (`@loc_*`), Hero Prop Sheet (`@prop_*`), Voice Anchor (`@voice_*`). | **Start Frame (`Frame 0`) + End Frame (`Frame N`)**: Pre-composited shot keyframes generated via Multi-Image Fusion (`Frame 0`) and Delta-Edit (`Frame N`). |
| **What the Text Prompt Must Do** | Bind reference roles, protect the location plate from being cloned as a start frame, choreograph timecoded `[MM:SS - MM:SS]` sub-beats, and enforce the Positive Lock Stack. | Direct the **camera trajectory, pacing verbs, physical transition delta, and native synchronous audio** bridging `Frame 0` $\to$ `Frame N` without re-describing static pixels. |
| **Best Shot Types (Hybrid Routing)** | Character acting, lip-synced dialogue, multi-character emotional exchanges, and multi-reference 10s sequences. | Complex mechanical camera arcs (cranes, orbits, tracking), macro prop physics, lighting/state transitions, and precision match cuts. |
| **Google Flow Durations & Cost** | `4/6/8/10s`. 360p = 4/5/6/7 credits, 720p = 7/10/12/15 credits. **Default for drafts and frame-to-frame transitions.** | **Fixed 8s** in Flow. Lite 10, Fast 20, Quality 100 credits (Quality needs a raised `max_credits`). |

### Universal Prompt Order (Both Models)
Regardless of template labels, information flows in this order: **1. Subject & action → 2. Shot size & camera move → 3. Location → 4. Visual style → 5. Lighting → 6. Sound & dialogue timeline.** Front-load the subject and the single action; the model weights early tokens most.

---

## 2. Gemini Omni Prompt Architecture ($\le 10.0\text{s}$ + Reference Materials)

### Why This Structure Works Best for Omni:
1. **`environment-reference-only` Directive**: Without explicit instructions, attaching a Master Location Plate causes the video model to clone the location plate's wide camera angle as Frame 0. Specifying *"use as environment reference only: do not inherit its camera angle, take only the architectural space and textures"* lets Omni frame close-ups and reverse angles freely inside the locked room.
2. **Timecoded Sub-Beats (`[00:00 - 00:03]`, `[00:03 - 00:07]`)**: Explicitly partitioning the $\le 10\text{s}$ clip into 2–3 timed beats prevents the model from rushing all motion into the first 2 seconds.
3. **Positive-Only Lock Stack**: Modern attention heads anchor on named nouns even when negated (*"no blue eyes"* summons blue; *"she is never holding the phone"* puts a phone in her hand). State every identity, blocking, and prop-state boundary **positively**.
4. **Dialogue Inside the Beats, Never in a Separate Block**: When spoken lines sit in their own `DIALOGUE` section, the model picks the order itself and usually acts first, speaks second. Put each quoted line **inside the timecoded beat at the exact second it is said**, and state its order relative to the action (*"says X with her hands still; only after saying it, she taps the lamp"*).
5. **Picture Follows Dialogue Explicitly**: The model never infers visuals from what is said. If a line implies something visible, describe that visual in the same beat.
6. **One Action, One Camera Move**: Each beat carries one action with a clear beginning and end. The whole clip carries one named camera behaviour. Open-ended activity (*"keeps working"*) loops aimlessly; two camera moves fight.

### Canonical Omni Structured Template:
```text
[GOAL]: Generate a <DURATION>-second <SHOT_TYPE> performance in <PROJECT_STYLE> (<NARRATIVE_INTENT>): <Subject> <single action with a beginning and an end>.

[INPUT ROLES / REFERENCE MATERIALS]:
- image_0 / @char_tag (<char_uri>): Strict character facial identity, hair silhouette, proportions, and wardrobe anchor.
- image_1 / @loc_tag (<loc_uri>): Use as environment reference only — take architectural space, surface textures, and color palette; do not use as a starting frame or inherit its camera angle; frame the shot with the camera setup below.
- image_2 / @prop_tag (<prop_uri>): Hero prop geometry, scale, and material finish anchor.
- audio_0 / @voice_tag (<audio_uri>): Vocal timbre, acoustic profile, and lip-sync cadence anchor.

[CAMERA]:
- Camera Setup: <Shot Size>, <Focal Length> lens equivalent, <Camera Angle>, ONE named camera behaviour (<locked-off static | slow push-in | slow pull-back | orbit | crane up | tracking alongside>).
- 180° Stage Axis: <Screen direction and gaze vector>.
- Continuation (if chained): <camera keeps moving in the same direction as the end of the previous clip, e.g. "keeps drifting slowly backward">.

[LOCATION]:
<Full location description, present from the first second; restate it fully even when @loc_tag is attached>.

[STYLE & LIGHTING]:
- Style: <Project style lock, repeated verbatim in every prompt>.
- Lighting Vector: <Key light direction & color>, <Fill light>, <Practical light sources>.

[SCENE & STAGING AT 00:00]:
<Full character description (face, hair, wardrobe) and physical staging of characters, props, and spatial coordinates at shot start>.

[TIMELINE — ACTION, DIALOGUE & SOUND (00:00 - 00:0<DURATION>)]:
- [00:00 - 00:0<BEAT_1>]: <Beat 1. If a line is spoken here, quote it here: @char_tag says "<line>" while <hands/body state>. Describe any visual the line implies.>
- [00:0<BEAT_1> - 00:0<DURATION>]: <Beat 2. State order explicitly: "only after saying it, @char_tag <completes action>". The action ends visibly before the clip ends.>

[VOICE & SOUNDSTAGE]:
- Voice: @char_tag speaks in a <delivery style> voice matching @voice_tag ; lines are spoken exactly as quoted in the timeline, at the stated seconds.
- Audio Stems: Diegetic sound only — <Ambience room tone> + <Tactile Foley SFX tied to timeline seconds>.

[CONSTRAINTS & POSITIVE LOCK STACK]:
- Style lock: <Positive assertion of rendering style and palette>.
- Character lock: <Positive assertion of immutable facial/eye/wardrobe traits>.
- Blocking lock: <Positive assertion of screen-left / screen-right positions that hold for the whole shot>.
- State lock: <Explicit inert-vs-active timing and fixed orientation for any prop, e.g. "the lid stays at the top in every frame">.
- Reference lock: @char_tag , @loc_tag , and @prop_tag are the exact supplied reference materials; preserve each asset's locked geometry, surface textures, and color benchmarks throughout.
```

> [!TIP]
> **Negation scope:** a negated *instruction about how to use an input* ("do not inherit its camera angle") is fine because it names no visible object. A negated *visible element* ("no phone", "no crowd", "no blue eyes") summons that element. Exclude visible content only by describing what **is** there.

---

## 3. Google Veo 3.1 Prompt Architecture (`Frame 0` + `Frame N` Interpolation & 5-Part Formula)

### A. Primary Mode: First & Last Frame Interpolation (`veo_interpolation_prompt`)
When supplying `first_frame` (`Frame 0`) and `last_frame` (`Frame N`) to Veo 3.1:
- **Do NOT bloat the prompt re-describing static background furniture or clothing colors**—Veo already reads those from the `Frame 0` and `Frame N` pixels.
- **DO focus 100% of the prompt on**:
  1. **Camera Trajectory & Optical Shift** matching the visual delta between `Frame 0` and `Frame N`.
  2. **Pacing & Transition Verbs** (*"smoothly pivots"*, *"gradually pushes in"*, *"fluidly shifts posture from X in Frame 0 to Y in Frame N"*).
  3. **Secondary Micro-Physics** (fabric drape, dust motes, water ripples, lighting color shift).
  4. **Native Synchronous Audio on a timeline** (each spoken line in quotes `"..."` at the second it's said, with its order vs. the action; `SFX: ...` tied to seconds; `Ambient noise: ...`).
  5. **Camera momentum continuity**: when `Frame 0` is the last frame of the previous clip (`chain_previous`), continue the camera in the **same direction** it was moving at the end of that clip.
- **Keep the two keyframes compatible with one move**: if the `Frame 0` → `Frame N` delta needs two camera moves (e.g. push-in *and* orbit) or a location change, split it into two shots.

```text
[TRANSITION & KINEMATICS]: Starting from the exact composition of Frame 0 (<start_frame_uri>), <Character @char_tag> <executes ONE focused action with a clear beginning and end, using pacing verbs>, resolving seamlessly into the target pose of Frame N (<end_frame_uri>).
[CAMERA TRAJECTORY]: <Shot Size>, <Focal Length> lens, <Camera Angle>, <Depth of Field>; camera executes ONE <smooth pacing verb + movement trajectory> bridging Start Frame (Frame 0) to End Frame (Frame N)<; if chained: continuing the <direction> movement of the previous clip>.
[MICRO-PHYSICS & LIGHTING DELTA]: <Subtle cloth/hair physics, volumetric dust/light shift from Frame 0 to Frame N>.
[TIMED AUDIO]: 0.0–<t1> s: <Character> says in a <delivery> voice, "<Spoken line>" <with hands still / while walking>; <t1>–<N> s: only after speaking, <completes action>. SFX: <Tactile material sound triggers at seconds>. Ambient noise: <Continuous environmental room tone>.
Reference lock — Interpolate strictly along a physically plausible trajectory between Frame 0 and Frame N while preserving the locked identity of @char_tag , @loc_tag , and @prop_tag .
```

### B. Companion Mode: Ordered Cinematographic Prompt (`generation_prompt`)
For Ingredients-to-Video or text-led pre-visualization, follow the universal prompt order. Subject and action first, then a single named camera behaviour:

`[Subject & Action] + [Shot Size & ONE Camera Move] + [Location] + [Visual Style] + [Lighting] + [Timed Sound & Dialogue]`

Repeat the **full** character, wardrobe, and location descriptions here even when references are attached. Generations share no memory.

---

## 4. Prompt Failure Modes & Fixes

| Symptom in the render | Likely cause in the prompt | Fix |
| :--- | :--- | :--- |
| Character acts first, speaks after | Dialogue in a separate block | Move the line into the timeline at its exact second; state the order explicitly |
| Unwanted object appears | It was named, even negated | Remove the noun; describe the positive setup that excludes it |
| Aimless looping motion | Open-ended activity verb | One action with a visible start and finish |
| Camera jitters or fights itself | Two camera moves (prose + technique) | Keep exactly one |
| Hard jump cut mid-clip | Timestamped new location | Introduce the destination from second 0 without a timestamp, or make the cut intentional |
| Subject slides sideways | Turn requested during a tracking shot | Keep them straight; change the environment instead |
| Jerk at a continuation join | Camera momentum reversed | Continue the previous clip's camera direction |
| Lid/cap jumps ends; liquid frozen in straw | Flipping objects; transparent straw | Fixed orientation stated positively; opaque straw in both still and video prompt |
| Garbled burned-in captions | Text not suppressed | Keep `on_screen_text` false; add captions in post |
| Visual doesn't match a line ("Downhill!") | Visual implied only by dialogue | Describe the visual at the same second |
| Sharpness "snap" or ghosted watermark after several chained clips | Long `chain_previous` chain from soft last frames | Re-anchor from a clean still or cut after 2–3 hops |

---

## 5. Google Flow MCP Execution (`flow_*`)

When executing video generation through the `flow` MCP server:
1. **Pre-Flight Check**: Call `flow_status` to confirm session sign-in, active project, and credit balance. Call `flow_techniques` if you want to append one of Flow's 39 preset camera/transition `technique` IDs. **Use at most one technique per scene** and don't write a competing camera move in prose.
2. **Plan in One Call**: Send all scenes of a sequence in a single `flow_generate` call so `scene-01…N` numbering, `chain_previous`, and `reference_previous` resolve cleanly.
3. **Credit Cap & Polling**: Queue clips via `flow_generate` with an explicit `max_credits` cap (default 25) and poll with `flow_wait` until `finished: true`. If a clip completes in Flow without downloading locally, call `flow_download` (free)—**never** regenerate and pay twice.
4. **Composer Constraint (`first_frame` vs `reference_images`)**:
   - Flow's composer accepts **either** `first_frame` / `last_frame` (Veo `Frame 0` $\to$ `Frame N` interpolation, or `chain_previous`) **or** `reference_images` (Omni / locked character & environment), **never both**.
   - Whenever a shot needs a start frame (or continuation from a prior clip's last frame) **and** a locked character/avatar together, call `flow_continue` instead (Flow's agent mode):
     - `mode: "exact"` (I2V, default): invisible join on the exact last frame; character references are ignored. **Best for almost all continuous shots.**
     - `mode: "likeness"` (R2V): honours the character reference but only approximates the opening frame, so expect a small jump. Hide it behind a cut.
   - `first_frame_at: <s>`: when a take ends with dead air, extract the continuation frame where speech/action ends and trim the prior clip at the same timestamp in `flow_assemble`.
   - `outfit: "..."`: when a `CHARACTER LOCK`ed cast member (`asset:<name>`) changes clothes in a scene, pass the new wardrobe so the lock keeps face/hair/build but swaps clothing.
5. **Video-to-Video Restyle**: Use `flow_edit` to relight, change weather, or remove objects from an existing Flow video clip.
6. **No Burned-In Text**: `flow_generate` already wraps prompts with a no-subtitles instruction. Pass `on_screen_text: true` only when an in-world sign or title card is the point of the shot.
7. **QA Before Approval**: Inspect every clip frame by frame at ~8 fps (morphs happen mid-motion). Diagnose failures with §4 before re-rolling.
