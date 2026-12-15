---
name: exec-elevenlabs
description: Execution & MCP interface skill for ElevenLabs (elevenlabs MCP server via https://api.elevenlabs.io/v1/mcp, with optional REST fallback). Dispatches verbatim prompts from tts-prompting_elevenlabs and sound_designer SFX/music cues.
---

# Execution Skill — ElevenLabs MCP (`exec-elevenlabs`)

Pure tool-interface skill for executing **verbatim `tts-prompting_elevenlabs` prompts** (and optional `sound_designer` SFX/music cues) via the **`elevenlabs`** MCP server (`https://api.elevenlabs.io/v1/mcp`). Can be used alongside `exec-fish-audio` in the same project based on each character's or shot's assigned model in `SERIES_BIBLE.md` / `model_registry.json`.

## 1. Pre-Flight & Authentication
1. **MCP Connection (Default):** Uses the `elevenlabs` Streamable HTTP MCP server (`https://api.elevenlabs.io/v1/mcp`, authenticated via browser OAuth). Only the **Coordinator** dispatches generation calls.
2. **DB & Signals Pre-Flight:** Before any generation, query `<project>/movie_memory.db` (`cli.py db-signals` + `cli.py db-dependents`):
   - Never overwrite `approved` or `locked` rows unless the user explicitly requests a change or there is an active signal in `signals`.
   - Present any non-locked downstream dependents + expected credit cost to the user for approval before cascading regeneration.
   - Delete executed signals via `cli.py db-signal-done`.
3. **Optional REST Fallback:** If the MCP server is unavailable and `ELEVENLABS_API_KEY` is set in `.env` or `<project>/.env`, use `curl -sS` against `https://api.elevenlabs.io/v1/text-to-speech/<voice_id>` with header `xi-api-key: <key>` (outside sandbox if network-restricted).

## 2. Dispatch Rules by Task
- **Voice Casting, Audition Gate & Credit Approval:**
  - **Before consuming any credits** (for auditions, full dialogue synthesis, or SFX/MX), state the expected character/credit cost and obtain user approval.
  - Search existing voices with `search_voices` / `get_voice`, or synthesize bespoke Voice DNA using `design_voice` (`create_voice_from_preview`) when no library voice fits.
  - **Pause after auditions:** Present the audition takes (voice IDs, durations, and sample files) to the user and **ask the user to approve the selected voice(s)** before locking them or synthesizing the remaining `DX` cues.
  - Lock the user-approved `voice_id` into `movie_memory.db` via `cli.py db-link-media --asset-id <VOICE_ASSET_ID> --provider elevenlabs --provider-handle "<voice_id>"`.
- **Dialogue Synthesis (`text_to_speech` / `text_to_dialogue`):**
  - Pass the **verbatim** prompt text from `02_voice_director_tts_prompts.md` (never rewrite or strip cues in the Coordinator).
  - Enforce **`speed: 1.0`** and the specified `model_id` (`eleven_v4`, `eleven_v4_turbo`, `eleven_v3`, `eleven_multilingual_v2`, or `eleven_flash_v2_5`) and `voice_settings`.
  - Save outputs under `<project>/assets/audio/` (e.g., `SCENE_XX_SHOT_YY_dx[__takeN].wav` or `.mp3`, converting to `44.1kHz` / `48kHz` PCM `.wav` via `ffmpeg` before multi-stem mixing).
- **Sound Effects & Music (`sound_effects` / `compose_music`) & Cleanup (`audio_isolation`):**
  - Available when `sound_designer` routes Foley/SFX or score cues to ElevenLabs; keep SFX stems separate from `DX` for `-14` LUFS 4-stem mixing.

## 3. Post-Generation Verification & DB Registration
1. Measure actual audio duration via `ffprobe` / `ffmpeg` and verify `>= 0.6s` breathing room against the shot's visual budget.
2. **Record Actual Credits & Register Every Take Immediately After Each Generation:** Query ElevenLabs `/v1/history` (`character_count_change_to - character_count_change_from` for TTS) or account character-count delta (`10 * duration_seconds` for SFX) and register every take in `movie_memory.db` with `--credits <N>` via `cli.py db-record-audio --db <project>/movie_memory.db --shot-id <SHOT_ID> --audio-path <path> --stem-type <DX|SFX|MX> --language <lang> --provider elevenlabs --model <model_id> --provider-handle "<voice_id>" --credits <N> --prompt "<verbatim_prompt>" --status approved` (and use `cli.py db-link-media --asset-id ...` for voice assets). Mark satisfied signals done with `cli.py db-signal-done`.
