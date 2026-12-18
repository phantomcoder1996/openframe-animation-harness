---
name: tts-prompting_google-tts
description: Derived TTS prompting rules for Google Gemini TTS Flash and Kokoro (via flow_narrate). Extends tts-prompting with style performance prompts and local English draft rules (zero API calls).
---

# TTS Prompting — Google Gemini TTS Flash & Kokoro

Extends base **`tts-prompting`** for Google Gemini TTS Flash and Kokoro. Execution (`flow_narrate`, `flow_voices`, `flow_transcribe`) is handled separately by **`exec-google-flow`**.

*(For Google's direct Gemini TTS API — `gemini-3.8-flash-tts` / `gemini-3.8-flash-lite-tts` with `speechMetadata.style`, `<expression>` tags, Voice Design, and USD billing — use **`tts-prompting_gemini-tts`** + **`exec-google-tts`** instead.)*

## Model-Specific Prompting Rules
1. **Gemini TTS Flash (`engine: "gemini"`):**
   - Provide clean verbatim spoken text (no Fish Audio `[bracket]` tags) plus a concise natural-language **`style` performance note** covering tone, pacing, micro-pauses (`350ms` after sentence), and punchline inflection.
2. **Kokoro (`engine: "kokoro"`):**
   - Use for fast, free local English timing drafts (`28` English voices) when testing line lengths before final neural synthesis—never ship Kokoro if the director selected Fish Audio or human V.O.
3. **Timing Verification:**
   - Target `>= 0.6s` breathing room inside the shot's visual budget and keep `speed: 1.0` across all shots.
