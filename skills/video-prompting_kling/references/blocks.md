# Block library (text-to-video)

Wording pattern for each block, in prompt order. Replace everything in angle brackets and keep the sentence shapes.

## 1. Sound header (optional)

```
Sound: spoken English lines, the sounds of the action and quiet room air only; no music of any kind.
```

## 2. SCENE CONTEXT

The whole film in one paragraph: type, length, ratio, cuts or one take, shot count, speed, story from first picture to last. Only filmable events, no mood words.

```
SCENE CONTEXT
A 45-second <kind of film>, <ratio>, WITH CUTS: <nine> shots joined by <eight> hard cuts, every shot from a new angle, real time. <Where and when>: <the story in two or three sentences, ending on the last picture>. The film opens directly on shot 1.
```

## 3. CRITICAL and named mechanic blocks

About eight numbered lines: format, head count, sides, how each body moves, light over time, speed.

```
CRITICAL - What holds through the whole clip.
C1 <format and camera rule>
C2 Exactly <N> people: <NAMES>, each exactly once, each always looking as written in CAST.
C3 <NAME> holds the LEFT of the frame and faces right; <NAME> holds the RIGHT and faces left.
C4 <what every action leaves behind in the frame>
```

An unusual mechanic gets its own block in capitals, marked CRITICAL, with its order of events.

## 4. CAST (there is no REFERENCES block, and no @tag anywhere)

One LOOK line per person, specific enough to be the same face in every shot. Order: age and sex, build, skin, face, hair, clothes top to bottom, one distinctive detail.

```
CAST
INES: a woman of about twenty-eight, slim, olive skin, narrow face with high cheekbones and dark straight eyebrows, black hair cut to the jaw; a long camel wool coat over a grey turtleneck, dark jeans; a thin silver chain at the neck.
ARTURO: a man of about seventy, heavy-shouldered, pale lined skin, white stubble, round steel glasses; a brown leather apron over a white shirt with rolled sleeves.
These two always look exactly as written here; they never swap clothes or features.
```

For creatures, vehicles or hero objects, same rule: one line, colours and shape, then "the same in every shot".

Common mistake: re-describing a person inside a shot with new adjectives. Inside the shots, use the NAME only.

## 5. STYLE

```
STYLE
Live-action cinema footage on <lens type>: <three optical traits>. A real event photographed like <kind of film and decade> on <stock>, in a <ratio> frame: <grain>, real skin with pores, cloth that creases, deep but readable shadows. <Key light and where it comes from>; <fill or accent and where>. Nothing glossy, painted or smoothed.
```

Useful additions: `Colour 70/20/10: ...`; `The air stays clear: smoke, sparks and dust appear only where this prompt names their cause.`; `Not a 3D render, not a game cutscene, not a cartoon.`

Lens look is written in words here and in CAMERA LAW (e.g. anamorphic: straight lines bend toward the frame edges in wide views, very shallow focus, tall oval out-of-focus highlights).

## 6. CAMERA LAW

```
CAMERA LAW
Lens, every shot: <glass and traits>.
A physical film camera worked by a crew: dolly for pushes, crane for views from above, operator's shoulder with a light breath for close shots, locked off for inserts. Each shot has one camera behaviour, named in its text, with a start and an end. Neighbouring shots differ in place, height and size.
```

Handheld: `every move starts half a beat late and overshoots; each impact jolts the frame, which rights itself half a beat later; faces stay readable.`

## 7. GEOGRAPHY and SCREEN DIRECTION

```
GEOGRAPHY, one place for the whole film, fixed: <place>. <ZONE A>, on the LEFT: <what is there>; <NAME> stands here. <ZONE B>, on the RIGHT: <what is there>; <NAME> stands here. The camera always stays on <side>; it never goes to <other side>.
SCREEN DIRECTION, the 180-degree rule in every shot: <NAME> on the LEFT looks screen-right, we see <her right cheek>; <NAME> on the RIGHT looks screen-left, we see <his left cheek>.
```

Exteriors and action: `LOCATION - Near the camera: <...>. Far: <...>.`

SCALE, only when size matters: numbers and a visible comparison. `<The giant> fifteen metres tall, as tall as <the tower>.`

## 8. PROPS

```
PROPS
<PROP>: <look>, in <NAME>'s LEFT hand from the first frame until shot <n>; from then <where it is>.
<PROP 2>: closed until <NAME> opens it in shot <n>; stays open after that.
No <phones, weapons, other jewellery>.
```

## 9. VOICE, ACTING and the acting law

```
VOICE <NAME>: speaks <language and accent>; <age and sex>, <pitch>, <texture>, <pace>; <how sentences end>.
ACTING TASK <NAME>: wants <goal>; against <them>: <obstacle>; <how they play it>.
ACTING: real people. Each one first sees or hears the thing, the face and body react, then comes the line; the listener reacts with the eyes and one small move. The lines are exactly as written in { }, each said once by its own speaker, nothing added; whoever is not speaking keeps the mouth closed.
```

Turn every emotion into two to four visible things: breath, eyes, jaw, hands.

## 10. FORMAT and FIRST FRAME

```
FORMAT - Multi-shot: exactly <N> shots, <T> seconds in all, hard cuts at <seconds>. Shot <a> in slow motion; all others real time.
FORMAT - One continuous take: exactly <N> segments, <T> seconds, one camera from first frame to last. Real time.
FIRST FRAME: <what is in the picture at second zero>, already inside the action.
LAST FRAME: <what is in the picture on the final frame>.
```

With a start-frame image: FIRST FRAME describes that image exactly in words (who, where, framing, light) and the CAST lines match it. With an end-frame image: LAST FRAME describes it exactly and the last shot or block ends on that composition. Never refer to the image itself ("the start image", "@Image1"); describe what it shows.

## 11. PHYSICS and LIFE

```
PHYSICS
X1 Every blow follows through past its target; a thrown body slides and slows to its stop.
X2 Every action leaves its result in the frame: what falls stays down, what is opened stays open.
LIFE: both breathe and blink at a natural, uneven rate; cloth moves only when a body moves; <one ambient detail that keeps going>.
ANATOMY LOCK (action): limbs keep constant length, joints bend only anatomically, each person has two hands.
```

## 12. AUDIO

```
AUDIO: only the lines above, in clear <language>, each by its own speaker; <effect 1>, <effect 2 with its shot>; <room tone> low and constant. No music, no background music, no score, no soundtrack. No narration. No subtitles, no captions, no on-screen text.
```

With music: `Music: original <style and instruments>, not any existing piece. <Tempo>. Enters <where>, drops under the dialogue, peaks on <shots>, ends on <how>.`

## 13. LOCKS

```
INES always looks as in CAST: <three key features>. ARTURO always looks as in CAST: <three key features>.
Framing holds to the end: <NAME> LEFT looking screen-right, <NAME> RIGHT looking screen-left; <prop> in <NAME>'s LEFT hand from shot <n>.
Exactly <N> people in the whole film. <N> shots joined by <N-1> hard cuts at the listed times.
No text, no subtitles, no watermark. No slow motion outside shot <n>. No third person, no swapped clothes, no extra limbs.
```

Every rule added after a failed render is repeated here.
