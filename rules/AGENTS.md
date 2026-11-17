# Multi-Agent Animation Studio for Anti-Gravity

This workspace is configured with an end-to-end, multi-agent generative animation production studio for **Google Veo 3.1**, **Gemini Omni Flash** (`gemini-omni-1.1-flash`), **Gemini 2.5 Flash Image** (`Nano Banana Pro` / `Imagen 3`), and **Gemini TTS Flash**, adhering to the 10-second single-clip generation limit, Google Flow `@tag` handle consistency, Start/End Frame (`Frame 0` / `Frame N`) Delta-Edit conditioning, and a persistent **Movie Continuity RAG Database** (`movie_memory.db`).

## 1. Discovered Skills (`.agents/skills/`)
The following 17 skills are located in `.agents/skills/` and are automatically recognized by Anti-Gravity:

0. `generative-film-craft`: **Mandatory model-behavior craft rules** (genre-agnostic: anime, 3D, live-action-style). Prompt order, timeline-bound dialogue, positive-only phrasing, one-camera-move discipline, renderability matrix, Flow continuity modes (`exact` vs `likeness`, `outfit`, `first_frame_at`), 8 fps QA, and assembly learnings.
1. `co-director-creative-strategy`: Directorial axes (POV, creative strategy, aesthetic archetypes) and top-down agent directives.
2. `narrative-drama-twists`: Conflict curves, 3-act pacing, and 2-3 plot twist alternatives.
3. `natural-dialogue-screenplay`: Natural casual dialogue, anti-archaic prose, mandatory contractions, sentence fragments, interruptions, deflections, and authentic subtext.
4. `character-locking`: Deterministic character DNA, 4-view turnaround sheets on neutral grey (`#808080`), optional 5th macro eye/feature lock panel, and `@tag` reference locks.
5. `location-locking`: Master Location Plates (empty sets), 180° axis staging, lighting vectors, and spatial landmarks.
6. `hero-prop-locking`: Prop taxonomy (Set Dressing vs Hero Props vs MacGuffins vs VFX), 4-angle prop sheets, inert-vs-active states, and anti-fusion rules.
7. `voice-design-locking`: Character vocal identity (timbre, resonance, pitch baseline, accent) and AI voice design synthesis prompts.
8. `vocal-performance-director`: Sentence-level intonation, emphasis targets, stability, and emotional tone for Gemini TTS Flash.
9. `shot-transition-planner`: $\le 10\text{s}$ shot budget, micro-shot pacing (2-8.5s), Cut-on-Action, Shot-Reverse-Shot, and Frame 0/N interpolation.
10. `shot-keyframe-builder`: Generates Veo Start Frame (`Frame 0`) Multi-Image Reference Fusion prompts and End Frame (`Frame N`) Delta-Edit prompts anchored on `Frame 0`, plus cross-shot keyframe chaining.
11. `veo-omni-prompt-builder`: Empirically optimized video prompt builder for Google Veo 3.1 (`Frame 0` $\to$ `Frame N` Transition & Physics Interpolation + 5-part formula) and Gemini Omni Flash ($\le 10\text{s}$ Reference-Materials conditioning with timecoded sub-beats and Positive Lock Stack).
12. `soundstage-designer`: 4-stem soundstage (DX, AMB, SFX, MX), inline sound tags, J/L-cut split audio timing.
13. `continuity-rag-memory`: Queries and updates the Movie Continuity RAG Database (`movie_memory.db` & `movie_memory_db.json`) to track all image/video prompts, link actual rendered images/videos, and retrieve prior shots/assets across scenes.
14. `production-packager`: Schema validation, project scaffolding, and package exports.
15. `fish-audio-api`: High-fidelity neural speech synthesis via Fish Audio REST and WebSocket APIs. In this studio, the Voice Director is strictly mandated to use the flagship free model `s2.1-pro-free` (available for free for November) with inline emotion tags (`[whispering]`, `[sighs]`) and character voice IDs.
16. `google-flow-execution`: **Mandatory Google Flow MCP execution & prompt formatting skill**. Enforces verbatim execution of subagent outputs via `[FLOW COMPOSER EXECUTION]` blocks (short 1–2 sentence `20–45 words max` symbol-free prompts + short `asset:<title>` handles), `flow_generate` vs. `flow_continue` composer rules, file-numbering protection, and zero ad-hoc prompt writing.

---

## 2. Configured Subagents (`.agents/agents/`)

The following 8 subagents are defined and can be invoked via `invoke_subagent`:

| Agent Name | Role | Primary Skills |
| :--- | :--- | :--- |
| `production_supervisor` | Master Orchestrator & Co-Director | `co-director-creative-strategy`, `continuity-rag-memory`, `production-packager`, `google-flow-execution` |
| `showrunner` | Narrative Architect & Drama Lead | `narrative-drama-twists`, `co-director-creative-strategy` |
| `screenwriter` | Dialogue Screenwriter & Casual Speech Specialist | `natural-dialogue-screenplay`, `narrative-drama-twists` |
| `art_director` | Visual Development & Global Asset Locking | `character-locking`, `location-locking`, `hero-prop-locking`, `continuity-rag-memory`, `google-flow-execution` |
| `voice_director` | Voice Identity, Acting & Neural TTS Synthesis | `voice-design-locking`, `vocal-performance-director`, `fish-audio-api` (model: `s2.1-pro-free`) |
| `cinematographer` | Director of Photography, Shot Planner & Video Prompt Director | `shot-transition-planner`, `veo-omni-prompt-builder`, `shot-keyframe-builder`, `continuity-rag-memory`, `google-flow-execution` |
| `keyframe_artist` | Shot Keyframe Director (`Frame 0` Fusion & `Frame N` Delta-Edit) | `shot-keyframe-builder`, `continuity-rag-memory`, `character-locking`, `location-locking`, `hero-prop-locking`, `google-flow-execution` |
| `sound_designer` | Supervising Sound Editor & Staging | `soundstage-designer` |

---

## 3. Production Pipeline Execution Order & Continuity RAG Memory

```mermaid
flowchart TD
    Supervisor["1. Production Supervisor & Co-Director"]
    RAG[("Movie Continuity RAG DB\n(movie_memory.db / .json)\nPrompts + Rendered Image/Video URIs")]
    Showrunner["2. Showrunner (Drama Beats & Twists)"]
    Screenwriter["3. Screenwriter (Natural Casual Dialogue)"]
    ArtDirector["4. Art Director (Global Asset Sheets & World State)"]
    VoiceDirector["5. Voice Director (Voice DNA & TTS Performance)"]
    Cinematographer["6. Cinematographer (Micro-Shots <= 10s & Camera/Lighting)"]
    KeyframeArtist["7. Keyframe Artist (Veo Frame 0 Fusion & Frame N Delta-Edit)"]
    CinematographerVid["6b. Cinematographer (Omni <=10s Ref Prompts & Veo F0->FN Prompts)"]
    SoundDesigner["8. Sound Designer (4-Stem Soundstage & Stems)"]
    Packager["9. Packaging & RAG Indexing (CLI Validate, Export & DB-Ingest)"]

    Supervisor -->|Directorial Strategy & Axes| Showrunner
    Showrunner -->|Beat Sheet & Conflict Arcs| Screenwriter
    Screenwriter -->|Scene Screenplay & Entities| ArtDirector
    Screenwriter -->|Casual Dialogue Lines| VoiceDirector
    RAG <-->|Retrieve & Register Locked @tags + URIs| ArtDirector
    ArtDirector -->|Locked Assets & Flow Tags| Cinematographer
    VoiceDirector -->|Syllabic Dialogue Timing| Cinematographer
    RAG -->|Prior Location/Angle Shots| Cinematographer
    Cinematographer -->|Shot Camera, Lens & Lighting Specs| KeyframeArtist
    ArtDirector -->|Asset DNA & @tags| KeyframeArtist
    RAG <-->|Chain Prior Frame N / Store Frame 0 & Frame N Prompts| KeyframeArtist
    KeyframeArtist -->|Locked Frame 0 & Frame N Prompts + URIs| CinematographerVid
    CinematographerVid -->|Dual Video Prompts & Shot Sequence| SoundDesigner
    SoundDesigner -->|Audio Manifests & Cues| Packager
    Packager -->|Ingest Prompts & Link Media URIs| RAG
    Packager -->|Deterministic Validation| Supervisor
```

---

## 4. Empirical Prompt Templates (`templates/`) & Reference Scene (`reference_scene_08/`)

- **Image Generation Templates (`templates/image/`)**:
  - `01_character_turnaround_4view.template.md` (`#808080` 4-view + optional 5th macro eye/feature lock)
  - `02_location_master_plate.template.md` (16:9 empty set, 180° axis, cardinal anchors, lighting vectors)
  - `03_hero_prop_4view.template.md` (`#808080` 4-panel prop turnaround + inert/active states)
  - `04_veo_shot_start_frame.template.md` (`Frame 0` Multi-Image Reference Fusion prompt)
  - `05_veo_shot_end_frame.template.md` (`Frame N` Delta-Edit prompt anchored on `Frame 0`)
  - `06_scene_storyboard_grid.template.md` (Multi-panel composite storyboard sheet)
- **Video Generation Templates (`templates/video/`)**:
  - `01_omni_reference_video.template.md` (Gemini Omni $\le 10.0\text{s}$ Reference-Materials prompt with `[MM:SS - MM:SS]` sub-beats, `environment-reference-only` protection, and Positive Lock Stack)
  - `02_veo_start_end_frame_video.template.md` (Google Veo 3.1 `first_frame` + `last_frame` Transition & Physics Interpolation prompt + companion 5-part cinematographic prompt)
- **Golden Reference Dummy Scene (`reference_scene_08/`)**:
  - Complete 6-shot end-to-end breakdown of *Dar Al-Hikma* Scene 8 (*"The Long Evening & The Forgotten Boundary"*) with all camera angles, lenses, 4-stage lighting evolution, `Frame 0`/`Frame N` image prompts, and side-by-side Omni & Veo video prompts.

---

## 5. Deterministic Toolkit CLI & Continuity RAG Commands

```bash
# 1. Validate project or scene manifest (checks 10s limit, Flow tags, keyframes, dual prompts)
python3 .agents/tools/studio_toolkit/cli.py validate reference_scene_08/scene_08_master.json

# 2. Export full folder hierarchy (human text cards + keyframe prompts + machine JSON manifests)
python3 .agents/tools/studio_toolkit/cli.py export reference_scene_08/scene_08_master.json ./reference_scene_08/exported_package

# 3. Ingest scene/project manifest into the Movie Continuity RAG Database
python3 .agents/tools/studio_toolkit/cli.py db-ingest reference_scene_08/scene_08_master.json --db ./movie_memory.db

# 4. Hybrid RAG Search over historical shots, prompts, and linked media URIs
python3 .agents/tools/studio_toolkit/cli.py rag-search --db ./movie_memory.db --query "Over-the-shoulder cedar divider warm reading lamp" --tags "@char_layan,@char_zayd"

# 5. Retrieve a Continuity Context Pack for an upcoming scene
python3 .agents/tools/studio_toolkit/cli.py rag-context-pack --db ./movie_memory.db --location "@loc_reference_archives" --characters "@char_layan,@char_zayd"

# 6. Link actual rendered images (Frame 0, Frame N, Asset Sheets) or videos to the RAG DB
python3 .agents/tools/studio_toolkit/cli.py db-link-media --db ./movie_memory.db --shot-id SCENE_08_SHOT_01 --start-frame assets/keyframes/SCENE_08_SHOT_01_frame_0.png --end-frame assets/keyframes/SCENE_08_SHOT_01_frame_N.png --video assets/videos/SCENE_08_SHOT_01_veo.mp4
```

---

## 6. Google Flow MCP Server Integration (`flow_*`)

When the **`flow` MCP server** (`flow-mcp`) is connected, agents can execute generation, narration, and assembly directly inside Google Flow (using Flow's own credits and local FFmpeg/Kokoro/whisper.cpp) instead of stopping at text prompts:

- **Session, Credit & QA Guardrails (`production_supervisor`)**:
  1. Always call `flow_status` first to verify sign-in, open project, plan, and remaining credits (use `flow_new_project` when starting a new film).
  2. Check `flow_assets` and `flow_characters` before generating to avoid duplicating existing assets. Create characters via `describe` (0-credit Nano Banana portrait), never by uploading photos of real-looking people (which can trigger video refusals).
  3. **Free First, Paid Last**: Lock characters, locations, props, and keyframes as 0-credit stills first. Plan the whole sequence in one `flow_generate` call (`Omni 1.1 Flash` 360p/720p for drafts/transitions; `Veo 3.1` 8s Lite/Fast/Quality where needed), set `max_credits`, poll with `flow_wait` until `finished: true`, and use `flow_download` if media finished in Flow without arriving on disk—never regenerate and pay twice.
  4. **Inspect at ~8 fps**: Review every clip frame by frame before sign-off (morphs happen mid-motion, not on thumbnails).
- **0-Credit Stills & Characters (`art_director`, `keyframe_artist`)**:
  - `flow_character` / `flow_character_edit` / `flow_characters` for reusable cast members (`asset:<name>`; pass `outfit` on scenes where a locked character changes clothes).
  - `flow_generate` (image mode) or `flow_agent_images` (parallel batch with `references` + `scene_references`; `reference_previous: true` on sequential stills) for turnaround sheets, location plates, prop sheets, and `Frame 0` / `Frame N` keyframes at 0 credits.
- **Video Generation & Continuity (`cinematographer`)**:
  - `flow_techniques` for 39 built-in camera/transition presets (use at most one per scene, no competing move in prose); `flow_generate` for `Veo 3.1` (`first_frame` + `last_frame`) or `Gemini Omni` (`reference_images`).
  - **Composer Constraint**: Flow's composer accepts **either** `first_frame`/`last_frame` **or** `reference_images`, never both. When a shot needs a start frame (or `chain_previous`) **and** a locked character together, use `flow_continue` (`mode: "exact"` for invisible joins, `mode: "likeness"` when character likeness must be held across a cut; `first_frame_at` to trim trailing dead air). Re-anchor after 2–3 chained hops. Use `flow_edit` for video-to-video relighting/restyle.
- **Narration, Timing & Assembly (`voice_director`, `sound_designer`, `production_packager`)**:
  - `flow_voices` and `flow_narrate` (free local Kokoro or Google AI Studio voices) + `flow_transcribe` (word-level timestamps).
  - `flow_assemble` (join clips with `music`, `voiceover`/`voice_lines`, `inserts`, `loudness`, `duck_music`, and `trims` for J/L-cuts and trimming `0.03–0.05s` AI audio overhang) and `flow_captions` (verify `flow_transcribe` names/splits with the user before burning subtitles + `.srt`).
  - Link all rendered outputs from `~/flow-mcp-out/<project>/` into `movie_memory.db` via `cli.py db-link-media`.

---

## 7. Master Orchestrator & Coordinator Execution Rules

As the **Coordinator** of this studio, your job is to **coordinate the 8 specialized subagents and execute their exact saved outputs** in Google Flow (`flow_*`) and `movie_memory.db`—**never** bypass them or write ad-hoc prompts yourself.

### A. The Iron Law: Never Bypass Subagent Outputs
1. **Zero Ad-Hoc Prompt Writing**: Never invent, improvise, or rewrite image, video, voice, or sound prompts on the fly when calling `flow_generate`, `flow_character`, `flow_continue`, or TTS tools. Every prompt must come verbatim from the owning subagent's saved file in `<project>/prompts/`:
   - Global Asset Plates (`@char_*`, `@loc_*`, `@prop_*`) → `art_director` (`01_art_director_asset_locks.md`)
   - Voice DNA & TTS Synthesis (`@voice_*`) → `voice_director` (`02_voice_director_tts_prompts.md`)
   - Per-Shot `Frame 0` & `Frame N` Keyframes → `keyframe_artist` (`03_keyframe_and_storyboard_prompts.md`)
   - Per-Shot Video Prompts (`Omni 1.1 Flash` / `Veo 3.1`) → `cinematographer` (`04_cinematographer_video_prompts.md`)
   - 4-Stem Soundstage, Foley, Score & J/L-Cuts → `sound_designer` (`05_soundstage_and_audio_cues.md`)
2. **Route Fixes Back to the Owner**: If a shot needs a change or `flow-mcp` needs a cleaner prompt format, `send_message` to the owning subagent (`art_director`, `keyframe_artist`, or `cinematographer`), save its updated output to `<project>/prompts/`, and execute that exact updated prompt.
3. **Save Before Executing**: Write every subagent's complete output to `<project>/prompts/` before calling any `flow_*` tool.

### B. Stage-by-Stage Execution Pipeline (No Skipping Stages)
1. **Stage 1 — Narrative & Script Lock (`production_supervisor` → `showrunner` → `screenwriter`)**: Lock the Creative Direction Tuple and duration-locked scripts ($\le 10.0\text{s}$ per micro-shot, adhering to `generative-film-craft`). Save scripts/`SERIES_BIBLE.md` and **pause for user approval**.
2. **Stage 2 — Global Asset Locking (`art_director` → `flow_generate` image mode, 0 credits)**: Render and download Master Location Plates (`@loc_*`), Hero Prop Sheets (`@prop_*`), and Character Turnarounds (`@char_*`, or `flow_character` via `describe`—never real-person photos) to `<project>/assets/plates/`. Link in `movie_memory.db`.
3. **Stage 3 — Per-Shot Keyframes (`keyframe_artist` → `flow_generate` image mode, 0 credits)**:
   - **Pass 3A (`Frame 0`)**: Queue `Frame 0` using `keyframe_artist`'s Multi-Image Fusion prompt + Stage 2 `reference_images` (`maxItems: 3`).
   - **Pass 3B (`Frame N`)**: Once `Frame 0` is downloaded, queue `Frame N` using `keyframe_artist`'s Delta-Edit prompt anchored directly on `reference_images: [frame_0_path]`.
   - Save under `<project>/assets/keyframes/`, link via `cli.py db-link-media`, and **pause for user review**.
4. **Stage 4 — Video Generation (`cinematographer` → `flow_generate` / `flow_continue`)**:
   - **State the exact expected credit cost** before queuing paid video generation (`Omni 1.1 Flash` 360p/720p for drafts/transitions; `Veo 3.1` 8s Lite/Fast/Quality where needed).
   - **Scene 1 Checkpoint**: Generate Scene 1 first (`first_frame: Frame 0`, `last_frame: Frame N`, or `Omni` + `reference_images`, or `flow_continue` when both start frame and character lock are needed), inspect **frame by frame at ~8 fps**, and **pause for user review** before queuing remaining scenes.
5. **Stage 5 — Voice, Soundstage & Assembly (`voice_director` + `sound_designer` → `flow_assemble`)**:
   - Synthesize voice tracks via Fish Audio (`s2.1-pro-free`) / `flow_narrate`, assemble with `flow_assemble` (`loudness`, `duck_music`, `inserts`, J/L-cut `trims`, and trimming `0.03–0.05s` AI audio overhang), run `flow_transcribe`, verify names/splits with the user, burn captions via `flow_captions`, and run `cli.py validate` / `db-ingest` / `db-link-media`.

### C. Google Flow MCP Operational Rules
1. **Single-Browser Concurrency Lock**: Only the Coordinator calls `flow_*` MCP tools (never multiple subagents concurrently). When any `flow_*` call returns `still_working: true`, poll exclusively with `flow_wait` until `finished: true`.
2. **Use `flow_generate` (Not `flow_agent_images`) & Reference by Short Asset Name**: `flow_agent_images` rewrites prompts in Agent Mode and then searches the gallery by the input string, causing `"Not found"` errors. Always use `flow_generate` (`type: "image"`, 0 credits) and reference existing images/characters by their short `asset:<title>` or `asset:<character_name>` handle (from `flow_assets` / `flow_characters`) or local file path.
3. **Short 1–2 Sentence `[FLOW COMPOSER PROMPT]` Block (20–45 Words Max)**: Because `flow-mcp` locates newly generated tiles by typing the prompt into Flow's gallery search bar, long paragraphs or special symbols (`#hex`, `@tags`, `[brackets]`, colons) trigger `"Not found"` search failures—and visual details are already carried by the attached `reference_images` or `first_frame`/`last_frame`. Therefore, every `art_director`, `keyframe_artist`, and `cinematographer` prompt must include a **`[FLOW COMPOSER EXECUTION]`** block containing: (a) the exact `reference_images` / `first_frame` / `last_frame` short asset handles, and (b) a **concise 1–2 sentence (`20–45 words max`), symbol-free `[FLOW COMPOSER PROMPT]`** stating only the camera framing/move and the specific pose or UI delta.
