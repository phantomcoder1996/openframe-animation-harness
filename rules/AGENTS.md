# Multi-Agent Animation Studio for Anti-Gravity

This workspace is configured with an end-to-end, multi-agent generative animation production studio for **Google Veo 3.1**, **Gemini Omni Flash** (`gemini-omni-1.1-flash`), **Gemini 2.5 Flash Image** (`Nano Banana Pro` / `Imagen 3`), and **Gemini TTS Flash**, adhering to the 10-second single-clip generation limit, Google Flow `@tag` handle consistency, Start/End Frame (`Frame 0` / `Frame N`) Delta-Edit conditioning, and a persistent **Movie Continuity RAG Database** (`movie_memory.db`).

## 1. Configured Subagents (`agents/`)

The following 8 subagents are available to produce scenes end-to-end:

| Agent Name | Role | Primary Function |
| :--- | :--- | :--- |
| `production_supervisor` | Master Orchestrator & Co-Director | Directorial grammar, pipeline orchestration, project packaging, RAG consistency |
| `showrunner` | Narrative Architect & Drama Lead | Conflict curves, 3-act pacing, dramatic stakes, 2-3 plot twist options |
| `screenwriter` | Dialogue Screenwriter & Casual Speech Lead | Naturalistic casual dialogue, contractions, sentence fragments, anti-novelistic prose |
| `art_director` | Visual Development & Global Asset Locking | 4-view turnaround sheets (`#808080`), master location plates, hero props, `@tags` |
| `voice_director` | Voice Identity & Vocal Performance | Voice profiles (timbre, pitch, resonance), syllabic timing, Gemini TTS Flash directives |
| `cinematographer` | Director of Photography & Video Prompts | Micro-shot breakdowns (<= 10s), camera staging, Omni & Veo video prompt writing |
| `keyframe_artist` | Shot Keyframe Director (F0 & FN) | Veo Frame 0 Multi-Image Reference Fusion & Frame N Delta-Edit composition |
| `sound_designer` | Supervising Sound Editor & Staging | 4-stem soundstage (DX, AMB, SFX, MX), inline video audio tags, J/L-cuts |

---

## 2. Production Pipeline Flow

```mermaid
flowchart TD
    Supervisor["1. Production Supervisor & Co-Director"]
    RAG[("Movie Continuity RAG DB\n(movie_memory.db / .json)\nPrompts + Rendered Media URIs")]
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

## 3. Strict Generative Guardrails & Model Paradigms

1. **The 10-Second Physical Law**:
   - Single video generation model limit is strictly 10.0 seconds.
   - Recommended micro-shot duration is 2.5s – 8.0s for dramatic pacing and cut-on-action transitions.

2. **Google Veo 3.1 Start/End Frame Interpolation**:
   - Conditioned on `first_frame` (`Frame 0`) and `last_frame` (`Frame N`).
   - The video prompt must direct **only camera movement, action trajectory, and physics**. Never re-describe static set dressings or costume elements already rendered in the keyframes.
   - Keyframe Generation: `Frame 0` is composed via Multi-Image Reference Fusion (`@char` + `@loc` + `@prop`). `Frame N` must be prompted using the **Delta-Edit Method** anchored on `Frame 0` to prevent background or anatomical drift.

3. **Gemini Omni Flash (`gemini-omni-1.1-flash`) Reference Conditioning**:
   - Conditioned on Reference Materials (`@char_...`, `@loc_...`, `@prop_...`).
   - Use `environment-reference-only` on location plates to ensure the model matches materials and lighting without locking into the empty plate's exact camera perspective.
   - Prompts must divide duration into timestamped sub-beats (`[00:00 - 00:03]`, `[00:03 - 00:07]`).
   - Positive Lock Stack only: Avoid negative clauses like "no camera shake"; instead write "smooth mechanical slider track".

4. **Movie Continuity RAG Database**:
   - All shots, prompts, entities, and rendered image/video file URIs are indexed into `movie_memory.db`.
   - Before drafting new scenes, retrieve historical context packs via `studio_toolkit rag-context-pack`.
   - When keyframes or video clips are rendered, link them immediately via `studio_toolkit db-link-media`.

---

## 4. Deterministic Studio CLI Commands

```bash
# Validate project or scene manifest against strict studio schemas
python3 tools/studio_toolkit/cli.py validate path/to/scene_manifest.json

# Export project into copy-paste prompt cards and machine manifests
python3 tools/studio_toolkit/cli.py export path/to/scene_manifest.json ./exported_package

# Ingest scene or project into the Movie Continuity RAG database
python3 tools/studio_toolkit/cli.py db-ingest path/to/scene_manifest.json --db ./movie_memory.db

# Perform hybrid semantic/lexical RAG search
python3 tools/studio_toolkit/cli.py rag-search --db ./movie_memory.db --query "dramatic low angle lighting" --tags "@char_protagonist"

# Retrieve full continuity context pack for an upcoming scene
python3 tools/studio_toolkit/cli.py rag-context-pack --db ./movie_memory.db --location "@loc_main_stage" --characters "@char_lead"

# Link rendered asset files or video generations to RAG memory
python3 tools/studio_toolkit/cli.py db-link-media --db ./movie_memory.db --shot-id SHOT_01 --start-frame assets/keyframes/shot_01_f0.png --end-frame assets/keyframes/shot_01_fn.png --video assets/videos/shot_01_veo.mp4
```
