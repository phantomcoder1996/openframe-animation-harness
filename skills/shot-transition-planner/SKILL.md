---
name: shot-transition-planner
description: Deconstruct continuous narrative scenes into micro-shots strictly under the 10-second generative limit. Plans Motivated Cuts-on-Action, Shot-Reverse-Shot dialogue cycles, First-and-Last Frame interpolation pairs, audio J/L-cuts, and Veo 3.1 compound timestamp sequences.
---

# Shot Decomposition & Continuity Transition Planning Skill

This skill solves the single-clip temporal degradation and 10-second generation ceiling of video diffusion models (Google Veo 3.1 and Gemini Omni Flash) by deconstructing scenes into micro-shots governed by classical continuity editing principles.


## 1. The 10-Second Constraint & Visual Pacing Rules

Video models exhibit spatial crawling, background melting, and anatomical decay when tasked with rendering continuous sequences longer than 10 seconds. Narrative scenes must be systematically broken down into motivated micro-shots matching human visual comprehension:

| Shot Classification | Recommended Duration | Pacing & Model Rationales |
| :--- | :--- | :--- |
| **Establishing & Wide Shots** | **3 to 5 seconds** | Orients geography and mood. Holding beyond 5s without camera velocity induces background warping. |
| **Medium Action Shots** | **4 to 6 seconds** | Captures a singular, focused kinetic behavior (entering, sitting, reaching). |
| **Close-Up Reaction Shots** | **2 to 4 seconds** | Tight ocular and facial performances. Brief timing prevents diffusion drift into unnatural grimaces. |
| **Macro & Prop Inserts** | **2 to 3 seconds** | Focuses on high-density mechanical interactions (turning keys, clicking levers). Maximizes stability. |

*Hard Rule: No individual shot duration may exceed 10.0 seconds under any circumstance.*

**Engine durations in Google Flow:** `Omni 1.1 Flash` renders `4/6/8/10s`; `Veo 3.1` renders a **fixed 8s**. Budget Veo shots at 8 s and trim in assembly, or route shorter shots to Omni.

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
