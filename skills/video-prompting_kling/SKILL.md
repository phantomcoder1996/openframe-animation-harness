---
name: video-prompting_kling
description: Derived video prompting skill for Kling 4.5 Preview (3-45s, Reference-Image mode up to 10 <<<image_N>>> refs / recommended 6-ref budget with sheet collaging, OR Text-to-Video mode with zero tags and optional start/end frames, CUTS/ONE TAKE/MONTAGE modes, and mandatory preflight validation; zero API calls).
---

# Video Prompting — Kling 4.5 (`video-prompting_kling`)

Derived model-group skill extending **`generative-film-craft`**, **`shot-transition-planner`**, and **`shot-recipe-router`** for **Kling 4.5 Preview** (`kling-4.5-preview`). Execution is handled separately by **`exec-higgsfield`**. *(Zero API calls.)*

---

## 1. Model Capabilities & Constraints (`model_registry.json`)

| Capability | Spec (`kling-4.5-preview`) |
| :--- | :--- |
| **Duration Window** | **`3.0s` to `45.0s`** continuous or multi-cut in one take |
| **References (`image_references`)** | Up to **`10` images** via Higgsfield API (many UIs/tiers cap at **`6` references** — plan to `<= 6` by collaging extra character sheets when needed), addressed strictly as `<<<image_1>>>` .. `<<<image_N>>>` |
| **Mutual Exclusivity** | `image_references` **OR** `first_frame` / `last_frame` **OR** pure Text-to-Video — **never mix `image_references` with `first_frame`/`last_frame`** |
| **Prompt Modes** | `"precision"` (follows timed script faithfully) or `"director"` (expands camera/shot ideas; great for action surprises) |
| **Resolution Workflow** | `480p` draft (`draft: true`, ~1 credit/s) → user review → `1080p` upscale via `draft_job_id` |
| **Native Audio** | Sound, voices, and music are generated with the take. Explicitly state `"No music."` when using external score/mix, or ask for music explicitly if desired. |
| **Character Limit** | `30,000` characters (rich crew-level detail is encouraged; model has zero memory between takes) |

---

## 2. Choose the Take Shape First

1. **`CUTS`** — Multiple short shots with hard cuts inside one take. Best for narrative beats, dialogue, or action sequences. Always declare the exact count in `LOCKS`: `"Six shots, five hard cuts."`
2. **`ONE TAKE`** — Unbroken single camera, no cuts. Best for fights or chases. Split into `4–8s` timed segments; **start each segment with the end of the previous segment word-for-word**, and end each camera instruction with `"no cut"`.
3. **`MONTAGE`** — `15+` rapid shots (~`1s` each) on a beat timetable. Best for trailers/intros (higher risk of shots merging; requires tight timestamps).

---

## 3. Canonical Section Order (`templates/video/03_kling_shot_prompt.template.md`)

Write every Kling 4.5 prompt in this exact block order (the preflight validator checks these headers):

1. **`REFERENCES`**: Explain every attached `<<<image_N>>>` explicitly (`<<<image_1>>> is the reference sheet of ...`). State: *"The sheets are design reference only. They are never shown in the film. People and the place look exactly like their pictures. Poses, framing and action come only from this text."*
2. **`LOOK`**: Line weight, fills, shadow terminator, motion cadence (e.g., animated on twos, smear frame on fastest move), and medium lock (*"Stay 2D. Never a 3D or CG look."*).
3. **`STORY RULES`**: 2–4 numbered physical/narrative invariants for the take.
4. **`STATE NOW`**: Exact costume, wounds/damage, and what is held in each character's `LEFT`/`RIGHT` hand at `0.0 s`.
5. **`STAGING`**: Persistent screen sides in **ALL CAPS** (`LEFT` / `RIGHT`), 180-degree axis lock, and strike physics (wind-up → hit → physical cost).
   - *(Optional)* Add a named sub-block above `SHOTS` for one complex maneuver (e.g., `THE DODGE`) specifying exact sequence order.
6. **`SHOTS`**: Absolute timestamps starting at `0.0 s` and ending exactly on `--seconds` with zero gaps or overlaps (`0.0 to 2.5 s. [framing]. [camera move]. [action]. [sound/dialogue].`).
   - **Single-Name Rule:** Inside timed lines, call each character by **NAME only** (repeating physical descriptions spawns duplicate people).
   - **Speech Pacing Limit:** Strict maximum of **`2.0` spoken words per second** inside any timed line. Give every line an emotion/intention (never use the word `"calm"`, which flattens delivery).
   - **Prop Persistence:** Re-name a hero prop in every timed line where it must remain visible.
7. **`LIGHT`**: Direction, color temperature, and any timed lighting/palette shift (e.g., power-up color flip with exact start/end seconds).
8. **`SOUND`**: Ordered acoustic cues described by tactile comparison (*"like a wet rope pulled tight"*). End with `"No music."` unless native score is explicitly requested.
9. **`LOCKS`**: Re-state core facts first (exact headcount, `LEFT`/`RIGHT` sides, 3 unchanging features per character, prop hand, shot/cut count), then explicit constraints (`No text on screen. No extra characters. No change of costume or hair. No music. Only one flash frame on an impact, at [second]. Eyes stay narrow, of ordinary size. Real speed, no slow motion.`).

---

## 4. Text-to-Video Mode (No Reference Tags)

When generating **pure Text-to-Video** (or using only interface-attached **`first_frame` / `last_frame`** with zero `image_references`), identity lives entirely in words. Follow the bundled shooting-script guides in `references/`:

- **`references/blocks.md`** — Full block library (`SCENE CONTEXT` → `CRITICAL` → `CAST` → `STYLE` → `CAMERA LAW` → `GEOGRAPHY + SCREEN DIRECTION` → `PROPS` → `VOICE / ACTING` → `FORMAT + FIRST/LAST FRAME` → `SHOTS/BLOCKS` → `PHYSICS/LIFE` → `AUDIO` → `LOCKS`).
- **`references/mode-multi-shot.md`** — Hard-cut drama paragraph grammar, action labelled-line grammar, and compact form (`<= 6` shots).
- **`references/mode-one-take.md`** — Unbroken single-camera segments (`START` repeats `END` word-for-word, trigger chains, `"still gliding, no cut"`).
- **`references/mode-fast-montage.md`** — `20+` rapid shots on the beat with `KEY RULE 1` timetable and voice-over continuity.
- **`references/troubleshooting.md`** — Symptom-to-fix table and risky-by-nature mechanics.

**Hard Text-to-Video Rules:**
- **Zero tags:** Never write `@Image1`, `Image 1`, or `<<<image_N>>>` in a Text-to-Video prompt, even when start/end frames are attached in the UI.
- **One fixed `CAST` LOOK line per person:** Never re-describe a character inside shot lines; call them by `NAME` in capitals everywhere.
- **Optional `FIRST FRAME` / `LAST FRAME`:** Describe what the attached frame image shows in words so text and image agree (the image wins any contradiction).

---

## 5. Reference Budget & Character-Sheet Collaging (6-Ref Cap)

Because Kling 4.5 surfaces commonly allow either **start frame**, **start + end frame**, or **up to 6 references** (Higgsfield API supports up to 10), keep every reference-mode shot within a **6-reference budget** when possible:

1. **Priority order:** `CAST` sheets → primary location plate → hero prop sheet → style/impact keyframes.
2. **Collaging character sheets:** When cast + location + props exceed `6` references:
   - Combine **2 characters per 16:9 composite sheet** on pure white (`#FFFFFF`) — side-by-side (`LEFT` / `RIGHT`) or stacked (`TOP` row / `BOTTOM` row), same scale, generous white gutter so silhouettes never touch, **no text, no labels**.
   - Optionally pack up to **3 supporting props** onto a single `#808080` prop plate.
   - In **`REFERENCES`**, map every character explicitly to its region inside the collaged image (e.g., `<<<image_1>>> is a two-character reference sheet on white: TOP row is [CHAR_A], BOTTOM row is [CHAR_B].`).
3. **Start / Start-End Frame fallback:** When locked to `first_frame` / `last_frame`, bake the cast and location directly into those keyframes (or describe them purely in `CAST` using Text-to-Video mode).

---

## 6. Field-Tested Tactics & Fallbacks

- **Reference Budgeting (6 recommended / up to 10 API):** Pair character sheets (or collaged 2-character sheets) + empty location plate + `1–3` extra keyframe/style reference stills (action style, impact frame, scale contrast) when visual style is critical.
- **Start-Frame Sheet Fallback (if character identity drifts):** Place one wide numbered character sheet as `first_frame`, instruct `"hold the sheet still for the first 6 frames, then hard cut into the scene and never return to it"`, and record `trim_start` for assembly.
- **Safety-Filter Compliant Phrasing:** If a fantasy action take triggers a safety filter, explicitly frame combat as fantasy/family-friendly, describe non-human monsters structurally (e.g., *"a statue of living glass, not a person"*), and use `"strike"` instead of `"punch"`.
- **Retake Fixes:** For iterative revisions, consult `skills/generative-film-craft/references/fixes.md` (and `references/troubleshooting.md` for Text-to-Video) and apply the smallest single-variable fix in **both** the target section and `LOCKS`.

---

## 7. Mandatory Pre-Flight Gate (Zero-Cost Check)

Before saving a finalized Kling 4.5 prompt for Coordinator dispatch, run:
```bash
# Reference-Image mode (--refs > 0):
python3 tools/studio_toolkit/cli.py preflight <prompt_file> --model kling-4.5-preview --seconds <S> --refs <N> --strict

# Text-to-Video mode (--refs 0, bans all @tag / <<<image_N>>>):
python3 tools/studio_toolkit/cli.py preflight <prompt_file> --model kling-4.5-preview --seconds <S> --refs 0 --strict
```
Or invoke directly:
```bash
python3 skills/video-prompting_kling/scripts/preflight.py <prompt_file> --duration <S> --refs <N> --strict
```
The check **must print `PASS`** (exit code `0`) before any paid draft is queued.
