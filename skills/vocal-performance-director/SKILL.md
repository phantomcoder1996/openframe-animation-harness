---
name: vocal-performance-director
description: Direct sentence-level intonation, word-level emphasis, stability, and emotional tone for AI speech models like Gemini TTS Flash and Gemini 2.5 Pro TTS. Outputs granular performance directive prompts and syllabic timing for each dialogue line.
---

# Vocal Performance Directing Skill (Sentence-Level AI TTS)

This skill directs the exact dramatic delivery of every spoken dialogue line in a production. It generates precise vocal steering parameters—**intonation, emphasis, stability, tone, cadence, and pause timing**—optimized for advanced AI speech engines like **Gemini TTS Flash**, **Gemini 2.5 Pro TTS**, and **ElevenLabs**.

Derived from classical theatrical voice direction and multimodal TTS steering interfaces.

## 1. The Five Performance Levers of AI Speech

Modern speech models like Gemini TTS Flash respond to natural language directorial instructions and phonetic formatting. For every dialogue line, the Vocal Performance Director specifies:

### 1. Intonation (Pitch Contour)
- **Falling ($\searrow$)**: Finality, certainty, somber truth, commanded declaration.
- **Rising ($\nearrow$)**: Questioning, rising dread, anticipation, disbelief.
- **Flat ($\to$)**: Deadpan, shock, robotic suppression, psychological numbness.
- **Fall-Rise ($\searrow\nearrow$)**: Hesitation, passive warning, sarcasm, underlying reservation.
- **Circumflex ($\nearrow\searrow$)**: Sudden sharp realization, theatrical gasp.

### 2. Emphasis (Linguistic Stress)
- Identifies **Primary Accent** (the semantic pivot of the sentence) and **Secondary Accents**.
- Indicated in script text via capitalisation or asterisks (e.g., `"The *seals* are *bro-ken*."`).
- AI instructions detail *how* the word is stressed: volume spike, elongated vowel, or pitch drop.

### 3. Stability (Vocal Perturbation & Micro-Tremor)
- **High Stability (0.8–1.0)**: Controlled, broadcast-steady, resolute, cold, unwavering.
- **Moderate Stability (0.5–0.7)**: Natural everyday conversational variation, relaxed breath.
- **Low Stability (0.1–0.4)**: High emotional strain—audible tremor in vocal folds, crack on high pitch, ragged breath intake, choked sob, or adrenaline-fueled flutter.

### 4. Tone & Vocal Register
- **Projection Register**: Sub-whisper, Intimate proximity, Conversational, Raised projection, Strained shout.
- **Emotional Flavor**: Hushed dread, venomous sarcasm, triumphant relief, trembling awe, impatient fury.

### 5. Cadence, Pacing & Micro-Pauses
- **Tempo**: Relative speed multiplier ($0.7\times$ to $1.3\times$) or explicit words-per-minute target.
- **Micro-Pauses**: Notated with em-dashes `--` ($100\text{–}200\text{ms}$) or ellipses `...` ($300\text{–}600\text{ms}$).
- **Inspirations / Exhalations**: Explicit notation of `[sharp inhale]`, `[trailing exhale]`, `[swallow]`.

---

## 2. Gemini TTS Flash Directorial Prompt Architecture

Gemini TTS Flash accepts style and performance prompts alongside the spoken text. The performance director crafts a unified prompt block for each line:

```json
{
  "line_id": "LINE_001_02",
  "character": "Barnaby",
  "voice_tag": "@Barnaby_Voice",
  "spoken_text": "The seals... they are finally BROKEN.",
  "phonetic_markup": "[sharp quiet inhale] The seals... [300ms pause] they are finally BRO-ken. [slow shuddering exhale]",
  "gemini_tts_flash_directive": {
    "style_prompt": "Speak in an intimate, breathless whisper. Start with a quiet audible breath. Drop pitch on 'seals', hold a 300ms tense pause, then deliver 'finally BROKEN' with intense realization, heavily stressing the first syllable of 'BROKEN' with vocal fry before exhaling softly.",
    "intonation": "Fall-rise on 'seals', dropping into heavy falling cadence on 'broken'",
    "primary_emphasis": "BROKEN",
    "secondary_emphasis": "seals",
    "stability": 0.35,
    "tone": "Breathless awe, suppressed terror",
    "speaking_rate": 0.85,
    "pitch_shift_semitones": -1.5,
    "target_duration_seconds": 2.8
  }
}
```

---

## 3. Human-Readable Actor / TTS Cue Sheet Card

For manual testing, prompt copy-pasting, or audio engineering review:

```markdown
### DIALOGUE CUE: SHOT_001_02
- **Character**: Barnaby (Anchor: `@Barnaby_Voice`)
- **Spoken Text**: "The seals... they are finally BROKEN."
- **Tone**: Breathless awe, suppressed terror
- **Intonation**: Falling finality with pre-break hesitation
- **Emphasis**: Primary on **BROKEN**; secondary on **seals**
- **Stability**: 0.35 (Noticeable emotional breath flutter and slight vocal crack)
- **Cadence / Pacing**: 0.85x (Deliberate, hushed, with a 300ms pause after 'seals')
- **Direct Gemini TTS Flash Prompt**:
  > "Deliver in an urgent, intimate whisper matching @Barnaby_Voice. Inhale sharply before speaking. Keep tone hushed and secretive. Emphasize the word 'BROKEN' with downward pitch and slight vocal break, trailing into an exhale. Stability: 0.35. Rate: 0.85x."
```

---

## 4. Google Flow MCP Narration & Word Timing (`flow_narrate` & `flow_transcribe`)

When generating free narration or measuring exact timing through the `flow` MCP server:
- **`flow_narrate`**: Generates free narration audio of any length using `kokoro` (local, 28 voices + `speed`) or `gemini` (Google AI Studio TTS with a `style` performance note, falling back to Kokoro if the daily limit is reached).
- **`flow_transcribe`**: Runs local `whisper.cpp` (0 credits) on any audio or video file to return word-level start/end timestamps—use these exact timestamps for $\le 10\text{s}$ micro-shot budgeting and `flow_assemble` `voice_lines` / `trims`.
