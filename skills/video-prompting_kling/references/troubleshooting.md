# When a render comes back wrong

A render cannot be fixed by cutting: the whole clip is generated again. Each failure becomes a rule, written early (CRITICAL, KEY RULES or the block concerned) and repeated in LOCKS or FORBIDDEN. Test fixes in 480p Draft Mode.

## How to iterate

1. Ask what the user saw, in which shot or second.
2. Change one thing per render when possible.
3. Return the whole updated prompt with a short list of changes.
4. Keep earlier fixes.

## Symptom to fix

| What the user sees | Fix |
|---|---|
| A person's face or clothes change between shots | Make the CAST line more specific (face shape, hair cut, colours); remove every other description of that person; restate three key features in LOCKS. |
| Two characters look alike or swap features | Give them contrasting age, build, hair and clothing colours in CAST; "the two never swap features". |
| The place changes between shots | One GEOGRAPHY map, never re-described in shots; name what is always at the back of the frame. |
| Extra people appear | State the count as a fact and list who is absent: "no staff, no passers-by, nobody's hands or backs in the foreground". |
| A prop is on the wrong hand | State the hand in PROPS, in every shot that shows it, and in LOCKS. |
| A line is said twice or reworded | "Each line is said once, word for word, nothing added." Check it is not written twice. |
| A line is dropped or rushed | Over budget: count words against seconds, split the shot or cut words. |
| Wrong speaker | Name the speaker before the braces; describe each voice once. |
| Mouth moves during voice-over | "During the voice-over nobody in the picture opens their mouth to speak." |
| Music arrives uninvited | "No music, no background music, no score, no soundtrack, no melody." |
| Subtitles or text burn in | "No subtitles, no captions, no on-screen text"; say text-prone objects are blank. |
| Unwanted slow motion | "Real speed throughout: no slow motion, no freeze frames, no speed ramps." |
| Handheld too smooth | Describe the hand: late starts, overshoots, a jolt on impact. "No gimbal smoothness." |
| Too much shake | "The shake is controlled and the subject is always clearly readable." |
| Shots merged or stretched | Add or tighten the timetable; "none stretched, none merged". |
| Looks like CG or a game | Say what it is (a real shoot, real materials) and what it is not: "not a 3D render, not a game cutscene". |
| Object changes colour, design or size | One line in CAST with colours and size in numbers; "the same in every shot". |
| Objects appear or vanish | "Every action leaves its result in the frame." |
| Weightless hits | PHYSICS: follow-through, effect on the body, sound on the contact frame, camera kick. |
| Faces or limbs deform in action | ANATOMY LOCK; keep faces smaller in frame during the fastest moves. |
| A one-take contains a cut | "One camera from first frame to last"; camera lines end "still gliding, no cut"; START repeats END. |
| Slow opening | First frame "already inside the action". |
| The film jumps away from the start frame | FIRST FRAME must describe the image exactly; CAST must match the faces and clothes in it. |
| The film never reaches the end frame | LAST FRAME must describe the image exactly; give the last shot enough seconds and a clear path to that composition. |

## Risky by nature

Warn the user and give it its own named block: reverse playback, two people speaking in unison, fine finger work in wide shots (prefer an insert), readable text on screen, dialogue in languages other than English. In pure text-to-video, a recognisable real person cannot be held and should not be attempted.
