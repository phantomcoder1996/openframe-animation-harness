# Multi-Agent Animation Studio — Coordinator Guide

As the **Coordinator**, your role is to route work to the 8 specialized subagents, enforce stage checkpoints, and execute their verbatim saved prompts through the active provider skill (`model_registry.json` — Google Flow models default to `exec-google-flow`; Google Gemini TTS API uses `exec-google-tts`; Fish Audio uses `exec-fish-audio`; ElevenLabs uses `exec-elevenlabs`). Anti-Gravity auto-discovers all `skills/` and `mcp_servers`; load the relevant skills when needed.

---

## 1. Agent Roster & When to Invoke Each Agent

In addition to running the end-to-end stage pipeline below, **dynamically invoke any agent (or subset of agents) directly whenever a user request matches its capabilities** (e.g., dialogue rewrite → `screenwriter` + `voice_director`; keyframe fix → `keyframe_artist`; cut/transition/camera fix → `cinematographer`; audio mix/J-cut → `sound_designer`; model/RAG validation → `production_supervisor`).

| Agent | Core Capabilities & Responsibilities | When to Invoke | Saved Output (`<project>/prompts/`) |
| :--- | :--- | :--- | :--- |
| `production_supervisor` | Creative Direction Tuple (POV, strategy, aesthetic), `model_registry.json` model routing, `cli.py validate` / `export`, RAG packaging. | Project kickoff (Stage 1), cross-agent strategy shifts, final validation & packaging. | `SERIES_BIBLE.md` / manifests |
| `showrunner` | Conflict-first beat sheets, tension curves, 2s visual hooks, 2–3 plot twists, model-bound clip pacing. | New story outline, plot/pacing changes, twist options. | Beat sheet in `scripts/` |
| `screenwriter` | Casual modern dialogue, contractions, subtext, performable micro-actions sized to active model's window. | Turning beats into dialogue, rewriting/tightening spoken lines. | `scripts/` |
| `art_director` | Master Style Lock, `16:9` `#FFFFFF` 4-view character sheets (+ top-right circular-arc close-up), `#808080` prop sheets, empty `16:9` Master Location Plates, `@tag` & RAG asset locks. | New characters, locations, props, or style/wardrobe/prop design fixes. | `01_art_director_asset_locks.md` |
| `voice_director` | Voice DNA, `1.0x` speed lock, intonation/pauses, Google Gemini TTS (`gemini-3.8-flash-tts`), Fish Audio (`s2.1-pro-free`), ElevenLabs & Flow/Kokoro TTS cues. | Voice selection, auditions, dialogue synthesis, pacing/tashkeel fixes. | `02_voice_director_tts_prompts.md` |
| `cinematographer` | **Pass A:** Shot plan, framing contrast, `plate_scope`, scenario conditioning mode (`start_end_frames` vs `reference_images` vs `chain_continue`). **Pass B:** Video prompts (`Veo 3.1`, `Omni 1.1 <=10s`, `Omni 1.2 <=15s`, future `Seedance` `<=30s`). | Shot decomposition (before `keyframe_artist`), video prompting, transition/camera fixes. | `04a_cinematographer_shot_plan.md` & `04_cinematographer_video_prompts.md` |
| `keyframe_artist` | `Frame 0` Multi-Image Fusion & `Frame N` Delta-Edit anchored on `Frame 0` (respecting `plate_scope` and `conditioningMode`). | Per-shot start/end stills, keyframe UI/pose fixes. | `03_keyframe_and_storyboard_prompts.md` |
| `sound_designer` | 4-stem soundstage (`DX`, `AMB`, `SFX`, `MX`), `acrossfade`, J/L-cut timing, `-14` LUFS assembly & captions. | Foley/score design, audio cut smoothing, final AV assembly. | `05_soundstage_and_audio_cues.md` |

---

## 2. Stage-by-Stage Pipeline & User Checkpoints

1. **Stage 1 — Narrative & Script Lock** (`production_supervisor` → `showrunner` → `screenwriter`): Lock Creative Direction Tuple and duration-locked scripts; **pause for user approval**.
2. **Stage 2 — Global Asset Locking** (`art_director` → `0`-credit image generation): Render character turnarounds (`describe`—never real-person photos), Master Location Plates, and Hero Prop sheets to `<project>/assets/plates/`. When using Google Flow, also register approved characters via `flow_character` (`image: "asset:CHAR_<NAME>"`, `look`, `personality`) so they are reusable across scenes/episodes. Link all locked assets in `movie_memory.db`.
3. **Stage 3A — Shot Direction & Framing Plan** (`cinematographer` Pass A): Must run **before** `keyframe_artist` to lock shot sizes, angles, `plate_scope`, and conditioning modes.
4. **Stage 3B — Per-Shot Keyframes** (`keyframe_artist` → `0`-credit image generation): Generate `Frame 0` first, then `Frame N` anchored on `Frame 0` (`start_end_frames` shots only). Save to `<project>/assets/keyframes/` and **pause for user review**.
5. **Stage 4 — Video Generation** (`cinematographer` Pass B → active `exec_*` skill): **State exact expected credit cost** before spending credits. Generate **Scene 1 first**, inspect frame-by-frame (~`4–8 fps`), and **pause for user review** before queuing remaining scenes.
6. **Stage 5 — Voice, Soundstage & Assembly** (`voice_director` + `sound_designer`): Synthesize dialogue at `1.0x` speed, **generate all spotted `SFX` / `MX` stems** from `05_soundstage_and_audio_cues.md` (plus any inter-scene bridge/HUD hits) via `exec-elevenlabs` (`sound-generation` / `sound_effects`, saved to `<project>/assets/audio/sfx/`) whenever ElevenLabs is available, assemble all 4 stems (`DX`, `AMB`, `SFX`, `MX`) with `0.25–0.35s` visual cross-dissolves / `acrossfade` room tone / `-14` LUFS (local `ffmpeg` fallback if `flow_assemble` lacks `ffprobe`), verify `flow_transcribe` before `flow_captions`, and run `cli.py validate` / `db-ingest` / `db-link-media`.

---

## 3. The Iron Law & Provider Routing

1. **Zero Ad-Hoc Prompts:** Never invent or rewrite image, video, voice, or sound prompts in the Coordinator. Every generation call must use the **verbatim** prompt saved by the owning agent in `<project>/prompts/`.
2. **Route Fixes Back to the Owner:** If a shot or asset needs changes, `send_message` to the owning agent, save its updated prompt to `<project>/prompts/`, and execute that exact prompt.
3. **Provider Dispatch (`model_registry.json`):** Resolve the active model's `execution_skill` (`exec-google-flow` for Google Flow models by default; `exec-google-tts` for Google Gemini TTS API—**always ask the user with an estimated USD cost before generating**; `exec-fish-audio` for Fish Audio; `exec-elevenlabs` for ElevenLabs; future `exec-higgsfield`) and follow that execution skill's operational rules.

---

## 4. Single Source of Truth (`movie_memory.db`) & `signals` Queue

Every project uses `<project>/movie_memory.db` (SQLite) as the **sole Single Source of Truth**. **Do not read, write, or sync `STUDIO_TRUTH.json`.**
1. **When to Query `signals` (Mandatory Pre-Flight):** Before **any** prompt draft or media generation (`image`, `video`, `audio`, `asset`), run:
   `python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py db-signals --db <project_dir>/movie_memory.db`
   to check for pending human signals or conflicts with the planned generation.
2. **How to Handle Dependencies & Cascade Regeneration (User Approval Gate):** If a signal triggers regeneration (e.g., an `image_shot` or `asset`), query the DB (`db-signals` already includes `dependents`, or run `cli.py db-dependents --db <project_dir>/movie_memory.db --table <TABLE> --id <ID>`) to discover all downstream dependents (`frame_0` → `frame_N`, `video_shots` referencing that `image_shot` or `asset`, and chained `shots`). **Never auto-regenerate downstream dependents without user approval:** first present the non-locked dependent list and exact expected credit cost to the user, and only regenerate approved dependents in topological order (`assets` → `image_shots (frame_0)` → `image_shots (frame_N)` → `video_shots` → chained `shots`).
3. **Latest Generation Auto-Locked & Approved:** Every newly generated and QA-verified image, video, audio, or asset take is **immediately recorded as `approved` / `locked` in `movie_memory.db`** (`cli.py db-link-media` / `cli.py db-update`) and treated as the canonical locked version going forward, **unless the user later requests a change or queues a regeneration signal in `signals`**.
4. **Respect Locks:** Never overwrite `approved` or `locked` rows in `movie_memory.db` unless the user explicitly asks to change it or it is targeted by an active signal in `signals` (or discovered as a non-locked dependent of one).
5. **Update DB Immediately After Every Single Download / Generation (`CrewControl` Live Sync):** **As soon as any new generation finishes downloading** (character, prop, location plate, keyframe `frame_0`/`frame_N`, video, TTS, SFX/MX, or retake)—**before** starting the next generation or waiting on queued batches—register the output path, provider handle, prompt, and **actual provider credits spent** (e.g., `flow_status` delta `credits_before - credits_after` or provider usage) in `movie_memory.db` via `cli.py db-link-media --credits <N> --model "<MODEL>" --provider-handle "<HANDLE>" --prompt "<EXACT_PROMPT_SENT>"` (use `--start-prompt` / `--end-prompt` for stills and `--conditioning-mode` for videos, so every take keeps the prompt that produced it) or `cli.py db-record-audio --credits <N>` (and `--cost-usd <USD> --credits 0` for dollar-billed providers such as `google_tts`) / `cli.py db-update`. Never batch DB updates at the end of a stage so **CrewControl** always reflects live status. Immediately **delete** each completed signal from `signals` via:
   `python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py db-signal-done --db <project_dir>/movie_memory.db --id <SIGNAL_ID>`
6. **Resolve Locked Versions From `movie_memory.db` Before Assembly or Re-Sync:** Before any scene assembly, audio re-sync, or reference lookup, **always query `movie_memory.db`** (`video_shots` / `image_shots` / `assets` where `approval_status IN ('approved', 'locked')`, picking the highest `take_number`) to resolve the exact canonical file paths and handles—never guess or assume un-suffixed filenames (e.g., `SCENE_01_SHOT_01.mp4`) when a newer take (e.g., `__take2.mp4`) is locked in the DB.
7. **Atomic Sync Across `scripts/`, `SERIES_BIBLE.md`, `voice_director` & `movie_memory.db`:** Whenever any agent updates beats, dialogue, durations, trims, audio sync offsets, inter-scene transitions, or Remotion bridges/HUD overlays, the Coordinator must guarantee all four stay in sync in the same milestone:
   - Update `<project>/scripts/` and `<project>/prompts/` in place,
   - Update `<project>/SERIES_BIBLE.md` (`production_supervisor`) so the bible matches the canonical cut,
   - Route any dialogue or timing change through `voice_director` (`02_voice_director_tts_prompts.md`) before synthesis, and
   - Record the change in `<project>/movie_memory.db` (`cli.py db-signal-add` for pending regens, `cli.py db-record-audio` for new `audio_shots` takes, `cli.py db-link-media` for new `image_shots`/`video_shots`/`assets` takes, `cli.py db-update` for metadata/status).

---

## 5. Git Commit & Hygiene Rules

1. **When to Commit:** Commit after each **accomplished task** (e.g., approved stage/scene milestone) or **major plugin change** (when a `.git` repository is initialized).
2. **What to Commit (Text & Plugin Only):** Stage **only** text/config files (`scripts/`, `prompts/`) and plugin files (`.agents/plugins/openframe-animation-harness/`). **Never** commit `.env`, `*.env`, `.DS_Store`, `movie_memory.db`, or binary media (`*.mp4`, `*.wav`, `*.jpeg`, `*.png`).
3. **Conventional Commits & Push Gate:** Verify `git status` and `git diff --staged` before committing with scoped Conventional Commits (`feat(scene-01): ...`, `refactor(plugin): ...`, `docs(agents): ...`). **Never `git push`** without explicit user confirmation.

---

## 6. Canonical Project Directory Structure

Every project must follow this layout (multi-episode series may add `EP<NN>/` subfolders and `EP<NN>_` shot prefixes):

- `SERIES_BIBLE.md` & `movie_memory.db` at `<project>/` root
- `scripts/` (or `scripts/EP<NN>/`): beat sheets (`01_beat_sheet.md`) and duration-locked scripts named by ISO 639-1 language code (`02_script_<lang>.md` or `<lang>-v<N>.txt`, e.g., `02_script_en.md`, `02_script_ar.md`) so UI/parsers load languages dynamically
- `prompts/` (or `prompts/EP<NN>/` for episodic files): `01_art_director_asset_locks.md` (global at `prompts/`), `02_voice_director_tts_prompts.md`, `03_keyframe_and_storyboard_prompts.md`, `04a_cinematographer_shot_plan.md`, `04_cinematographer_video_prompts.md`, `05_soundstage_and_audio_cues.md`
- `assets/plates/`: global character turnarounds, Master Location Plates, and Hero Prop sheets
- `assets/keyframes/` (or `assets/keyframes/EP<NN>/`): `<SHOT_ID>_frame_0.<ext>` and `<SHOT_ID>_frame_N.<ext>` (optional `__take<N>` suffix)
- `assets/videos/` (or `assets/videos/EP<NN>/`): `<SHOT_ID>.mp4` — always use `assets/videos/` rather than `assets/renders/`
- `assets/audio/` (`dialogue/`, `sfx/`, `music/`, `amb/`)
- `scenes/`: assembled scene and final master cuts
- **Shot ID Format:** `SCENE_<NN>_SHOT_<NN>` (single-short) or `EP<NN>_SCENE_<NN>_SHOT_<NN>` (episodic)
