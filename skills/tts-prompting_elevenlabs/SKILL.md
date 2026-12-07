---
name: tts-prompting_elevenlabs
description: Derived TTS prompting rules for ElevenLabs (eleven_v4, eleven_v4_turbo, eleven_v3, eleven_multilingual_v2, eleven_flash_v2_5). Extends tts-prompting with model-specific audio tags, voice_settings mapping, IPA/diacritics guidelines, and 1.0x speed lock (zero API calls).
---

# TTS Prompting — ElevenLabs (`eleven_v4` / `eleven_v3` / `eleven_multilingual_v2`)

Extends base **`tts-prompting`** for ElevenLabs models. Execution via the `elevenlabs` MCP server (or REST fallback) is handled separately by **`exec-elevenlabs`**. Can be used alongside Fish Audio (`tts-prompting_fish-audio`) on a per-character or per-shot basis when both are allowlisted in `SERIES_BIBLE.md`.

## 1. Model Selection
- **`eleven_v4` (`elevenlabs-v4`):** Flagship context-aware model (90+ languages); best for emotionally rich, nuanced character intent, inline `[audio tags]`, high-fidelity voice cloning, and IPA pronunciation control.
- **`eleven_v4_turbo` (`elevenlabs-v4-turbo`):** Low-latency (~100ms) v4 variant for rapid timing iterations and drafts.
- **`eleven_v3` (`elevenlabs-v3`):** Expressive dialogue & multi-speaker (`text_to_dialogue`) with inline `[audio tags]`.
- **`eleven_multilingual_v2` (`elevenlabs-multilingual-v2`):** Stable multilingual delivery without tag drift.
- **`eleven_flash_v2_5` (`elevenlabs-flash-v2.5`):** Fast, low-cost timing drafts and background chatter.

## 2. Model-Specific Prompting Rules
1. **Inline Audio Tags (`eleven_v4` & `eleven_v3` ONLY):**
   - Place subtle `[tag]` cues before or inside clauses: `[whispers]`, `[sighs]`, `[sarcastic]`, `[dryly]`, `[laughs]`, `[tired]`.
   - **Never** use `[bracket]` tags with `eleven_multilingual_v2` or `eleven_flash_v2_5`—those models will speak the bracketed words aloud. Use punctuation (`...`, `--`) instead.
2. **Pauses & Cadence:**
   - Prefer natural ellipses (`...`) or em-dashes (`--`) for `200–350ms` breaths. For explicit longer silences in `v2`, use `<break time="0.5s" />` sparingly (`<= 1.0s` to avoid prosody drift).
3. **5-Lever Mapping to `voice_settings`:**
   - **Speed:** Locked at **`1.0`** across all shots for the same character (never vary `speed` per shot).
   - **Stability:** `0.75–0.90` for deadpan/controlled (`eleven_v3`: `1.0` Robust / `0.5` Natural / `0.0` Creative); `0.40–0.65` for natural conversational; `0.20–0.35` for emotional tremor.
   - **Similarity Boost:** `0.75–0.85` to preserve locked Voice DNA without artifacting.
   - **Style (`v2`):** `0.0–0.25` (keep low for long-horizon consistency across scenes).
   - **Speaker Boost:** `true` for dry close-mic dialogue.
4. **Non-English & Code-Switching (e.g., Arabic Tashkeel):**
   - Add phonetic diacritics (such as **tashkeel** on ambiguous Arabic words) or IPA tags where supported so vowels and colloquial elisions read cleanly, while leaving embedded English loanwords/tech terms (`AI`, `Login`, `PR`) un-diacriticized.
