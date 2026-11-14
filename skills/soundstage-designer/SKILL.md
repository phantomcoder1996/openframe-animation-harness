---
name: soundstage-designer
description: Architect 4-stem acoustic soundstages (Dialogue DX, Ambience Bed AMB, Foley/SFX, Score MX), frame-accurate audio cue sheets, inline video sound tags, and J-cut/L-cut split audio transitions. Bridges generative visual boundaries with auditory continuity.
---

# Soundstage Architecture & Acoustic Staging Skill

This skill designs multi-stem acoustic landscapes for generative animation. In AI filmmaking, audio is not a decorative post-pass—consistent ambient beds, frame-accurate foley, and acoustic split edits (J-cuts and L-cuts) bridge visual discrepancies between generative takes and create temporal continuity.


## 1. The 4-Stem Soundstage Architecture

Every scene requires four balanced acoustic stems:

```
[Master Scene Acoustic Output]
├── 1. Dialogue Stem (DX)   ──> Centered, dry vocal tracks; convolution room reverb matching set acoustics.
├── 2. Ambience Bed (AMB)   ──> Continuous unbroken environmental room tone running across visual cuts.
├── 3. Foley & SFX (SFX)    ──> Tactile, frame-accurate kinetic effects synchronized to physical movement.
└── 4. Musical Score (MX)   ──> Emotional motifs; dynamically ducked by 3-4 dB during dialogue frequencies.
```

### A. Dialogue Stem (DX)
- Character vocal performances should specify delivery parameters: tone, pace, pitch, emotional register, and room convolution reverb.
- In Gemini Omni Flash, dialogue stems (.wav, 24-bit, 48kHz) can be conditioned directly into video generation for neural lip-synchronization.

### B. Ambience Bed (AMB) — The Continuity Bridge
- Holding a continuous background soundscape (e.g. distant mountain wind whistling through cracked window panes, subtle clock ticking) across visual cuts tricks the human auditory cortex into perceiving separate AI generations as one unbroken physical event.

### C. Foley & Hard Sound Effects (SFX)
- Tactile material interactions: heavy brass cogs clicking, leather gloves gripping wood, parchment rustling, iron stove latch dropping into place.

### D. Musical Score (MX)
- Specifying instrumentation, tempo (BPM), mood, and dynamic hit points (e.g. "sudden dead silence on key beat -> dramatic swell on reveal").

## 2. J-Cut & L-Cut Split Audio Transitions

- **J-Cut (Audio leads video by 12–24 frames)**: The sound effect or dialogue line of Shot $N+1$ begins playing while Shot $N$ is still on screen. Softens visual jump cuts.
- **L-Cut (Video leads audio by 12–24 frames)**: The dialogue or trailing reverb from Shot $N$ continues playing over the opening frames of Shot $N+1$. Ideal for reaction shots.

## 3. Audio Manifest Schema Example

```json
{
  "audio_package": {
    "scene_id": "SCENE_001",
    "master_tempo_bpm": 72,
    "score_mood": "Curious, mysterious, building to tense revelation",
    "stems": {
      "ambience_bed": {
        "cue": "AMB_LAB_WIND_TICK_LOOP",
        "description": "Continuous cold coastal wind howling softly outside stone walls with rhythmic mechanical clock ticks."
      },
      "foley_cues": [
        { "shot_id": "SHOT_001_01", "timecode": "00:02", "cue": "Steam hiss from copper pipe vent" },
        { "shot_id": "SHOT_001_02", "timecode": "00:04", "cue": "Sharp metallic ratchet clicks from brass gear rotation" }
      ],
      "dialogue_tracks": [
        {
          "shot_id": "SHOT_001_02",
          "character": "Barnaby",
          "line": "The celestial alignment has finally stabilized.",
          "delivery": "Urgent, hushed whisper with audible intake of breath",
          "room_reverb": "Large vaulted stone chamber with short decay"
        }
      ]
    }
  }
}
```

---

## 4. Google Flow MCP Assembly, Mixing & Captions (`flow_assemble`, `flow_transcribe`, `flow_captions`)

When assembling the final audio/video mix locally through the `flow` MCP server (0 credits, local FFmpeg + whisper.cpp):
- **`flow_assemble`**: Joins rendered shot clips into a single MP4, layers `music` and `voiceover` (or line-by-line `voice_lines` placed at exact timestamps), ducks/controls the clips' own sound separately from narration, and applies `trims` windows (`{from, to}`) to execute clean J-cuts/L-cuts and trim dead air.
- **`flow_transcribe`**: Extracts word-level start/end times to align `voice_lines`, `trims`, and captions accurately.
- **`flow_captions`**: Burns styled spoken-word captions into wide or vertical MP4s (and saves an `.srt` file) locally at 0 credits.
