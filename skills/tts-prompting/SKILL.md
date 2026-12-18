---
name: tts-prompting
description: Base TTS & Voice Design skill (model-agnostic). Defines Voice DNA (timbre, resonance, pitch F0, accent, vocal quirks), sentence-level intonation/emphasis/stability/pauses, and the mandatory 1.0x speed consistency rule across all shots (zero API calls).
---

# Base TTS & Vocal Performance Prompting Skill

Vendor-agnostic base skill for designing character Voice DNA and directing line-by-line vocal performances. Derived skills (`tts-prompting_fish-audio`, `tts-prompting_elevenlabs`, `tts-prompting_gemini-tts`, `tts-prompting_google-tts`) translate these cues into model-specific syntax; execution is handled separately by `exec_*` skills.

## 1. Master Character Voice DNA Blueprint
For every recurring speaking character, lock:
- **Handle:** `@voice_<character>_<lang>` (e.g., `@voice_lead_en`)
- **Timbre & Resonance:** Vocal weight, chest/mask placement, mic proximity (e.g., dry close-mic alto).
- **Pitch ($F_0$) & Register:** Baseline Hz range and conversational register.
- **Pacing & Accent:** Natural WPM, dialect/accent, code-switching rules, and vocal quirks.

## 2. Five Performance Levers per Line
1. **Intonation:** Falling ($\searrow$), Rising ($\nearrow$), Flat deadpan ($\to$), Fall-Rise ($\searrow\nearrow$), Circumflex ($\nearrow\searrow$).
2. **Emphasis:** Primary pivot word and secondary accents.
3. **Stability:** High (`0.8–1.0` controlled/deadpan), Moderate (`0.5–0.7` natural), Low (`0.1–0.4` emotional tremor).
4. **Tone & Register:** Sub-whisper, intimate, conversational, projected, dryly ironic.
5. **Cadence & `1.0x` Speed Lock (Mandatory):**
   - **Keep `speed` locked at `1.0`** across all shots for the same character (and never stack `atempo > 1.05` in assembly). Speeding up one shot shifts perceived vocal timbre and breaks continuity with adjacent shots.
   - If a natural `1.0x` line runs longer than the clip, request a calm end-frame hold (`tpad`) or J/L-cut overlap instead of accelerating the voice.
