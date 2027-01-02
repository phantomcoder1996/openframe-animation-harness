---
name: generative-film-craft
description: Field-tested rules for how generative video models (Veo 3.1, Gemini Omni Flash, Nano Banana stills via Google Flow) actually behave. Covers prompt order, timeline-bound dialogue, positive-only phrasing, one-camera-move discipline, renderable vs. fragile actions, continuity modes (exact vs likeness), QA, and assembly. Genre-agnostic (anime, 3D, live-action-style, documentary, commercial). Load this before writing ANY story beat, keyframe prompt, or video prompt.
---

# Generative Film Craft: Model-Behavior Rules

This skill holds the craft learnings that apply to **every** production in this studio, whatever the genre, art style, or runtime (anime short, stylized 3D feature, photoreal drama, music video, product film). Other skills tell you *what* to write. This one tells you how the models will **misread** it and how to write so they don't.

> Every downstream skill (`shot-transition-planner`, `shot-keyframe-builder`, `character-locking`, `location-locking`, `hero-prop-locking`, and any active `video-prompting_<model_group>` skill) must follow these rules. If a rule here conflicts with an older example elsewhere, **this skill wins**.

---

## 1. The Ten Commandments of Video Prompting

1. **One continuous shot, one camera move, one main action per clip.** Two camera instructions fight each other, and open-ended activity loops.
2. **Every action has a visible beginning and end.** Write *"clicks the switch off"* or *"takes one decisive pull"*, not *"wanders"*, *"works on the knot"*, or *"keeps typing"*. Keep the acting character's face in frame while they act.
3. **Dialogue lives inside the timeline, at the second it is spoken.** Never put lines in a separate `DIALOGUE` block. If you do, the model chooses the order itself, and it usually acts first and speaks second.
4. **State the order of speech vs. action explicitly.** `0.0–1.2 s: she says "Watch this." with her hands still; 1.2–2.5 s: only after saying it, she taps the lamp.`
5. **The model never infers visuals from dialogue.** If a line implies something visible ("Downhill!", "It's on fire!", "Look, the door's open"), describe that visual at the **same second**.
6. **Never name what you don't want.** Naming an object, even negated, summons it ("she is never holding the phone" puts a phone in the shot). Describe the setup **positively** instead ("a fixed camera at her eye level, about 70 cm away").
7. **Repeat full descriptions in every prompt.** Separate generations share no memory. Re-state character, wardrobe, location, style, and lighting each time, even when references are attached.
8. **Write in English and in prompt order** (see §2).
9. **Keep text off the screen.** Signs, captions, and titles are added in post. Video models burn in garbled captions unless told otherwise (Flow's `flow_generate` already wraps prompts with a no-text instruction; only set `on_screen_text: true` when an in-world sign or title card is the point of the shot).
10. **Design for what the model renders well** (see §3). A story beat that can't be rendered reliably must be re-staged, cut around, or moved to post.

---

## 2. Canonical Prompt Order

Every video prompt (and every keyframe still prompt, minus sound) follows this order:

| # | Block | What goes here |
| :-- | :--- | :--- |
| 1 | **Subject & action** | Who does what: the single action with a beginning and an end, **plus each character's exact spatial position relative to foreground/midground/background objects** (e.g., standing behind the west end of the workbench, left of the doorway). |
| 2 | **Shot size & camera move** | One named behaviour: `locked-off static`, `slow push-in`, `slow pull-back`, `orbit`, `crane up`, `tracking alongside`, `handheld`. |
| 3 | **Location** | The set and **exact scene/view angle** (e.g., referencing a named `VIEW` from the multi-angle location sheet), described from the first second (no timestamped location changes, see §5). |
| 4 | **Visual style** | The project's style lock (anime cel-shading, stylized 3D, 35 mm film photoreal, etc.). |
| 5 | **Lighting** | Key/fill/practical direction, colour, and time of day. |
| 6 | **Sound & dialogue timeline** | Second-by-second beats with every spoken line placed at the exact second it's said, plus SFX/ambience. |

Structured templates (Omni `[GOAL] … [LOCK STACK]`, Veo interpolation) may label their sections differently, but the information must still flow in this order, and dialogue must still sit **inside** the timed beats.

---

## 3. Renderability Matrix (Design for the Model's Strengths)

| ✅ Renders reliably | ⚠️ Breaks easily: re-stage, cut around, or do it in post |
| :--- | :--- |
| Walking, running, riding **in a straight line** | Many small moving pieces: confetti, sparks, splashes, flying debris, smashing crates |
| Talking, reacting, facial performance | Crowds reacting in unison |
| Reaching, hugging, sitting, standing, turning the head | Anything thrown, falling, or caught |
| Opening/closing a door, flipping a switch | Objects appearing out of nowhere |
| Light, weather, or time-of-day changing | Props passing between hands |
| Slow camera push/pull/orbit/crane | Vehicles turning; characters turning while the camera tracks them |
| One continuous location | In-scene text, signage, UI screens with legible copy |
| One consistent character per clip | Objects flipping end-over-end (lids/caps jump ends mid-turn) |
| | Liquid rising in transparent tubes/straws; transparent containers being drunk from |

**Re-staging patterns:**
- **Throw/catch or hand-off** → split it: Shot A ends on the release; Shot B starts with the incoming prop or with the object *already* in the receiver's hands (see `hero-prop-locking`). When showing a throw/toss in Shot A, describe a **natural gravity-curved parabolic trajectory** with realistic forward momentum and weight, aimed explicitly **along the thrower's eyeline toward the off-screen receiver's screen-edge position** (exiting cleanly across the side edge toward the receiver rather than floating vertically upward), and match that incoming entry vector in Shot B.
- **Visible-Character Reference Parity (No Unreferenced Cameos / OTS):** Every character visible anywhere in the frame—even a blurred foreground over-the-shoulder edge—must have their character reference sheet attached. If a character's reference sheet is **not** attached (or to keep a clean reveal for the reverse shot), frame a clean single shot with that character completely off-screen rather than adding an unreferenced OTS shoulder.
- **Particles/debris/explosions** → imply them: a reaction shot, a light flash on faces, a sound cue, or a single large slow element in place of many small ones.
- **Crowd reaction** → a single representative reaction in close-up.
- **Turning while tracked** → keep the subject moving straight and let the environment change around them, or cut.
- **Fixed-orientation objects** (bottles, phones, books, swords, wands) → state the orientation positively and keep it fixed: *"the cap stays at the top in every frame."*
- **Drinking** → opaque cups/straws (matte paper or solid-coloured) in **both** the still and the video prompt, or drink from the rim.
- **Demonstrations with held objects** → hold the object still near the camera while talking; show the demo as a separate hands-free insert shot.

---

## 4. Camera Discipline

- **Name the camera behaviour explicitly** in every shot. An unnamed camera drifts.
- **One camera instruction per shot.** If you use a Flow preset (`flow_techniques`, 39 presets across `camera`, `product`, `transition`, `image`), pass **one** `technique` ID and don't write a second competing move in prose.
- **Lock the camera across multi-clip dialogue/talking scenes.** Handheld framing is not kept consistent from clip to clip. Create energy through **body movement** (lean, weight shift, head tilt, shrug, gesture), not camera sway. Reserve handheld for single, self-contained shots.
- **No turns inside tracking shots.** If the camera travels ahead of or beside a subject, asking them to turn makes them slide sideways in frame.
- **Match camera momentum across continuations.** When a clip continues from the previous clip's last frame, check the direction the camera was moving at the end (drifting back, pushing in, panning left) and **continue in the same direction** (*"keeps drifting slowly backward"*). Reversing momentum at the join creates a visible jerk.

---

## 5. Time, Space & Cuts

- **A timestamped location change becomes a hard cut.** Writing *"at 7 s the alley opens onto the seafront"* produces a jump cut at 7 s. For a seamless move, introduce the destination from the first second without a timestamp (*"the lane levels out into a small morning market"*). Or cut deliberately there and make it a real edit.
- **Decide every join up front:** each pair of adjacent clips is either
  1. **Continuous take**: same moment; the character must *physically move* into the next position on screen; camera momentum matches; or
  2. **Deliberate cut**: jump cut, reverse angle, cut-on-action, or B-roll/cutaway insert.
  Unexplained position jumps between clips read as errors.
- **Internal timestamp cuts** (`[00:00-00:04] … [00:04-00:07] hard cut to …`) are a valid tool **only** when you want a cut there.

---

## 5b. Animation Speed, Timing Curves & Cadence (`1s` / `2s` / `3s`)

Uniform linear motion makes both 3D previs and generative video look floaty and robotic. Control motion speed deliberately at **both** the previs/blocking stage and the video-prompt stage:

| Beat Type | Animation Cadence | Real-Time Timing & Easing Rule |
| :--- | :--- | :--- |
| **Fast kinetic action** (throws, catches, impacts, recoil snaps, light flashes, energy arcs, whip pans) | **On 1s** (`24` unique poses/s) | Crisp **anticipation (`6–10` frames / `0.25–0.40s`) → explosive accent (`4–8` frames / `0.15–0.35s`, exponential punch) → overshoot → quick settle (`4–8` frames)**. Keep ballistic flights brisk (`0.35–0.60s`), never floaty. |
| **Dialogue acting & gestures** (head tilts, brow raises, arm gestures, weight shifts) | **On 2s** (`12` unique poses/s) | Distinct crisp pose-to-pose accents synced to speech syllables (`easeOutQuad` / `easeOutBack`) with brief `4–8` frame micro-holds on key expressions. |
| **Quiet anticipation & reaction holds** (listening, suspense beat before an ignition/reveal) | **On 3s / Held** (`8` poses/s or stillness) | Hold the pose cleanly (`0.3–1.0s` stillness or subtle breathing) to create contrast so the fast accent right after pops with impact. |

- **In 3D Previs (Blender / Three.js):** Never leave all keyframes on slow default Bezier curves. Use explicit easing (`EXPO` / `BACK` overshoot / `QUAD` acceleration) on kinetic accents, real-world velocity for thrown/moving props, and stepped/crisp pose holds on dialogue and suspense beats—because generative video-to-video models inherit the exact motion speed of the previs reference.
- **In Video Prompts:** State the real-time pace explicitly per beat (e.g., *"crisp snappy real-time 2D TV animation speed on 2s for dialogue and snappy on 1s for the fast toss/catch; real speed throughout, no floaty slow motion"*), and align exact second timestamps to the previs beats.

---

## 6. Continuity Modes (Google Flow)

**Frames vs. Ingredients are mutually exclusive in Flow's composer.** Setting `first_frame`/`last_frame` drops `reference_images`, and vice versa.

| Need | Tool & mode | Trade-off |
| :--- | :--- | :--- |
| Locked character in a fresh shot | `flow_generate` with `reference_images: ["asset:<name>"]` (Ingredients) | Triggers `CHARACTER LOCK` (face, hair, build, proportions, style, **and saved wardrobe**) |
| Wardrobe change on a locked character | Same, plus `outfit: "..."` on that scene | Keeps face/hair/build, swaps clothing instead of fighting the saved look |
| Invisible continuation from the previous clip | `chain_previous: true` (auto last-frame → `first_frame`), or `flow_continue` with `mode: "exact"` (I2V, default) | Perfect join; likeness comes from the frame, attached references are ignored. **Best for almost all continuous shots.** |
| Continuation that must honour the character reference | `flow_continue` with `mode: "likeness"` (R2V) | Character held throughout; opening frame only *approximated*, so expect a small jump. Hide it behind a cut. |
| Controlled A→B transition | `first_frame` + `last_frame` from two free stills | Use for `whip-pan`, `before-after`, `match-cut`, `seamless-loop` style transitions |
| Take with dead air at the end | `first_frame_at: <seconds>` on the next scene, plus a matching `trims` cut in `flow_assemble` | Extract the frame where speech/action ends, trim the prior clip at the same timestamp |
| Still inheriting the previous still's look | `reference_previous: true` (image scenes) | Inherits drawing, lighting, and palette exactly |

**Character design:** create cast via **description** (`flow_character` with `describe`, a free Nano Banana portrait), not by uploading photos of real-looking people. Uploaded photos may work for stills but Flow can refuse **every video** under its prominent-people policy.

**Long chains degrade:** clips soften slightly over ~10 s, and chaining from a soft last frame causes a sharpness "snap". The Flow watermark can also ghost across repeated `chain_previous` hops. After 2–3 hops, **re-anchor** from a fresh clean still or a deliberate cut.

---

## 7. Production Order: Free First, Paid Last

1. `flow_status`: confirm session, project, and credits before planning.
2. Lock characters, locations, props, and every keyframe as **0-credit stills** (Nano Banana; `flow_agent_images` batches up to 50). Iterate composition, wardrobe, and light while it's free.
3. Plan the whole sequence in **one `flow_generate` call** so `scene-01…N` numbering and `chain_previous` / `reference_previous` resolve cleanly.
4. Draft on the cheapest model that answers the question; finalize on the expensive one. Always verify live Flow model labels and credit quotes via `flow_status`:
   - `Omni Flash` (`Omni 1.2 Flash` / `Omni 1.1 Flash`): 4/6/8/10 s (or extended via Flow Agent). Indicative `360p` = 4/5/6/7 credits, `720p` = 7/10/12/15 credits. Best default for drafts, dialogue beats, and frame-to-frame transitions.
   - `Veo 3.1`: fixed 8 s. `Veo 3.1 - Lite` (10 credits), `Veo 3.1 - Fast` (20 credits), `Veo 3.1 - Quality` (100 credits; raise `max_credits`).
   - `Nano Banana` stills: 0 credits (`Nano Banana` latest, e.g. `2.1` / `2`, `Nano Banana Pro`, `Nano Banana 2 Lite`; `flow-mcp` auto-selects the newest non-Lite version by default).
5. Always set `max_credits`; poll with `flow_wait`; recover with `flow_download`, never by paying twice.

---

## 8. QA Gate: Inspect Before You Approve

- **Review every clip frame by frame at ~8 fps.** Morphs, extra fingers, prop teleports, and face drift happen **mid-motion**, not on the first or last frame. Never approve from thumbnails.
- Checklist per clip: identity stable · wardrobe stable · prop orientation/state stable · no burned-in text · camera did the *one* named move · speech happened in the specified order · join to the neighbouring clip matches the planned join type.
- A failed clip gets a **diagnosis** before a re-roll: map the failure to a rule in this skill and fix the prompt. Don't just re-roll the same prompt.

---

## 9. Assembly & Post Learnings

- **Audio overhang:** AI clips often carry 0.03–0.05 s of audio past the video stream. Trim audio to video duration to avoid hitches at joins.
- **Consistent loudness:** use `flow_assemble`'s `loudness` target and `duck_music` so score ducks under speech.
- **Fix stumbles in the edit:** cut repeated or stumbled lines in quiet gaps by listing the same clip twice with different `trims`.
- **Captions are a post job:** `flow_transcribe` → verify names and word splits with the director → `flow_captions` for styled burn-in and `.srt`.

---

## 10. Pre-Flight Checklist (paste into every shot review)

```text
[ ] One shot, one camera move (named), one action with a beginning and end
[ ] Prompt in order: subject/action → shot/camera → location → style → lighting → sound/dialogue timeline
[ ] Every spoken line sits inside the timeline at its exact second, with order vs. action stated
[ ] Every visual implied by dialogue is described at the same second
[ ] Zero negated nouns; unwanted elements are excluded by positive description
[ ] Full character/wardrobe/location/style description repeated (no reliance on memory)
[ ] No fragile actions (throw/catch, hand-offs, debris, crowds, turning while tracked, flipping objects)
[ ] No timestamped location change unless a hard cut is intended
[ ] Join type to previous/next clip declared (continuous take vs. deliberate cut); camera momentum matched
[ ] Correct Flow mode: Ingredients vs. Frames vs. flow_continue exact/likeness; outfit override if wardrobe changed
[ ] max_credits set; stills locked at 0 credits first
```
