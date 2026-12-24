# Kling 4.5 Shot Prompt Template (`03_kling_shot_prompt.template.md`)

Use with **`skills/video-prompting_kling/SKILL.md`** and validate with `cli.py preflight <prompt.txt> --model kling-4.5-preview --seconds <S> --refs <N>` before dispatching via **`exec-higgsfield`**.

```text
REFERENCES
<<<image_1>>> is the reference sheet of [CHARACTER_A]. <<<image_2>>> is the reference sheet of [CHARACTER_B].
<<<image_3>>> is the location plate of [LOCATION]. <<<image_4>>> is the style/storyboard reference: use panel [N] for framing only.
The sheets are design reference only. They are never shown in the film. People and the place look exactly like their pictures.
Poses, framing and action come only from this text.

LOOK
[2D hand-drawn cel anime, thin dark ink outline of even weight, flat fills, one hard shadow tone, animated on twos, smear frame on the fastest move]. Stay 2D. Never a 3D or CG look.

STORY RULES
1. [Physical or narrative invariant 1]
2. [Physical or narrative invariant 2]
3. [Physical or narrative invariant 3]

STATE NOW
[CHARACTER_A]: [full costume, condition/wounds, exact item in LEFT hand and RIGHT hand].
[CHARACTER_B]: [full costume, condition/wounds, exact item in LEFT hand and RIGHT hand].

STAGING
[CHARACTER_A] stays on the LEFT of frame. [CHARACTER_B] stays on the RIGHT of frame. The camera never crosses the line between them.
Each strike shows a clear wind-up, crisp contact, and physical result ([step back, cracked floor, dropped prop]).

SHOTS
0.0 to 2.5 s. [Framing & lens]. [One camera move]. [Action using character NAME only]. [Sound].
2.5 to 5.0 s. [Framing & lens]. [One camera move]. [Action]. [CHARACTER_A] says, [emotion/intention], to [CHARACTER_B]: "[Spoken line <= 2.0 words/sec]".
5.0 to [END_SEC] s. [Framing & lens]. [One camera move]. [Resolving action & clear ending pose]. [Sound].

LIGHT
[Single primary light direction, color temperature, 70% deep unified shadow, brightest element is the strike/power, any timed color shift start-to-end second].

SOUND
[Ordered tactile sounds described by comparison, e.g. "like a wet rope pulled tight"]. No music.

LOCKS
Exactly [N] people in the whole take: [CHARACTER_A, CHARACTER_B]. [CHARACTER_A] always on the LEFT, [CHARACTER_B] always on the RIGHT.
[CHARACTER_A]: [3 unchanging visual features]. [CHARACTER_B]: [3 unchanging visual features]. [HERO_PROP] stays in [CHARACTER_A]'s [LEFT/RIGHT] hand.
[M] shots, [M-1] hard cuts. (Or: One camera from the first frame to the last. No cut.)
No text on screen. No extra characters. No change of costume or hair. No music. Only one flash frame on an impact, at [IMPACT_SEC] s.
Eyes stay narrow, of ordinary size. Real speed, no slow motion.
```
