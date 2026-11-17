# Antigravity Animation Studio Plugin

An end-to-end, multi-agent generative animation production studio for **Google Antigravity**. Built for professional cinematic workflows targeting **Google Veo 3.1**, **Gemini Omni Flash** (`gemini-omni-1.1-flash`), **Gemini 2.5 Flash Image** (`Nano Banana Pro` / `Imagen 3`), and **Gemini TTS Flash**.

Features deterministic 10-second micro-shot planning, Google Flow `@tag` entity handles, Start/End Frame (`Frame 0` / `Frame N`) Delta-Edit interpolation, and a persistent **Movie Continuity RAG Database** (`movie_memory.db`) for long-horizon multi-scene consistency.

---

## 🌟 Core Architectural Pillars

1. **The 10-Second Physical Law**:
   - Single video generation models strictly enforce a 10.0-second limit.
   - Micro-shots are budgeted dynamically between 2.5s and 8.0s with motivated Cuts-on-Action, Shot-Reverse-Shot cadence, and split audio J/L-cuts.

2. **Google Veo 3.1 Start/End Frame Interpolation**:
   - Conditioned on `first_frame` (`Frame 0`) and `last_frame` (`Frame N`).
   - The video prompt directs *only* camera motion trajectory, actor action verbs, and secondary physics (never re-describing static costume or set elements).
   - Keyframe Generation: `Frame 0` uses Multi-Image Reference Fusion (`@char` + `@loc` + `@prop`), and `Frame N` uses the **Delta-Edit Method** anchored on `Frame 0` to eliminate visual drift.

3. **Gemini Omni Flash Reference Materials Conditioning**:
   - Conditioned on Reference Materials (`@char_...`, `@loc_...`, `@prop_...`).
   - Uses `environment-reference-only` on location plates so the model inherits lighting and materials without locking camera perspective.
   - Prompts feature timecoded sub-beats (`[00:00 - 00:03]`) and a Positive Lock Stack.

4. **Movie Continuity RAG Database (`movie_memory.db`)**:
   - Hybrid lexical (SQLite FTS5 BM25) and semantic (TF-IDF vector cosine similarity) memory engine.
   - Tracks all prompts, character/location/prop states, and links rendered image (`Frame 0`, `Frame N`) and video file URIs across scenes.

---

## 🤖 Configured Subagents (`agents/`)

| Subagent | Role | Directorial Function |
| :--- | :--- | :--- |
| `production_supervisor` | Master Orchestrator & Co-Director | Directorial grammar, pipeline orchestration, project packaging, RAG consistency |
| `showrunner` | Narrative Architect & Drama Lead | Conflict curves, 3-act pacing, dramatic stakes, 2-3 plot twist options |
| `screenwriter` | Dialogue Screenwriter & Casual Speech Lead | Naturalistic casual dialogue, contractions, sentence fragments, anti-novelistic prose |
| `art_director` | Visual Development & Global Asset Locking | 4-view turnaround sheets (`#808080`), master location plates, hero props, `@tags` |
| `voice_director` | Voice Identity, Acting & Neural TTS | Voice profiles, Fish Audio dialogue generation (mandated model: `s2.1-pro-free`), Gemini TTS directives |
| `cinematographer` | Director of Photography & Video Prompts | Micro-shot breakdowns (<= 10s), camera staging, Omni & Veo video prompt writing |
| `keyframe_artist` | Shot Keyframe Director (F0 & FN) | Veo Frame 0 Multi-Image Reference Fusion & Frame N Delta-Edit composition |
| `sound_designer` | Supervising Sound Editor & Staging | 4-stem soundstage (DX, AMB, SFX, MX), inline video audio tags, J/L-cuts |

---

## 🛠️ Specialized Production Skills (`skills/`)

- `generative-film-craft`: Mandatory model-behavior craft rules (prompt order, timeline-bound dialogue, positive-only phrasing, one-camera-move discipline, renderability matrix, Flow continuity modes, 8 fps QA).
- `google-flow-execution`: Mandatory Google Flow MCP execution & prompt formatting skill (`[FLOW COMPOSER EXECUTION]` block with short 1–2 sentence `20–45 words max` symbol-free prompts + short `asset:<title>` handles, zero ad-hoc prompt writing).
- `co-director-creative-strategy`: Directorial axes (POV, creative strategy, aesthetic archetypes) and top-down agent directives.
- `narrative-drama-twists`: Conflict curves, 3-act pacing, and 2-3 plot twist alternatives.
- `natural-dialogue-screenplay`: Natural casual dialogue, anti-archaic prose, mandatory contractions, sentence fragments, and subtext.
- `character-locking`: Deterministic character DNA, 4-view turnaround sheets on neutral grey (`#808080`), and `@tag` reference locks.
- `location-locking`: Master Location Plates (empty sets), 180° axis staging, lighting vectors, and spatial landmarks.
- `hero-prop-locking`: Prop taxonomy (Set Dressing vs Hero Props vs MacGuffins vs VFX) and 4-angle prop sheets.
- `fish-audio-api`: High-fidelity neural speech synthesis via Fish Audio, strictly instructed to use the free flagship model `s2.1-pro-free` (free for November) with inline emotion tags.
- `voice-design-locking`: Character vocal identity (timbre, resonance, pitch baseline, accent) and voice synthesis prompts.
- `vocal-performance-director`: Sentence-level intonation, emphasis targets, stability, and emotional tone for Gemini TTS.
- `shot-transition-planner`: $\le 10\text{s}$ shot budget, micro-shot pacing, Cut-on-Action, Shot-Reverse-Shot, and Frame 0/N interpolation.
- `shot-keyframe-builder`: Veo Start Frame (`Frame 0`) Reference Fusion and End Frame (`Frame N`) Delta-Edit prompts.
- `veo-omni-prompt-builder`: Empirically optimized video prompt builder for Google Veo 3.1 and Gemini Omni Flash.
- `soundstage-designer`: 4-stem soundstage (DX, AMB, SFX, MX), inline sound tags, and J/L-cut split audio timing.
- `continuity-rag-memory`: Queries and updates the Movie Continuity RAG Database (`movie_memory.db`).
- `production-packager`: Schema validation, project scaffolding, and package exports.

---

## 📦 Installation & Usage

### 1. Install as an Antigravity Plugin

You can install this plugin into your Antigravity environment:
```bash
agy plugin install /path/to/antigravity-animation-studio
```

### 2. Scaffold a New Movie Project Repository

To initialize a dedicated movie project repository with all directories, templates, and the RAG memory database:
```bash
python3 /path/to/antigravity-animation-studio/tools/studio_toolkit/cli.py init /path/to/my-new-movie --title "My Movie Title" --logline "A compelling cinematic logline."
```

### 3. Studio Toolkit CLI Commands

```bash
# Validate scene or project manifest
python3 tools/studio_toolkit/cli.py validate scenes/scene_01.json

# Export project into human prompt cards & machine JSON manifests
python3 tools/studio_toolkit/cli.py export scenes/scene_01.json ./exported_package

# Ingest scene into Movie Continuity RAG database
python3 tools/studio_toolkit/cli.py db-ingest scenes/scene_01.json --db ./movie_memory.db

# Hybrid RAG search for historical prompts and shots
python3 tools/studio_toolkit/cli.py rag-search --db ./movie_memory.db --query "dramatic low angle lighting" --tags "@char_lead"

# Retrieve full continuity context pack for an upcoming scene
python3 tools/studio_toolkit/cli.py rag-context-pack --db ./movie_memory.db --location "@loc_archives" --characters "@char_lead"

# Link actual rendered image (Frame 0, Frame N) or video files to RAG memory
python3 tools/studio_toolkit/cli.py db-link-media --db ./movie_memory.db --shot-id SHOT_01 --start-frame assets/keyframes/shot_01_f0.png --end-frame assets/keyframes/shot_01_fn.png --video assets/videos/shot_01_veo.mp4
```

---

## 📄 License
MIT License. Created for professional generative filmmaking with Antigravity.
