---
name: tts-prompting_fish-audio
description: Derived TTS prompting rules for Fish Audio (s2.1-pro-free). Extends tts-prompting with inline emotion tags, natural punctuation pacing, and non-English / diacritic guidelines (zero API calls).
---

# TTS Prompting — Fish Audio (`s2.1-pro-free`)

Extends base **`tts-prompting`** for Fish Audio (`model: s2.1-pro-free`). Execution (`POST /v1/tts`, `GET /model`) is handled separately by **`exec-fish-audio`**.

## Model-Specific Prompting Rules
1. **Mandatory Model:** Always target **`s2.1-pro-free`** (never `s2.1-pro` or deprecated `s1`).
2. **Subtle Inline Emotion Tags:**
   - Place subtle `[tag]` cues at the start of a line or clause: `[calm, deadpan]`, `[dryly]`, `[calm, unbothered]`, `[whispering]`, `[sighs]`.
   - Avoid explicit `[pause]` tags when timing is tight—they can add ~1.0–1.5s of silence; prefer natural ellipses (`...`) or em-dashes (`--`) for crisp `200–350ms` breaths.
3. **Speed & Expressiveness Defaults:**
   - `prosody.speed: 1.0` (locked across all shots!), `prosody.normalize_loudness: true`.
   - `temperature: 0.65`, `top_p: 0.7`, `repetition_penalty: 1.2`, `format: "wav"`, `sample_rate: 44100`.
4. **Non-English & Code-Switching (e.g., Arabic Tashkeel):**
   - For non-English dialogue that relies on phonetic diacritics (such as Arabic), include full **tashkeel** (diacritics) on ambiguous words so `s2.1-pro-free` pronounces vowels and colloquial elisions accurately, while keeping embedded English loanwords/tech terms (`AI`, `Login`, `PR`) clean.
