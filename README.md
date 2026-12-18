# OpenFrame Animation Harness

<p align="center">
  <img src="assets/readme/hero_tafeeda_studio.png" alt="Tafeeda directing the OpenFrame Animation Harness studio" width="100%" />
</p>

An end-to-end, multi-agent generative animation harness for **Google Antigravity**. Instead of fragile one-off prompting, **OpenFrame** orchestrates 8 specialized creative agents, modular provider skills, multimodal visual QA, and a persistent SQLite Continuity RAG database (`movie_memory.db`) to take an idea from script to mastered 4-stem film.

> **Companion UI:** Looking for a live visual dashboard to inspect takes, tune agent skills, track credit efficiency, and queue regeneration signals? Check out **[`openframe-crewcontrol`](https://github.com/phantomcoder1996/openframe-crewcontrol)**.

---

## 🌟 The 4 Core Pillars

<p align="center">
  <img src="assets/readme/pillars_four_edges.png" alt="OpenFrame Four Core Pillars: Modular Skills, Bible + Memory DB, Visual QA, Live Crew Control" width="100%" />
</p>

1. **Modular Skills (Guidebooks + Locking + Swappable APIs)**
   Upgrade a skill or swap an image/video/audio model once in `model_registry.json`—every future project inherits it automatically. Prompt craft is decoupled from execution (`exec-google-flow`, `exec-google-tts`, `exec-fish-audio`, `exec-elevenlabs`).
2. **Bible + Memory DB (`SERIES_BIBLE.md` + `movie_memory.db`)**
   SQLite + FTS5 hybrid RAG acts as the **Single Source of Truth**. It tracks `@char_*`, `@loc_*`, and `@prop_*` locks, historical prompts, takes, credit spend, and downstream dependencies across scenes.
3. **Multimodal Visual QA (Agents With Eyes)**
   Agents inspect generated keyframes and video frames (~4–8 fps) to catch character drift, prop fusion, or continuity errors and route fixes back to the owning agent—never ad-hoc in the Coordinator.
4. **Live Crew Control (Cascade Signaling & Continuity)**
   Flag a single shot or asset for regeneration in `signals`; `cli.py db-dependents` discovers all non-locked downstream dependents (`frame_0` → `frame_N` → `video_shots`) without wiping approved shots.

---

## 🎬 5-Stage Production Pipeline & 8-Agent Crew

<p align="center">
  <img src="assets/readme/pipeline_tafeeda_workflow.png" alt="5-Stage Pipeline: Script, Asset Locks, Keyframes, Video, Sound & Mix" width="100%" />
</p>

| Agent | Role | Stage & Responsibility |
| :--- | :--- | :--- |
| `production_supervisor` | Creative Director & Show Supervisor | Stage 1 & Packaging: Creative Direction Tuple, `model_registry.json` routing, `SERIES_BIBLE.md` |
| `showrunner` | Narrative Architect | Stage 1: Conflict curves, 2s visual hooks, plot twists, model-bounded beat sheets |
| `screenwriter` | Dialogue Screenwriter | Stage 1: Naturalistic casual dialogue, contractions, subtext, 1.0x timing |
| `art_director` | Visual Development & Asset Locks | Stage 2: 4-view `#808080` character/prop turnarounds, empty 16:9 location plates, `@tags` |
| `voice_director` | Voice & TTS Director | Stage 5: Ensemble Voice DNA, strict `1.0x` speed lock, intonation/tashkeel/IPA cues |
| `cinematographer` | Director of Photography | Stage 3A & 4: Shot plan, framing contrast, `plate_scope`, conditioning mode & video prompts |
| `keyframe_artist` | Shot Keyframe Director | Stage 3B: `Frame 0` Multi-Image Fusion & `Frame N` Delta-Edit anchored on `Frame 0` |
| `sound_designer` | Supervising Sound Editor | Stage 5: 4-stem soundstage (`DX`, `AMB`, `SFX`, `MX`), J/L-cuts, `-14` LUFS & captions |

---

## 📦 Installation & Dependencies

### 1. Install the Plugin

Clone or install `openframe-animation-harness` into your Antigravity plugins directory:

```bash
agy plugin install /path/to/openframe-animation-harness
```

Or place it directly in your workspace under `.agents/plugins/openframe-animation-harness/`.

### 2. Required & Optional MCP Dependencies

| Dependency | Purpose | Required? | Setup Link |
| :--- | :--- | :--- | :--- |
| **Flow MCP (OpenFrame Fork)** | Google Flow image/video generation (Nano Banana, Veo 3.1, Omni 1.1/1.2), Kokoro/Gemini TTS, FFmpeg assembly, `whisper.cpp` captions, plus `flow_rename` & `flow_assets` search | **Recommended** (Default image/video backend) | [`phantomcoder1996/flow-mcp`](https://github.com/phantomcoder1996/flow-mcp) (forked from [`GTAI-1/flow-mcp`](https://github.com/GTAI-1/flow-mcp)) |
| **Google Gemini TTS API** | Expressive TTS (`gemini-3.8-flash-tts`, `gemini-3.8-flash-lite-tts`), per-turn style, inline `<tags>`, & Voice Design via REST/SDK (`exec-google-tts`; billed in USD, always asks before generating) | Optional (Audio) | [ai.google.dev](https://ai.google.dev) |
| **ElevenLabs MCP** | High-expression TTS (`eleven_v4`, `eleven_v3`), SFX (`sound_effects`), and Music generation | Optional (Audio/SFX) | `https://api.elevenlabs.io/v1/mcp` |
| **Fish Audio API** | Free/low-cost neural TTS (`s2.1-pro-free`) via REST (`exec-fish-audio`) | Optional (Audio) | [fish.audio](https://fish.audio) |

#### Setting Up Flow MCP (OpenFrame Fork)
Flow MCP drives Google Flow in a dedicated Chrome profile and bundles local `ffmpeg` + `whisper.cpp` utilities.
- **Prerequisites:** Node.js 22+, Google Chrome, FFmpeg, and `whisper.cpp` (for local captions).
- **Install & Login:**
  ```bash
  git clone https://github.com/phantomcoder1996/flow-mcp.git
  cd flow-mcp
  npm install && npm run build
  npm run login   # Sign in to your Google account in the dedicated Chrome window
  ```
- **Connect to Antigravity:** Add the `flow` server to your MCP config pointing to `/absolute/path/to/flow-mcp/dist/index.js`.

### 3. Environment Variables (`.env`)

Copy [`.env.example`](.env.example) to `.env` in your project root (or plugin root) and fill in the keys for the audio providers you choose to enable:

```bash
# Required only if using Fish Audio (exec-fish-audio / fish-s2.1-pro-free)
FISH_AUDIO_API_KEY=your_fish_audio_api_key

# Required only if using ElevenLabs MCP (exec-elevenlabs for TTS, SFX, or Music)
ELEVENLABS_API_KEY=your_elevenlabs_api_key

# Required only if using Google Gemini TTS API (exec-google-tts / gemini-3.8-flash-tts, billed in USD)
GEMINI_API_KEY=your_gemini_api_key
```

> [!NOTE]
> Google Flow (`exec-google-flow`) authenticates via your Chrome session (`npm run login`) and does not require an API key in `.env`. Never commit `.env` or `movie_memory.db` to git.

---

## 🚀 Quickstart CLI (`tools/studio_toolkit/cli.py`)

```bash
# 1. Scaffold a new movie project with directories, templates, and movie_memory.db
python3 tools/studio_toolkit/cli.py init /path/to/my-movie --title "My Movie" --logline "A short animated story."

# 2. Check pending regeneration signals & downstream dependents before generating
python3 tools/studio_toolkit/cli.py db-signals --db /path/to/my-movie/movie_memory.db

# 3. Pull a continuity context pack for an upcoming scene
python3 tools/studio_toolkit/cli.py rag-context-pack --db /path/to/my-movie/movie_memory.db --location "@loc_desk" --characters "@char_lead"

# 4. Link a QA-verified still, video, or asset take with actual provider metadata & credit spend
python3 tools/studio_toolkit/cli.py db-link-media --db /path/to/my-movie/movie_memory.db --shot-id SCENE_01_SHOT_01 --start-frame assets/keyframes/SCENE_01_SHOT_01_frame_0.jpeg --start-prompt "<exact prompt sent>" --provider google_flow --model "nano-banana-2.1" --provider-handle "asset:SCENE_01_SHOT_01_frame_0" --credits 0

# 5. Register an audio stem take (DX, SFX, MX, AMB)
python3 tools/studio_toolkit/cli.py db-record-audio --db /path/to/my-movie/movie_memory.db --shot-id SCENE_01_SHOT_01 --audio-path assets/audio/SCENE_01_SHOT_01_dx.wav --stem-type DX --language en --provider elevenlabs --model eleven_v3 --provider-handle "<voice_id>" --prompt "<exact prompt sent>" --status approved

# 6. Validate movie_memory.db directly (no redundant project_master.json needed)
python3 tools/studio_toolkit/cli.py validate --db /path/to/my-movie/movie_memory.db

# 7. Export prompt cards & folder hierarchy directly from movie_memory.db
python3 tools/studio_toolkit/cli.py export --db /path/to/my-movie/movie_memory.db /path/to/my-movie/exported_package
```

### Continuity & Database Consistency Guarantees
- **No Redundant `project_master.json`:** `cli.py init` does not scaffold `project_master.json`. `SERIES_BIBLE.md` holds the creative direction & model allowlist, and `movie_memory.db` is the sole structured source of truth (`validate --db` and `export --db` read directly from SQLite; `db-ingest` remains available for optional JSON import).
- **Provider-Agnostic Identifiers:** Use `asset_tag` (`@char_*`, `@loc_*`, `@prop_*`, `@voice_*`) as the canonical cross-scene tag and `provider` + `provider_handle` for provider-specific handles (avoid provider-locked `flow_handle` / `flow_tag` naming).
- **Right Command per Modality:** Use `db-link-media` for `image_shots`, `video_shots`, and `assets` (updating `media_uri`, `provider`, `provider_handle`, `locking_prompt`, and `approval_status`), and use `db-record-audio` for `audio_shots` (`DX`, `SFX`, `MX`, `AMB`).
- **Always Populate Entity Tags & Exact Prompts:** Keep `character_tags_json`, `prop_tags_json`, and `@`-prefixed `location_tag` populated on every shot via `db-ingest` so `rag-search` and `rag-context-pack` can retrieve shots by entity tag, and always pass the exact prompt, `--provider`, `--model`, `--provider-handle`, and `--credits` (or `--cost-usd` for USD-billed providers like `google_tts`) that produced each take.
- **Never Pass Frame Filenames as `shot_id`:** `db-update --type shot` and `db-link-media --shot-id` must target base shot IDs (e.g. `SCENE_01_SHOT_02`), never keyframe/take stems (`SCENE_01_SHOT_02_frame_0__take1`).

---

## 🤝 Contributing & Companion UI

- **Contributing Guide:** Read [`CONTRIBUTING.md`](CONTRIBUTING.md) for naming conventions, adding models to `model_registry.json`, writing derived skills (`<base>_<model-group>`), and adding execution providers (`exec-<provider>`).
- **Visual Control Plane:** Pair this harness with **[`openframe-crewcontrol`](https://github.com/phantomcoder1996/openframe-crewcontrol)** for live multi-agent monitoring, take comparison, credit analytics, and one-click regeneration signaling.

---

## 📄 License
MIT License.
