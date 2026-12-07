---
name: shot-transition-planner
description: Deconstruct continuous narrative scenes into micro-shots bounded by the active video model's max_duration_sec window (e.g., 8-10s Veo 3.1 / Omni 1.1, 15s Omni 1.2, 30s Seedance). Plans Motivated Cuts-on-Action, Shot-Reverse-Shot cycles, First-and-Last Frame interpolation, smooth cross-dissolves, audio J/L-cuts, and compound timestamp sequences.
---

# Shot Decomposition & Continuity Transition Planning Skill

This skill solves temporal degradation and single-clip duration ceilings by decomposing scenes into motivated micro-shots governed by classical continuity editing principles and **the active video model's `max_duration_sec`** (read from `model_registry.json` and the active `video-prompting_<model_group>` skill—never hardcoded to one provider).


## 1. Model-Bound Duration Window & Visual Pacing Rules

Each video model has its own temporal coherence ceiling (`max_duration_sec` in `model_registry.json`, e.g., `10.0s` for `Omni 1.1 Flash` / `Veo 3.1`, `15.0s` for `Omni 1.2`, `30.0s` for future `Seedance`). Decompose scenes into motivated shots within that active model's window:

| Shot Classification | Recommended Duration | Pacing & Model Rationales |
| :--- | :--- | :--- |
| **Establishing & Wide Shots** | **3 to 5 seconds** | Orients geography and mood without background warping. |
| **Medium Action Shots** | **4 to 8 seconds** | Captures a focused kinetic behavior (entering, sitting, reaching). |
| **Close-Up Reaction Shots** | **2 to 5 seconds** | Tight ocular and facial performances; brief timing prevents drift. |
| **Multi-Beat / Extended Dialogue** | **Up to `active_model.max_duration_sec`** | Use `10–15s` on `Omni 1.2` or up to `30s` on `Seedance` when sustained acting or dialogue benefits from fewer cuts. |
| **Macro & Prop Inserts** | **2 to 4 seconds** | Focuses on high-density UI or prop interactions. Maximizes stability. |

*Hard Rule: Never exceed `active_model.max_duration_sec` from `model_registry.json` for the target shot's `video_model`.*

### Per-Shot Content Budget (applies to every genre)
- **One camera move** (named explicitly), **one main action** with a visible beginning and end, **one location**.
- If a beat needs a second camera move, a turn while being tracked, or a new location, that's a **new shot**.
- Fragile actions (throw/catch, hand-offs, debris/particles, crowd reactions, vehicles turning, objects flipping) are **re-staged across a cut** (see the renderability matrix in `generative-film-craft`).

## 1b. Declare Every Join

For every pair of adjacent shots, declare the join type in `transition_to_next`. Unexplained position jumps read as errors:

| Join Type | Requirements |
| :--- | :--- |
| **Continuous Take** (`chain_previous` / `flow_continue exact`) | Same moment; the character physically moves into the next shot's starting position on screen; **camera continues in the same direction** it was moving at the end of the previous clip; location unchanged. Re-anchor or cut after 2–3 hops (long chains soften and ghost the watermark). |
| **Deliberate Cut** (cut-on-action, reverse angle, jump cut) | Different angle or shot size; continuity of eyelines, screen direction, wardrobe, and prop state. |
| **Cutaway / B-roll Insert** | Hands-free prop/environment insert placed via `flow_assemble` `inserts`. Hides time jumps and `likeness`-mode jumps. |
| **Keyframed Transition** (`first_frame` + `last_frame`) | Two pre-approved stills; use for whip-pan, before/after, match-cut, seamless loop. |
| **Smooth Cross-Dissolve** (`xfade=transition=fade`, `0.25–0.35s`) | Default intra-scene join between different camera angles/color tones when a hard cut feels abrupt; pair with `acrossfade` on room tone and calm end-frame holds (`tpad`) if natural `1.0x` V.O. needs extra breathing room. |

## 2. Transition Mechanics Taxonomy

When decomposing a scene, the director must specify the exact continuity transition connecting Shot $N$ to Shot $N+1$:

```
Continuous Narrative Scene
├── Shot 1: Establishing Wide (3-5s) ──> Establishes spatial volume and lighting
├── Shot 2: Medium Action (4-6s)     ──> Introduces character and primary movement
├── Shot 3: Cut-on-Action (2-3s)     ──> Inserts close-up at point of maximum velocity
├── Shot 4: Shot-Reverse-Shot (3-5s) ──> Cycles dialogue turns between characters
└── Shot 5: Resolving Cutaway (3-4s) ──> Captures environmental or prop reaction
```

### A. Cut-on-Action
Split continuous physical movement across two shots at the instant of maximum velocity.
- *Shot A (Medium)*: Inventor swings the heavy brass wrench downward. Visual cut happens at peak swing momentum.
- *Shot B (Close-Up)*: Wrench lands squarely on the iron valve; a single bright flash of light washes over the inventor's face. (Imply impact with light and sound; showers of sparks or debris break the model.)
- *Why it works*: The viewer's perceptual system tracks kinetic momentum, disguising slight diffusion discrepancies between separate clips.
- *Also use it for hand-offs and catches*: Shot A ends on the release; Shot B opens with the object already firmly in the receiving hand.

### B. Shot-Reverse-Shot Cycles (Dialogue Protection)
Never prompt two characters conversing in a shared two-shot frame for extended dialogue. Attention heads inevitably cross-contaminate facial features or voices.
- Alternate coverage: Character A speaking in Medium Close-Up (3–4s) $\to$ Hard cut to Character B listening/reacting (2–3s) $\to$ Return to Character A delivering punchline (3s).
- **Lock the camera for multi-clip dialogue.** Handheld framing isn't kept consistent from clip to clip. Use the same locked position and framing for each speaker's setup, and get energy from body movement (lean, weight shift, head tilt, shrug, gesture).

### C. Motivated Cutaways
Insert a neutral prop or environmental reaction (a ticking clock pendulum, steam venting from a valve, a tea kettle beginning to boil).
- Allows the scene to jump forward in narrative time or bridges slight continuity mismatches between two takes.

### D. First-and-Last Frame (F0/FN) Camera Arc Interpolation
For complex camera maneuvers (e.g. 180-degree tracking around a character), do not prompt an unconstrained camera pan from text alone.
- Generate locked still images: **Frame 0** (starting composition) and **Frame N** (destination composition).
- Feed both images to Veo 3.1 / Omni Flash with an interpolation prompt:
  `"Camera executes a smooth 180-degree counter-clockwise arc connecting Frame 0 to Frame N, maintaining consistent volumetric lighting and desk geometry throughout."`

### E. Timestamp Compound Prompting (Veo 3.1 Internal Cuts)
When a fast-paced sequence of 2–3 micro-beats fits within 10 seconds total, orchestrate it in a single generation using bracketed timestamps. **Every timestamped change of location or framing becomes a hard cut**, so use this only when you want those cuts:
```
[00:00-00:04] Wide establishing shot of the laboratory observatory...
[00:04-00:07] Hard cut to medium shot of the inventor adjusting the astrolabe...
[00:07-00:10] Close-up on the inventor smiling in revelation...
```
- **Seamless travel inside one take** (walking from an alley onto a seafront) must *not* be timestamped. Describe the destination from the first second instead (*"the lane levels out into a small morning market"*).
- **No turns in tracking shots.** If the camera travels ahead of or beside the subject, keep the subject moving straight and let the environment change around them.

### F. Acoustic Split Edits (J-Cuts & L-Cuts)
Offset audio by **12 to 24 frames (0.5 to 1.0 second)** relative to visual cuts:
- **J-Cut**: Incoming dialogue or sound effect begins playing before the video cuts to the new shot.
- **L-Cut**: Dialogue from the previous shot continues over the incoming reaction shot.
- Continuous audio streams fool the human ear into experiencing successive AI clips as a continuous reality.

---

## 3. Inter-Scene Transition Audit & Selection (`Scene N-1` → `Scene N`)

Never blindly stitch scenes with a generic `0.25s` fade. Before assembling any multi-scene cut, inspect the boundary between **Scene $N-1$** and **Scene $N$** and select the cleanest transition method:

### Step 1: Mandatory Boundary Inspection
Resolve the locked final shot of Scene $N-1$ and the locked opening shot of Scene $N$ from `movie_memory.db`, extract the **exact last frame of Scene $N-1$** and **exact first frame of Scene $N$** (`ffmpeg` or locked keyframe stills), and inspect them side-by-side for:
1. **Camera & Spatial Geometry:** Same room/lens/posture (match-cut candidate) vs. different framing/angle vs. completely new location/character.
2. **Lighting & Palette Shift:** Time-of-day jump (day → dusk → night) or sudden UI color-pop contrast.
3. **Action, Gaze & UI Continuity:** Whether a prop/UI element (`SESSION ERROR`, notification, mug) or gaze direction carries across the boundary.
4. **Audio Momentum:** Dialogue tail clearance, incoming room-tone shift, or SFX bridge opportunity.

### Step 2: Choose the Perfect Transition

| Boundary Condition (`N-1` End vs. `N` Start) | Recommended Transition | Implementation |
| :--- | :--- | :--- |
| **Matched framing/location** (e.g., `4:15 PM` → `8:30 PM` dusk-to-night) | **Matched-Geometry Dissolve** (`0.30–0.45s`) | `ffmpeg` `xfade=transition=fade` + `acrossfade` room tone; align framing beforehand so furniture/desk edges don't ghost. |
| **Major time jump or emotional/act reset** | **Dip-to-Black / Color-Flash** (`0.35–0.60s`) | `ffmpeg` `xfade=transition=fadeblack` (or `fadewhite` / brief `0.2s` hold) + `J-cut` incoming ambience. |
| **Perspective or screen-to-room shift** (e.g., macro UI → wide desk) | **Directional Wipe / Smooth Slide** (`0.25–0.35s`) | `ffmpeg` `xfade=transition=smoothleft` / `wipeleft` / `slideright` + `J/L-cut` (`0.35–0.75s`) audio overlap. |
| **Mismatched geometry, abrupt jump, or stylized time/topic jump** | **Remotion Motion-Comic Bridge** (`0.4–1.0s`) | Use **Remotion** (`remotion-create` / `remotion-markup` / `remotion-render` at `1280x720`, `24 fps`) to render a crisp motion-graphic bridge: comic panel swipe, clock/time-of-day card (`1:00 PM`, `4:15 PM`), spring-eased zoom/pan with motion blur, or UI terminal wipe. |
| **Needs continuous physical/camera motion between two distinct stills** | **Hyper-Frames Interpolation Bridge** (`0.8–1.5s`) | Generate a dedicated `first_frame` (last frame of Scene $N-1$) → `last_frame` (first frame of Scene $N$) hyper-frame clip (or `0`-credit intermediate whip-pan/zoom keyframe) and trim cleanly at the join. |
