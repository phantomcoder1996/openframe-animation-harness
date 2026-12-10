---
name: exec-fish-audio
description: Execution & REST/WebSocket interface skill for Fish Audio (POST /v1/tts, GET /model). Dispatches verbatim prompts from tts-prompting_fish-audio using mandatory model s2.1-pro-free.
---

# Execution Skill — Fish Audio API (`exec-fish-audio`)

Pure API-interface skill for executing **verbatim `tts-prompting_fish-audio` prompts** via Fish Audio (`https://api.fish.audio`).

## 1. Authentication & Environment
- Read `FISH_API_KEY` (or `FISH_AUDIO_API_KEY`) from `.env` or `<project>/.env`.
- **macOS Python SSL Note:** System Python `urllib` can fail SSL cert verification on macOS; execute HTTP calls via `curl -sS` (outside sandbox if network-restricted).

## 2. Endpoints & Mandatory Headers
- **Search Voices:** `GET https://api.fish.audio/model?language=<en|ar>&page_size=50&sort_by=task_count` (`Authorization: Bearer <key>`). Filter `tags` in Python (`"female" in tags`) for clean results.
- **Synthesize Speech:** `POST https://api.fish.audio/v1/tts`
  - Headers: `Authorization: Bearer <key>`, `Content-Type: application/json`, **`model: s2.1-pro-free`** (mandatory free tier).
  - Body: `{"text": "<verbatim>", "reference_id": "<voice_id>", "format": "wav", "sample_rate": 44100, "temperature": 0.65, "top_p": 0.7, "repetition_penalty": 1.2, "prosody": {"speed": 1.0, "normalize_loudness": true}}`.

## 3. Duration Measurement & DB Registration
- Fish Audio's streamed `.wav` header can write `0xFFFFFFFF` in the RIFF chunk size; measure actual PCM duration as `(file_size_bytes - 44) / (44100 * 2)` (for `44.1kHz` 16-bit mono) or via `ffmpeg`.
- Before synthesizing, query `<project>/movie_memory.db` (`cli.py db-signals` + `cli.py rag-context-pack`) for pending pickup signals and locked voice `provider_handle` values.
- Register every QA-verified take in `movie_memory.db` via `cli.py db-record-audio --db <project>/movie_memory.db --shot-id <SHOT_ID> --audio-path <path> --stem-type DX --language <lang> --provider fish_audio --model s2.1-pro-free --provider-handle "<voice_id>" --prompt "<verbatim_prompt>" --status approved`, and clear any satisfied signal with `cli.py db-signal-done`.
