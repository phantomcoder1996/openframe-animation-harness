---
name: exec-google-tts
description: Execution & REST/SDK interface skill for Google Gemini TTS API (gemini-3.8-flash-tts, gemini-3.8-flash-lite-tts) including Voice Design, turn-level style, and inline expressions. Bills in USD—always requires explicit user approval with estimated dollar cost before every generation and logs actual cost_usd to movie_memory.db.
---

# Execution Skill — Google Gemini TTS API (`exec-google-tts`)

Pure API-interface skill for executing **verbatim `tts-prompting_gemini-tts` prompts** and **Voice Design** (creating custom voices from natural-language descriptions) via Google's Gemini TTS API (`provider: "google_tts"`).

> [!IMPORTANT]
> **Endpoint Note:** Unlike legacy Cloud Text-to-Speech models on `texttospeech.googleapis.com`, the **Gemini 3.8 TTS** family (`gemini-3.8-flash-tts`, `gemini-3.8-flash-lite-tts`) is served on the **Gemini platform API (`v1beta`)** (`https://generativelanguage.googleapis.com/v1beta`) and **Vertex AI (`v1beta1`)** (`https://aiplatform.googleapis.com/v1beta1`).

---

## 1. Official API Pricing (USD) & Cost Estimation

Gemini TTS models are billed in **US Dollars (USD)** by **input text tokens** and **output audio tokens** (NOT characters and NOT integer credits).

| Model | Window | Input Text (per 1M tokens) | Output Audio (per 1M tokens) | Approx. Output Cost (at ~25 tok/s) |
| :--- | :--- | :---: | :---: | :---: |
| **`gemini-3.8-flash-tts`** | Through **2026-12-31** (intro) | `$0.50` | `$9.00` | `~$0.000225/sec` (`~$0.0135/min`, `~$0.81/hr`) |
| **`gemini-3.8-flash-tts`** | From **2027-01-01** (standard) | `$1.00` | `$18.00` | `~$0.000450/sec` (`~$0.0270/min`, `~$1.62/hr`) |
| **`gemini-3.8-flash-lite-tts`** | Through **2026-12-31** (intro) | `$0.50` | `$6.00` | `~$0.000150/sec` (`~$0.0090/min`, `~$0.54/hr`) |
| **`gemini-3.8-flash-lite-tts`** | From **2027-01-01** (standard) | `$1.00` | `$12.00` | `~$0.000300/sec` (`~$0.0180/min`, `~$1.08/hr`) |

*Reference only (older variants): `gemini-2.5-flash-tts` (`$0.50` in / `$10.00` out per 1M), `gemini-2.5-pro-tts` (`$1.00` in / `$20.00` out per 1M). Verify against Google's official pricing documentation if rates are updated.*

**Formula (USD):**
```text
cost_usd = (input_tokens * input_rate_per_1m + output_audio_tokens * output_rate_per_1m) / 1_000_000
```
- **Pre-call estimate heuristics:**
  - `input_tokens ≈ ceil(len(text + style) / 4)` (or exact `countTokens` if desired).
  - `output_audio_tokens ≈ estimated_duration_sec * 25` (average speech: `~2.5 words/sec`, so `estimated_duration_sec ≈ max(2, word_count / 2.5)` + pauses).
  - For **Voice Design** (`POST /v1beta/voices`), estimate ~5–10s of preview audio (`125–250` output tokens) + prompt tokens (plus note any separate preview fee if Google adds one).

---

## 2. Mandatory Pre-Generation Approval Gate (ALWAYS ASK FIRST)

Because this API charges **real USD** on a paid billing account:
1. **NEVER** execute any billable call (Voice Design creation, audition, single shot, batch, retry, or pickup) without **explicit user approval first**.
2. Before asking, check the **current date** to select the active pricing window (`<= 2026-12-31` intro vs `>= 2027-01-01` standard) and present:
   - Operation type (Voice Design / audition / `DX` synthesis) & model (`gemini-3.8-flash-tts` or `gemini-3.8-flash-lite-tts`)
   - Number of calls & target shot IDs / character voice names
   - Estimated input text tokens, estimated audio duration (sec) & output tokens (`~25 tok/s`)
   - **Estimated cost in USD** (per call and batch total, formatted to 4–6 decimals, e.g., `~$0.0014 USD`)
3. Wait for the user's explicit confirmation (e.g., "yes" / "approve") before sending the request. If a retake/regen is later needed, **ask again** with the new USD estimate.

---

## 3. Pre-Flight, Authentication & Environment

1. **API Key (Default — Gemini API `v1beta`):**
   - Read `GEMINI_API_KEY` from `.env` or `<project>/.env` (never print or commit the key).
   - **Vertex AI Alternative (`v1beta1`):** Use `GOOGLE_CLOUD_PROJECT` + `gcloud auth print-access-token` (`Authorization: Bearer <token>`) against `https://aiplatform.googleapis.com/v1beta1/projects/${GOOGLE_CLOUD_PROJECT}/locations/global/...`.
2. **macOS Python SSL Note:** System Python `urllib` can fail SSL verification on macOS; prefer `curl -sS` (outside sandbox if network-restricted) or `google-genai` SDK.
3. **DB & Signals Pre-Flight:** Before any generation, run:
   - `cli.py db-signals --db <project>/movie_memory.db`
   - `cli.py db-dependents --db <project>/movie_memory.db --table <TABLE> --id <ID>`
   - Never overwrite `approved` or `locked` rows unless the user explicitly asks or there is an active signal in `signals`.
   - Present any non-locked downstream dependents + estimated USD cost for approval before cascading regeneration.

---

## 4. Dispatch Rules & Endpoints

### A. Voice Design — Create a Custom Voice from Description
- **Pause & get USD approval first.**
- **REST (`curl`):**
```bash
curl -sS -X POST "https://generativelanguage.googleapis.com/v1beta/voices" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "store": true,
    "voice": {
      "model": "gemini-3.8-flash-tts",
      "type": "prompted",
      "display_name": "<Character Name>",
      "language_code": "en-US",
      "prompted": {
        "input": "<verbatim Voice DNA description from 02_voice_director_tts_prompts.md>"
      }
    }
  }'
```
*(Vertex AI path: `POST https://aiplatform.googleapis.com/v1beta1/projects/${GOOGLE_CLOUD_PROJECT}/locations/global/voices` with `"type": "VOICE_TYPE_PROMPTED"`.)*
- Save the decoded base64 `sample_audio` (if returned) to `<project>/assets/audio/auditions/<voice_name>_preview.wav`.
- **Audition Gate:** Present the returned `id` (e.g., `voice_abc123...`) and preview file to the user and **ask for approval** before locking or synthesizing dialogue.
- **Lock Approved Voice in DB:**
```bash
python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py db-link-media \
  --db <project>/movie_memory.db \
  --asset-id <VOICE_ASSET_ID> \
  --media-uri assets/audio/auditions/<voice_name>_preview.wav \
  --provider google_tts \
  --model gemini-3.8-flash-tts \
  --provider-handle "<voice_id>" \
  --credits 0 \
  --cost-usd <actual_usd> \
  --prompt "<verbatim Voice DNA description>"
```

### B. Synthesize Speech (Single-Speaker or Multi-Speaker)
- **Pause & get USD approval first.**
- Pass the **verbatim** `text` and `speechMetadata.style` (and `speaker` for multi-speaker) from `02_voice_director_tts_prompts.md`—never rewrite prompts in the Coordinator.
- **REST (`curl`) — Single Speaker:**
```bash
curl -sS -X POST "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "contents": [{
      "role": "user",
      "parts": [{
        "text": "Wait... <short pause> did you hear that? <gasp> Someone'\''s at the door.",
        "speechMetadata": {
          "style": "whispered, nervous"
        }
      }]
    }],
    "generationConfig": {
      "responseModalities": ["AUDIO"],
      "responseMimeType": "audio/wav",
      "speechConfig": {
        "voiceConfig": {
          "voice": "<prebuilt_name_or_voice_id>"
        }
      }
    }
  }'
```
*(For multi-speaker, replace `voiceConfig` with `multiSpeakerVoiceConfig.speakerVoiceConfigs` mapping each `speaker` label to its `voiceConfig`, and include `"speaker"` inside each part's `speechMetadata`.)*
- Extract `candidates[0].content.parts[0].inlineData.data` (base64) to `<project>/assets/audio/dialogue/<SHOT_ID>_dx[__takeN].wav`. If raw PCM or another sample rate is returned, convert to `44.1kHz` / `48kHz` 16-bit PCM `.wav` via `ffmpeg` before multi-stem mixing.
- **Python SDK Alternative (`google-genai`):** Initialize `genai.Client(http_options={"api_version": "v1beta"})`, call `client.voices.create(...)` for Voice Design and `client.models.generate_content(model="gemini-3.8-flash-tts", ...)` for synthesis.

---

## 5. Post-Generation Verification & Immediate USD Logging

1. **Measure Duration:** Check actual duration via `ffprobe` / `ffmpeg` and verify `>= 0.6s` breathing room inside the shot's visual budget.
2. **Compute Actual USD Cost:**
   - Read `usageMetadata` from the JSON response (`promptTokenCount` for input text tokens; `candidatesTokenCount` or audio modality count for output audio tokens).
   - Calculate `cost_usd = round((input_tokens * input_rate + output_tokens * output_rate) / 1_000_000, 6)` using the active pricing window.
   - If `usageMetadata` is absent, compute from `ceil(len(text + style) / 4)` and `round(duration_sec * 25)` and record `"cost_estimated": true` in `--metadata-json`.
   - Always pass **`--credits 0`** for `google_tts` so dollar-billed calls never mix into integer credit totals.
3. **Register Immediately in `movie_memory.db` (Before Next Call):**
```bash
python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py db-record-audio \
  --db <project>/movie_memory.db \
  --shot-id <SHOT_ID> \
  --audio-path assets/audio/dialogue/<SHOT_ID>_dx.wav \
  --stem-type DX \
  --language <lang> \
  --provider google_tts \
  --model <model> \
  --provider-handle "<prebuilt_name_or_voice_id>" \
  --credits 0 \
  --cost-usd <actual_usd> \
  --metadata-json '{"prompt_tokens": 0, "output_audio_tokens": 0, "duration_sec": 0.0, "pricing_window": "intro_2026"}' \
  --prompt "<verbatim_prompt>" \
  --status approved
```
4. **Clear Signal & Report Spend:** Delete satisfied signals with `cli.py db-signal-done --db <project>/movie_memory.db --id <SIGNAL_ID>`. Report the **actual USD spent** (and token counts) alongside the saved file path and measured duration.
