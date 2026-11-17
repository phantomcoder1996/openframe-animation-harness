---
name: natural-dialogue-screenplay
description: Write grounded, naturalistic, conversational screenplay dialogue. Eliminates archaic novelistic prose, formal AI-slop, and on-the-nose exposition in favor of modern casual speech patterns, contractions, sentence fragments, interruptions, deflections, and authentic subtext tailored to the 10-second micro-shot budget.
---

# Natural Dialogue & Screenplay Writing Skill

This skill transforms high-level story beats into grounded, authentic, naturalistic screenplays with real-world conversational cadence. It actively suppresses the common generative AI failure mode of sounding like an archaic 19th-century novel, a theatrical monologue, or an overly formal textbook.

---

## 1. Core Principles of Naturalistic Dialogue

### Rule 1: The "Anti-Novel / Anti-Slop" Mandate
- **Ban Archaic & Purple Prose**: Never use archaic or elevated literary expressions in casual conversation (e.g., *"Indeed"*, *"Alas"*, *"I must confess"*, *"Hark"*, *"I fear that we must"*, *"What brings you to these parts?"*, *"A most peculiar occurrence"*).
- **Ban Unmotivated Monologues**: Real people talk in quick exchanges, not paragraphs. Unless a character is giving an intentional speech, dialogue must be rapid ping-pong (1–2 sentences per turn, typically 5–15 words).
- **Fit the 10-Second Generation Ceiling**: Long speeches break the 10-second generative video limit (`shot-transition-planner`). Micro-dialogue lines ensure each spoken turn fits cleanly into a 3–6 second micro-shot.

### Rule 2: Natural Speech Mechanics
1. **Mandatory Contractions**:
   - Always use contractions: *"I'm"* instead of *"I am"*, *"don't"* instead of *"do not"*, *"can't"* instead of *"cannot"*, *"what's"* instead of *"what is"*, *"we've"* instead of *"we have"*, *"gonna / wanna"* where casual character background calls for it.
   - Non-contracted speech sounds robotic or Victorian unless a character is explicitly an artificial intelligence or an ultra-formal alien.
2. **Fragments and Broken Thoughts**:
   - People rarely speak in grammatically complete sentences. Use sentence fragments, em-dashes (`--`) for self-interruptions, and ellipses (`...`) for trailing off.
   - *Example (Archaic/AI)*: "I was looking for the keys that were left on the counter, but I could not locate them."
   - *Example (Natural)*: "Wait, the keys... weren't they on the counter? Swear I left them right here."
3. **Overlaps and Cut-offs**:
   - People talk over each other, cut each other off, or finish each other's sentences when excited, angry, or panicked.
   - Use `--` when interrupted by another character or by action.

### Rule 3: Subtext Over On-The-Nose Exposition ("Show, Don't Lecture")
- **The "As You Know, Bob" Ban**: Never have characters tell each other facts they both already know just to explain the plot to the audience.
  - *Bad*: "As you know, Marcus, our father passed away three years ago leaving us this debt..."
  - *Good*: "Marcus, rent's due Friday. And I'm not covering your half again."
- **Emotional Deflection & Masking**:
  - Humans rarely state their exact feelings (*"I am feeling insecure about our relationship"*). They deflect, crack jokes, get irritable about tiny things, or talk around the subject.
  - An argument about burnt toast is actually about the fear of abandonment.

### Rule 4: Deflections, React-First, and Non-Answers
- Real conversations are not a clean Q&A deposition.
- When Character A asks a question:
  - Character B might answer with another question.
  - Character B might ignore it and address what they're currently holding or doing.
  - Character B might answer the emotion behind the question, not the literal words.
  - *Example*:
    - **A**: "Did you call him back?"
    - **B**: "Did you look at the time? I haven't even had coffee yet."

### Rule 5: Character Idiolects & Vernacular
- Every character has a distinct vocal fingerprint:
  - **Vocabulary level**: Plain vs. technical vs. streetwise.
  - **Cadence & Rhythm**: Fast, punchy and clipped vs. slow, deliberate and cautious.
  - **Idiolect hooks**: Preferred transition words (*"look"*, *"listen"*, *"honestly"*, *"man"*, *"you know"*, *"right"*), used sparingly to anchor voice without becoming a caricature.

---

### Rule 6: Write Dialogue the Video Model Can Perform
Generated video is acted by a model that reads the line literally. That shapes how you write:
- **Every line needs a visible partner.** The model never infers picture from dialogue. If a line implies something visual (*"Downhill!"*, *"Their car just pulled in"*, *"It's on fire"*), write that visual into the action line **at the same moment**, or rewrite the line so it doesn't depend on an unseen image.
- **State speech/action order.** Real people often speak *then* act, or act *while* speaking. The model defaults to acting first. Mark the order explicitly in the action line: *(says it with her hands still, then taps the lamp)*.
- **Pair lines with renderable micro-actions.** Good: leaning in, looking away, setting a cup down, opening a door, a shrug. Avoid throwing, catching, passing objects between characters, or anything falling. Those break on screen (see `generative-film-craft`).
- **Don't write what you don't want shown.** An action line like *"she doesn't touch her phone"* puts a phone in the shot. Describe what she *does* instead.
- **One line, one beat.** A turn should fit inside a single ≤10 s clip together with its action. Split longer thoughts across a cut (reaction shot, reverse angle).

---

## 2. Formatting Screenplay Beats for Animation Production

Each dialogue beat in the screenplay must output:
1. **Scene & Context Header**: Scene ID, location, time, and active emotional tension.
2. **Action / Movement / Micro-Action**: Grounded, **renderable** physical actions that ground the speech in reality (looking away, setting something down, leaning on a doorframe). Each has a visible beginning and end.
3. **Dialogue Block**:
   - Character name + Google Flow `@voice` handle.
   - Parenthetical beat / intention (e.g., *(muttering, distracted)*, *(cutting in)*), including the **order relative to the action** (*(says it, then turns away)*).
   - The spoken line adhering strictly to natural speech principles.
   - **Visual Partner** (if the line implies anything visible): the picture that must appear at the same moment.
4. **Estimated Word Count & Syllable Timing**: Keeping lines strictly under 25 words (roughly $\le 5$ seconds of spoken audio) to guarantee shot-transition compatibility. These estimates become the **second-by-second timestamps** the cinematographer places inside the video prompt timeline.

---

## 3. Example Comparison

### Before (AI Slop / Ancient Novel Style):
```text
ELENA
Greetings, Tariq. I must inquire if you have discovered the whereabouts of the ancient cipher, for time is of the essence and our adversaries draw ever closer.

TARIQ
Alas, Elena, I have searched the entire library to no avail. My heart is heavy with despair, yet we must persevere onward into the darkness.
```

### After (Natural Dialogue / Modern Casual Grounded):
```text
ELENA (@voice_elena)
(pacing, checks the hallway)
Tariq. Tell me you found it.

TARIQ (@voice_tariq)
(shoves one last book back onto the shelf, then turns to her, frustrated)
Nothing. Two hours through these damn shelves, not a single trace.

ELENA (@voice_elena)
(stepping closer, lowering voice; behind her, through the window, headlights sweep across the alley wall)
We don't have two hours. Their car just pulled into the alley.
```

> Note how the "car" line gets a **visual partner** (headlights through the window) and Tariq's action is a single finished motion (book shoved onto the shelf), not books flying through the air.

---

## 4. Integration with Downstream Agents
- **`voice_director`**: Ingests these naturalistic lines to direct Gemini TTS Flash intonation, pitch shifts, stability, and word-level emphasis.
- **`cinematographer`**: Pairs each conversational turn with Shot-Reverse-Shot micro-shots ($\le 10\text{s}$) and Cut-on-Action camera movements, placing each line **inside the video prompt timeline at its exact second** with its visual partner.
- **`sound_designer`**: Places the dialogue into the `DX` dialogue stem, timed alongside room tone and foley.
