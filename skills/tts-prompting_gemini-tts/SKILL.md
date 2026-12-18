---
name: tts-prompting_gemini-tts
description: Derived TTS prompting rules for Google Gemini TTS API (gemini-3.8-flash-tts, gemini-3.8-flash-lite-tts). Extends tts-prompting with turn-level speechMetadata.style, angle-bracket inline expressions, multi-speaker direction, and Voice Design blueprints (zero API calls).
---

# TTS Prompting — Google Gemini TTS API (`gemini-3.8-flash-tts` / `gemini-3.8-flash-lite-tts`)

Extends base **`tts-prompting`** for Google's direct Gemini TTS API (`provider: "google_tts"`). Execution (REST `v1beta` / `google-genai` SDK, Voice Design creation, and mandatory USD approval gates) is handled separately by **`exec-google-tts`**. Can be used alongside Fish Audio, ElevenLabs, or Flow TTS on a per-character or per-shot basis when allowlisted in `SERIES_BIBLE.md`.

*(For Google Flow `flow_narrate` or local Kokoro drafts, use `tts-prompting_google-tts` + `exec-google-flow` instead.)*

## 1. Model Selection
- **`gemini-3.8-flash-tts`:** Flagship studio-grade creative TTS. Best for nuanced emotional acting, fine-grained style steering (`speechMetadata.style`), inline vocal cues, long-form multi-turn stability, multi-speaker dialogue, and Voice Design.
- **`gemini-3.8-flash-lite-tts`:** Faster, lower-cost workhorse for high-volume narration, drafts, dubbing, and rapid timing iterations.

## 2. Voice Selection & Voice Design Blueprints
1. **Prebuilt & Extended Voices:**
   - Supports Google's 30 core prebuilt voices (e.g., `Zephyr` bright/cheerful female, `Puck` upbeat/energetic male, `Charon` calm/informative male, `Kore` firm/confident female, `Algieba`, `Callirrhoe`, etc.) plus the Extended Voice Library.
2. **Voice Design (Custom Voice from Description):**
   - When no prebuilt voice fits a character's Voice DNA, author a concise, positive natural-language description in `02_voice_director_tts_prompts.md` for `exec-google-tts` (`POST /v1beta/voices`, `type: "prompted"`):
     - Specify **age, gender/register, accent/dialect, pitch/timbre, baseline pacing, and default mood/texture** (e.g., `"A warm, mature British male voice with a calm, reassuring timbre, low-mid resonance, and measured conversational pace."`).
     - Specify `display_name` (e.g., character name) and `language_code` (BCP-47, e.g., `en-US`, `en-GB`, `ar-EG`).
     - **Keep Voice Design neutral of single-line emotions** (don't bake "screaming in panic" into the base voice); save per-line emotions for `speechMetadata.style` so the voice stays reusable across scenes.

## 3. Model-Specific Prompting Rules
1. **Strict Separation of Style vs. Transcript:**
   - **Transcript (`text`):** Gemini 3.8 treats `text` strictly as a **verbatim spoken transcript**. Do **not** embed prose stage directions or square-bracket tags (`[sighs]`, `[whispers]`) inside `text`—use angle-bracket tags for momentary vocalizations and `speechMetadata.style` for sustained delivery.
   - **Turn-Level Style (`speechMetadata.style`):** Put sustained performance qualities, emotion, pacing, and register that apply to the whole turn/part here (e.g., `"warm, conversational"`, `"whispered, nervous"`, `"dryly sarcastic, deadpan"`, `"out of breath, urgent"`).
   - **Mid-Line Style Shifts:** Split a line into multiple `parts` inside `contents[0].parts`, each with its own `speechMetadata.style`, to pivot tone cleanly inside one shot.
2. **Inline Vocal Expressions & Pauses (Angle Brackets `< >` ONLY):**
   - Insert point-in-time non-verbal cues directly in `text` using angle brackets (sparingly, for realism):
     - **Pauses:** `<short pause>`, `<long pause>`
     - **Laughter & reactions:** `<laugh>`, `<laughter>`, `<chuckle>`, `<chuckles>`, `<giggle>`, `<snicker>`, `<gasp>`
     - **Breaths & bursts:** `<sigh>`, `<breath>`, `<heavy breath>`, `<exhales>`, `<pant>`, `<yawn>`, `<cough>`, `<phew>`, `<pff>`
   - **Never use `[square brackets]`** (legacy Gemini 3.1 / ElevenLabs / Fish syntax)—angle brackets `< >` are required for Gemini 3.8.
3. **Multi-Speaker Dialogue:**
   - When rendering two-speaker ping-pong beats in a single call, map each speaker label (`Speaker1`, `Speaker2`, or character names) to a voice in `multiSpeakerVoiceConfig.speakerVoiceConfigs` and set `speechMetadata.speaker` + `speechMetadata.style` on each turn's part.
4. **5-Lever Mapping & `1.0x` Speed Lock:**
   - Keep natural **`1.0x` pacing** across all shots (never speed up a line to cram a clip; request a trim from `screenwriter` or an end-frame hold / J-L cut from `cinematographer` and `sound_designer`).
   - Encode Intonation/Tone/Register in `speechMetadata.style`; encode Emphasis via natural punctuation (`...`, `--`, italics/capitalization only when clearly needed); target **`>= 0.6s` breathing room** inside the shot's visual budget.
5. **Non-English & Code-Switching (e.g., Arabic Tashkeel):**
   - Add phonetic diacritics (**tashkeel**) on ambiguous Arabic words and set the appropriate dialect/accent in the Voice Design prompt or `speechMetadata.style`, leaving embedded English loanwords/tech terms (`AI`, `Login`, `PR`) un-diacriticized.

## 4. Required Cue-Sheet Block Format (`02_voice_director_tts_prompts.md`)
For each shot/cue routed to `google_tts`, record:
```yaml
shot_id: SCENE_01_SHOT_01
provider: google_tts
model: gemini-3.8-flash-tts   # or gemini-3.8-flash-lite-tts
voice: Kore                   # prebuilt voice name or locked voice_id (e.g. voice_abc123...)
language: en
parts:
  - text: "Wait... <short pause> did you hear that? <gasp> Someone's at the door."
    style: "whispered, nervous, hushed close-mic"
```
