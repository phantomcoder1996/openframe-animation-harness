---
name: co-director-creative-strategy
description: Formulate and dispatch top-down directorial grammar for each scene based on Co-Director factored creative axes. Determines narrative point-of-view (First-Person VO, Third-Person Omniscient, Pure Diegetic), dramatic strategy, and aesthetic archetypes, generating synchronized technical directives for all downstream production agents.
---

# Co-Director Creative Strategy & Directorial POV Skill

This skill acts as the creative brain of the multi-agent studio, derived directly from the **Co-Director agentic storytelling architecture** . 

Before individual agents write prompts or design assets, the Co-Director selects a unified **Creative Direction Tuple** and translates it into synchronized technical directives for the Showrunner, Art Director, Cinematographer, Voice Director, and Sound Designer.

```mermaid
flowchart TD
    CoDirector[Co-Director Creative Engine] --> Strategy[1. Creative Strategy]
    CoDirector --> Mode[2. Narrative Mode & POV]
    CoDirector --> Aesthetic[3. Aesthetic Archetype]

    Strategy & Mode & Aesthetic --> Directives[Agent Directives Synthesis]
    Directives --> ShowrunnerDir[Directive -> Showrunner]
    Directives --> ArtDir[Directive -> Art Director]
    Directives --> CinemaDir[Directive -> Cinematographer]
    Directives --> VoiceDir[Directive -> Voice Director]
    Directives --> SoundDir[Directive -> Sound Designer]
```

---

## 1. The Factored Creative Action Space

The directorial strategy is factored across three independent axes:

### Axis 1: Narrative Mode & Point-of-View (POV)
Governs how the story is perceived, narrator presence, and camera intimacy:

| Narrative Mode | Linguistic & POV Stance | Camera & Acoustic Behavior |
| :--- | :--- | :--- |
| **`first_person_reflective`** | **First-Person ("I / My")**<br>Intimate character voiceover recounting thoughts, doubts, or memories. | Subjective camera (over-the-shoulder, eye-level, intimate close-ups). Voiceover dry and close to mic with room tone ducked. |
| **`third_person_dramatic`** | **Third-Person Omniscient ("He / She / They")**<br>Classical cinematic narrator or unseen chronicler providing mythic context. | Epic scale, crane shots, wide spatial establishing plates. Voiceover projected with subtle cathedral/hall convolution reverb. |
| **`pure_diegetic_observational`** | **Zero Voiceover ("Fly-on-the-Wall")**<br>Strictly in-world spoken dialogue, breathing, and visible character actions. | Objective observer camera, Steadicam tracking, naturalistic eye-lines. Audio driven 100% by physical foley and set acoustics. |
| **`second_person_immersive`** | **Direct Address ("You")**<br>Narrator addresses the viewer directly as an active participant or accomplice. | Breaking the fourth wall, direct-to-lens character eye contact, snap pushes. |

---

### Axis 2: Creative Strategy & Dramatic Intent
Governs narrative momentum, pacing, and emotional progression:

1. **`transformational_journey`**: Focuses on internal character metamorphosis, emotional revelation, and philosophical stakes.
2. **`investigative_puzzle`**: Analytical tension, clues, mechanical scrutiny, uncovering ancient mysteries step-by-step.
3. **`visceral_urgency`**: High-tempo survival, ticking clock deadlines, immediate physical stakes, and escalating hazards.
4. **`comparative_dual_world`**: Thematic contrast juxtaposing two worlds, states of mind, or eras across alternating scenes.

---

### Axis 3: Aesthetic Archetype
Governs the visual language, camera kinetics, palette contrast, and lighting treatment:

1. **`cinematic_premium`**:
   - *Optics*: 24mm anamorphic wide, 85mm portrait primes, razor-thin depth of field, subtle oval bokeh.
   - *Lighting*: Rich volumetric light shafts, warm twilight key, deep complementary fill, soft subsurface scattering.
   - *Movement*: Mechanical dollies, slow crane booms, elegant tracking arcs.
2. **`kinetic_grit`**:
   - *Optics*: Dynamic wide-angles (18–28mm), deep focus, tactile surface imperfection.
   - *Lighting*: Hard directional contrast, heavy cast shadows, rim halation, desaturated shadows.
   - *Movement*: Handheld organic sway, whip pans, snap zooms, stop-motion register jitter.
3. **`minimalist_focus`**:
   - *Optics*: 50mm clean spherical prime, centered symmetrical framing.
   - *Lighting*: Stark chiaroscuro, single practical illumination source surrounded by deep negative space.
   - *Movement*: Locked-off tripod, static contemplative holds, micro-pushes.
4. **`clarity_energy`**:
   - *Optics*: Vibrant 35mm, crisp edge-to-edge sharpness, generous positive space.
   - *Lighting*: High-key studio fill, poppy saturation benchmarks, luminous highlights.
   - *Movement*: Snappy elastic pans, fast rhythmic cuts, energetic tracking.

---

## 2. Agent Directives Synthesis Template

Once the creative tuple is established (e.g., `[first_person_reflective + investigative_puzzle + cinematic_premium]`), the Co-Director compiles explicit technical directives:

```json
{
  "co_director_directive": {
    "creative_configuration": {
      "narrative_mode": "first_person_reflective",
      "creative_strategy": "investigative_puzzle",
      "aesthetic_archetype": "cinematic_premium"
    },
    "agent_specific_directives": {
      "showrunner": {
        "pov_rule": "First-Person character voiceover ('I') paired with dialogue. The internal monologue reveals Barnaby's private dread, contrasting with his controlled external actions.",
        "pacing": "Graduated intellectual escalation; each beat uncovers a clue leading to the catastrophic mechanical realization."
      },
      "art_director": {
        "visual_style_lock": "Cinematic premium stylized 3D. Warm terracotta brick (#8B4513) contrasted against twilight indigo (#1E22AA). Tactile brushed brass surfaces with specular catch-lights.",
        "environmental_mood": "Atmospheric dust motes caught in volumetric twilight beams streaming through the West window."
      },
      "cinematographer": {
        "camera_mechanics": "Smooth mechanical camera supports (crane down, locked tripod, macro focus). Avoid aggressive handheld jitter.",
        "optical_specs": "Anamorphic primes with shallow depth of field on character faces and extreme macro focus on gear escapements."
      },
      "voice_director": {
        "vo_track": "Record Barnaby's internal monologue as an intimate, dry voiceover delivered directly into the ear of the listener, distinct from his external spoken whisper.",
        "vocal_delivery": "Hushed, intellectual baritone with audible breathiness; stability 0.35 on moments of dread."
      },
      "sound_designer": {
        "soundstage_hierarchy": "Dialogue and Voiceover centered and prioritized. Duck orchestral score by -4dB during narration. Unbroken coastal wind ambience connects all cuts."
      }
    }
  }
}
```
