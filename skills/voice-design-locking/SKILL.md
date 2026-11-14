---
name: voice-design-locking
description: Design and lock permanent character vocal profiles, acoustic timbre, vocal age, accent, pitch baseline, resonance, and breathiness for AI voice design engines (Gemini TTS, ElevenLabs Voice Design, SeedAudio). Generates master character voice prompt cards and Google Flow voice reference tags.
---

# Voice Design & Vocal Locking Skill

This skill creates deterministic, reproducible vocal identity specifications ("Voice DNA") for recurring characters. Just as visual model sheets lock facial topography, Character Voice Profiles lock acoustic timbre, preventing character vocal drift across multi-episode productions.


## 1. Character Vocal DNA Framework

Describing a voice requires objective acoustic benchmarks rather than subjective adjectives. Every recurring character must have an immutable **Voice Specification Card**:

1. **Acoustic Timbre & Texture**:
   - Texture: Breathy, resonant, raspy, warm, gravelly, velvety, metallic, adenoidal.
   - Resonance: Chest resonance (deep/grounded), head resonance (light/airy), or nasal placement.
2. **Pitch Baseline & Vocal Range**:
   - Fundamental frequency ($F_0$): Bass, Baritone, Tenor, Contralto, Mezzo-Soprano, Soprano.
   - Dynamic range: Monotone/deliberate, moderate melodic inflection, or highly dynamic cartoon range.
3. **Pace & Rhythm**:
   - Base speaking tempo: Words per minute (WPM) or conversational rhythm (clipped, drawling, staccato, measured, breathless).
4. **Accent, Dialect & Articulation**:
   - Regional/socio-cultural accent (e.g., Received Pronunciation British, Mid-Atlantic, North London working-class).
   - Enunciation precision: Crisp hyper-articulated consonants, lazy elision, soft sibilants.
5. **Vocal Age & Biological Texture**:
   - Perceived age bracket (e.g. "early 30s weathered by sea air").
   - Physical modifiers: Dry throat, vocal fry, smokers' rasp, youthful clarity.

## 2. Google Flow `@tag` Convention for Voice Assets

- Voice reference anchor: `@CharacterName_Voice` (e.g., `@Barnaby_Voice`, `@Layan_Voice`).
- In Gemini Omni Flash and Veo prompt audio directives, line performance binds to this anchor:
  ```
  Ensure dialogue vocal timbre matches @Barnaby_Voice exactly; keep chest resonance and raspy breathiness consistent.
  ```

## 3. Master Character Voice Design Prompt Template

This prompt is formatted for direct input into **Gemini TTS Voice Design / ElevenLabs Voice Design / SeedAudio**:

```markdown
### MASTER VOICE PROFILE: [CHARACTER_ID] - [CHARACTER NAME]
- **Google Flow Audio Tag**: @[CharacterName]_Voice
- **Gender & Perceived Vocal Age**: [e.g. Male, Early 30s]
- **Archetype**: [e.g. Obsessive scholar-horologist, intellectual introvert]

#### Acoustic Blueprint:
- **Timbre**: [e.g. Warm baritone with subtle vocal cord friction and natural breathiness on plosives]
- **Resonance**: [e.g. Predominantly chest resonance with occasional nasal lift on stressed syllables]
- **Pitch**: [e.g. Low-to-mid baritone; drops sharply at sentence ends]
- **Pacing**: [e.g. Fast, uneven bursts of speech followed by abrupt reflective pauses; ~130 WPM]
- **Accent & Articulation**: [e.g. Modern Estuary English with subtle North-Devon softening; sharp dental consonants ('t', 'd'), slightly aspirated 'k' and 'p']
- **Vocal Signature Quirk**: [e.g. Audible intake of breath through nostrils before initiating long sentences; voice cracks slightly when agitated]

#### AI Voice Generation Synthesis Prompt:
"A distinct male voice in his early 30s, speaking with an educated British accent. The timbre is an intimate, warm baritone with dry acoustic presence and noticeable breathiness. Pacing is thoughtful yet intense, featuring rapid bursts of analytical speech separated by contemplative micro-pauses. The voice carries natural chest resonance, crisp dental enunciation, and a quiet, conspiratorial intensity. Zero studio reverb, dry microphone proximity."

#### Baseline Reference Line:
"The celestial gears have settled into place. If my calculations are even a fraction of a degree off, the entire sea wall will give way before twilight."
```

---

## 4. Google Flow MCP Voice Discovery (`flow_voices` & `flow_character`)

When using the `flow` MCP server:
- Call `flow_voices` to list available local **Kokoro** voices (28 English voices, free, offline) and **Google AI Studio** voices, and to check whether the Kokoro model or Google key is configured.
- When registering a cast member via `flow_character`, Flow also binds a stock voice to that character alongside their visual portrait.
