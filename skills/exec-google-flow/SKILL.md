---
name: exec-google-flow
description: Execution & MCP interface skill for Google Flow (flow MCP server). Default execution backend for all Google image, video, TTS, and local FFmpeg assembly tasks. Dispatches verbatim prompts from *_nanobanana, video-prompting_veo-omni, and tts-prompting_google-tts.
---

# Execution Skill — Google Flow MCP (`exec-google-flow`)

Pure tool-interface skill for executing **verbatim subagent prompts** inside Google Flow via the `flow` MCP server. This is the **default execution provider** for all Google models (`Nano Banana`, `Veo 3.1`, `Omni 1.1 / 1.2`, `Gemini TTS / Kokoro`, and local assembly).

## 1. Pre-Flight & Single-Browser Concurrency Lock
1. Only the **Coordinator** calls `flow_*` tools (never concurrent subagents).
2. Always call `flow_status` first to verify sign-in, active project, plan, and remaining credits (`flow_new_project` for a new film), and check `flow_assets` / `flow_characters` before generating.
3. Query `<project>/movie_memory.db` (`cli.py db-signals` + `cli.py db-dependents`) before any generation (`movie_memory.db` is the sole source of truth—never use `STUDIO_TRUTH.json` or `truth-*` commands): never overwrite `approved` / `locked` rows unless the user requests a change or there is an active signal in `signals`, **present any non-locked downstream dependents + expected credit cost to the user for approval before cascading**, pull `asset:<title>` handles from `provider_handle`, and delete executed signals via `cli.py db-signal-done`.

## 2. Dispatch Rules by Modality
- **Image (`0` credits):** Always use `flow_generate` (`type: "image"`, `aspect_ratio`, `max_credits: 0`), referencing existing media by short `asset:<title>` (`maxItems: 3`). Do **not** use `flow_agent_images` (causes gallery `"Not found"` errors on long prompts).
- **Flow Characters (`0` credits):** After generating and approving a character's `#808080` 4-view turnaround sheet (`asset:CHAR_<NAME>`), register it in the active Flow project via `flow_character` (`name`, `image: "asset:CHAR_<NAME>"`, `look`, `personality`, optional `voice`) and verify with `flow_characters`. *(Requires Flow's left-hand sidebar menu to be visible in Chrome.)* Registered Flow Characters can then be passed as `asset:<name>` in `reference_images` for stills or `reference_images`-mode video clips.
- **Video (`Omni` / `Veo 3.1`):**
  - State the exact credit cost to the user before queuing paid video jobs and enforce `max_credits`.
  - **Composer Constraint:** `flow_generate` accepts **either** `first_frame`/`last_frame` **or** `reference_images`, never both. Use `flow_continue` (`mode: "exact"` or `"likeness"`, `first_frame_at` to trim dead air) whenever a shot needs both a start frame and a character lock.
  - Poll exclusively with `flow_wait` until `finished: true`; use `flow_download` if a finished asset is missing on disk (never regenerate and pay twice).
  - Inspect every rendered video clip frame-by-frame (~`4–8 fps` contact sheet) before sign-off.
- **TTS & Captions:** `flow_voices`, `flow_narrate`, `flow_transcribe`, `flow_captions`.
- **Assembly:** Use `flow_assemble` (`loudness: -14`, `duck_music`, `trims` to cut `0.03–0.05s` overhang). If `flow_assemble` errors (e.g., `spawn ffprobe ENOENT`) or `xfade`/`acrossfade`/`tpad` transitions are needed, run local `ffmpeg` directly using the same `-14` LUFS, `0.35s` cross-dissolve, `acrossfade=d=0.35:c1=tri:c2=tri`, and `1.0x` V.O. rules.

## 3. Flow Asset Naming, Lookup & Zero Re-Upload Rule
1. **Strict Local vs. Flow Mapping:** Local files always use `SCENE_XX_SHOT_YY_frame_0[__takeN].jpeg`, `_frame_N[__takeN].jpeg`, and `SCENE_XX_SHOT_YY[__takeN].mp4` (owned by `keyframe_artist` / `cinematographer`). Because Flow's web UI often auto-summarizes titles after generation (e.g., `"Character staring at giant monolith"` instead of `<project>-scene-XX`), the **Coordinator** owns syncing Flow's actual `provider_handle` back to `movie_memory.db`.
2. **Always Record `provider_handle`, Actual Credits, FK Refs & Auto-Lock Latest Generation:** Check `flow_status` before and after `flow_generate` / `flow_continue` to measure the **actual deducted credits** (`credits_before - credits_after`). Right after `flow_wait` finishes and passes QA, run `flow_assets` to read the exact Flow gallery title (newest items appear first) and immediately save the take, `provider_handle`, `model`, `--refs` (referenced `@asset_tag`s/`asset_id`s so FK dependency tables are populated), and `--credits <ACTUAL_SPENT>` in `movie_memory.db` as the active `approved`/`locked` generation (`cli.py db-link-media --provider google_flow --credits <N> --model "<MODEL>" --provider-handle "asset:<exact_flow_title>" --prompt "<EXACT_PROMPT_SENT>" --refs "<comma_separated_refs>"`; for stills use `--start-prompt` / `--end-prompt`, for videos add `--conditioning-mode`, and for asset sheets use `--asset-id <ASSET_ID> --media-uri <path>`). Assume the latest generation is locked and approved unless the user changes it later (or queues a signal), and delete any satisfied signal via `cli.py db-signal-done`.
3. **Never Re-Upload Existing Flow Assets:** Before calling `flow_generate`, query `movie_memory.db` (`cli.py rag-context-pack` / `cli.py db-signals`) and `flow_assets`, and attach `first_frame`, `last_frame`, and `reference_images` using `"asset:<exact_flow_title>"` (verifying `kind === "image"` in `flow_assets` so a same-named video is never selected) rather than local file paths whenever the asset already exists in Flow.
4. **Match Flow Asset Titles to Local Filenames:** On every `flow_generate` call, pass `title` set to the **exact local filename stem** (e.g., `SCENE_02_SHOT_01_frame_0__take3` for images or `SCENE_02_SHOT_01` / `SCENE_02_SHOT_01__take2` for videos) so Flow gallery names match `assets/` and `movie_memory.db` (`provider_handle`) 1:1. If a tile in Flow has an auto-generated name, call `flow_rename` to rename it to the local filename stem before referencing it.
