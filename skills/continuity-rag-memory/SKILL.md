---
name: continuity-rag-memory
description: Query and update the Movie Continuity RAG Database (movie_memory.db SQLite) directly to retrieve historical prompts, character/prop appearance states, prior location shots, and linked rendered images/videos across scenes for long-horizon consistency.
---

# Movie Continuity RAG Memory Skill

This skill governs how production agents interact directly with the **Movie Continuity RAG SQLite Database** (`.agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py` / `memory_db.py`) to guarantee long-range visual, spatial, and prompt consistency across an entire multi-scene film. Agents **always query `movie_memory.db` (SQLite) directly** via `cli.py rag-search` and `cli.py rag-context-pack`; JSON export (`cli.py db-export-json`) is strictly for human inspection.

This skill provides persistent visual and prompt memory across scenes for long-horizon consistency.
1. **Every locked Asset (`@char_*`, `@loc_*`, `@prop_*`, `@voice_*`)**, its appearance-state variants, its locking prompt, and the file path (`media_uri`) to its rendered reference sheet or audio file.
2. **Every Scene & Shot**, including:
   - Camera angle, focal length, movement, lighting stage, and duration ($\le 10.0\text{s}$).
   - **Image Prompts**: `start_frame_prompt` (`Frame 0`) and `end_frame_prompt` (`Frame N`).
   - **Actual Rendered Image Links**: `start_frame_image_uri` and `end_frame_image_uri`.
   - **Video Prompts**: `omni_video_prompt` ($\le 10\text{s}$ Reference-Materials format), `veo_interpolation_prompt` (`Frame 0` $\to$ `Frame N` format), and `veo_cinematographic_prompt`.
   - **Actual Rendered Video & Audio Links**: `rendered_video_uri` and `dialogue_audio_uris`.
   - **Continuity Chaining Links**: `chained_from_shot_uid` tracking cross-shot and cross-scene visual inheritance.

---

## 1. Pre-Scene Retrieval Workflow (Mandatory Before Drafting Prompts)

Before the `art_director`, `cinematographer`, or `keyframe_artist` writes prompts for a new scene or shot, run a RAG query against `./movie_memory.db` to retrieve existing anchors:

### A. Retrieve a Full Scene Continuity Context Pack
```bash
python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py rag-context-pack \
  --db ./movie_memory.db \
  --location "@loc_reference_archives" \
  --characters "@char_layan,@char_zayd" \
  --props "@prop_photonic_slate,@prop_geological_survey"
```
**What this returns**:
- Canonical & latest appearance-state prompts and `media_uri` links for all requested characters, locations, and props.
- Historical shots filmed in the same `@loc_*` location, grouped by camera angle and lighting vector, along with their `start_frame_image_uri`, `end_frame_image_uri`, and `rendered_video_uri`.

### B. Hybrid Semantic + Keyword + Tag Search (`rag-search`)
When looking for a specific camera setup, lighting mood, or prop interaction from earlier in the movie:
```bash
python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py rag-search \
  --db ./movie_memory.db \
  --query "Over-the-shoulder across low cedar divider warm reading lamp dusk" \
  --tags "@char_layan,@char_zayd" \
  --location "@loc_reference_archives" \
  --top-k 5
```
**How to use the retrieved records**:
1. **Prompt Consistency**: Reuse the exact proven architectural descriptors, hex color benchmarks, and Positive Lock Stack clauses from the retrieved shots.
2. **Visual Reference Chaining**: If a retrieved shot has a populated `end_frame_image_uri` or `start_frame_image_uri` from the same camera setup, attach that image URI as a conditioning reference in the new shot's `Frame 0` prompt or Omni `INPUT ROLES` block!

---

## 2. Post-Scene Ingestion & Media Linking Workflow

### A. Ingest Scene or Project Manifest into the RAG DB
Whenever a scene manifest or master JSON is created or updated:
```bash
python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py db-ingest <manifest_or_project.json> --db ./movie_memory.db
```
This updates `./movie_memory.db` (SQLite FTS5 + TF-IDF index) directly for agent queries. (To export a human-readable snapshot for manual review, run `cli.py db-export-json --db ./movie_memory.db`.)

### B. Link Actual Rendered Images (`Frame 0`, `Frame N`, Asset Sheets) & Videos (Auto-Locked Latest Generation)
`movie_memory.db` is the **sole source of truth** (do not use `STUDIO_TRUTH.json` or `truth-*` commands). Whenever an image generator (Nano Banana Pro / Imagen 3), video generator (Veo 3.1 / Gemini Omni), or audio generator renders a QA-verified file, link it immediately to its shot or asset record in `movie_memory.db`—the **latest generation is automatically assumed `approved` and `locked`** unless the user changes it later or queues a signal in `signals`:
```bash
python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py db-link-media \
  --db ./movie_memory.db \
  --shot-id SCENE_08_SHOT_01 \
  --start-frame assets/keyframes/SCENE_08/SCENE_08_SHOT_01_frame_0.png \
  --end-frame assets/keyframes/SCENE_08/SCENE_08_SHOT_01_frame_N.png \
  --video assets/videos/SCENE_08/SCENE_08_SHOT_01_veo.mp4 \
  --provider google_flow \
  --model "Veo 3.1 - Lite" \
  --provider-handle "asset:SCENE_08_SHOT_01" \
  --credits 10 \
  --start-prompt "<exact Frame 0 prompt sent>" \
  --end-prompt "<exact Frame N prompt sent>" \
  --prompt "<exact video prompt sent>" \
  --conditioning-mode start_end_frames \
  --refs "@char_layan,@char_zayd,@loc_reference_archives"
```
Always pass `--refs` with the referenced `@asset_tag`s / `asset_id`s (or `image_shot:<id>`) so `image_shot_references`, `video_shot_references`, and `shot_assets` record every dependency edge by foreign-key ID (and `frame_N` is automatically linked to `frame_0` via `anchor_image_shot_id`). Always pass the exact prompt that produced each take (never the shot's plan prompt re-used for every take). Each new path becomes a new take; earlier takes are marked `rejected` but kept with their prompts, so the take log can later show which prompts and models fail. When you finish a signal, `db-signal-done` copies its instruction into the flagged take's `review_note`, so the reason for the rejection is kept too.
Or link a rendered asset sheet (updates `media_uri`, `provider`, `provider_handle`, `locking_prompt`, and sets `approval_status = 'approved'`):
```bash
python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py db-link-media \
  --db ./movie_memory.db \
  --asset-id CHAR_LAYAN \
  --media-uri assets/characters/char_layan.png \
  --provider google_flow \
  --provider-handle "asset:CHAR_LAYAN" \
  --prompt "<exact turnaround locking prompt sent>"
```
Or register an audio stem take (`DX`, `SFX`, `MX`, `AMB`):
```bash
python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py db-record-audio \
  --db ./movie_memory.db \
  --shot-id SCENE_08_SHOT_01 \
  --audio-path assets/audio/SCENE_08_SHOT_01_dx.wav \
  --stem-type DX \
  --language en \
  --provider elevenlabs \
  --model eleven_v3 \
  --provider-handle "<voice_id>" \
  --prompt "<exact TTS prompt sent>" \
  --status approved
```
