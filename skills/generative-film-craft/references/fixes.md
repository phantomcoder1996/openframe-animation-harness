# Diagnostic Retake Fixes (`generative-film-craft/references/fixes.md`)

Use this lookup table whenever a draft fails QA, a user pins a revision note, or a `signals` row requests a targeted retake.

**Operating Rules:**
- Make the **smallest single-variable fix** per retake round so you know exactly what solved the issue.
- For Kling / structured prompts, apply the fix in **two places**: the relevant body section (`LOOK`, `STATE NOW`, `STAGING`, `SHOTS`) **and** again in `LOCKS`.
- For Veo / Omni prompts, translate bans into **positive-only phrasing** (`generative-film-craft` §1.6) so you never summon unwanted objects by naming them.

---

## Character Drift & Identity
| Symptom | Smallest Targeted Fix |
| :--- | :--- |
| **1. Face changes between takes** | Add a dedicated face close-up panel to the character sheet (`06_character_action_sheet_3zone` or 5th macro panel) and name 3 fixed facial features in `LOCKS` / Character DNA. |
| **2. Eyes grow oversized / round** | Add `"eyes narrow, of ordinary size"` in both `LOOK` and `LOCKS`. |
| **3. Costume or hair morphs mid-shot** | Restate the full costume once in `STATE NOW` (or opening DNA block) and **delete every repeated physical description inside timed shot lines** (use character NAME only). |
| **4. Two characters blend / look alike** | Differentiate their silhouettes explicitly: distinct height, hair shape, and one dominant wardrobe color each. |
| **5. Extra / third person spawns** | State headcount as an explicit invariant: `"Exactly two people in the whole take: [Name A], [Name B]."` |
| **6. Reference sheet artifacts leak (panel numbers, grey grid)** | Clean extraneous markings from the sheet and state `"the reference sheets are design reference only and are never shown on screen"`. |

---

## Action, Physics & Choreography
| Symptom | Smallest Targeted Fix |
| :--- | :--- |
| **7. Strikes feel weightless** | Break every strike into 3 beats: **wind-up**, **contact**, **physical result/cost**. Add a brief camera jolt and crisp contact SFX at the exact second. |
| **8. Characters swap screen sides** | Lock `LEFT` and `RIGHT` in ALL CAPS consistently across `STAGING`, `SHOTS`, and `LOCKS`. |
| **9. Hero prop jumps hands** | Specify the exact hand (`LEFT` or `RIGHT`) in `STATE NOW`, in every timed shot where the prop appears, and in `LOCKS`. |
| **10. Limbs warp during fast motion** | Keep the body smaller in frame during the fastest peak beat and add `"limbs keep natural proportions, two hands each"`. |
| **11. Unwanted slow motion** | Explicitly lock `"Real speed throughout. Natural 24fps motion cadence."` (Kling `LOCKS`: `"Real speed, no slow motion. No freeze frame."`). |
| **12. Strobe / excessive white flashes** | Scope flashes to one named timestamp only: `"Only one impact flash frame at [X.X] s."` |

---

## Camera, Cuts & Rendering Style
| Symptom | Smallest Targeted Fix |
| :--- | :--- |
| **13. Unwanted cut inside a one-take** | Start every chained segment with the exact ending phrase of the previous segment word-for-word, and end each camera instruction with `"no cut"`. |
| **14. Shots merge or stretch** | Declare the exact shot/cut count (`"Six shots, five hard cuts"`) and tighten timestamps with zero gaps/overlaps (`cli.py preflight`). |
| **15. Opening feels sluggish** | Start `0.0 s` already mid-action (remove walk-in beats). |
| **16. 2D style drifts toward 3D / CG** | Lock `"2D hand-drawn cel animation from first frame to last, flat fills, consistent ink line weight."` (Kling `LOCKS`: `"Stay 2D. Never a 3D or CG look."`). |

---

## Audio, Dialogue & On-Screen Text
| Symptom | Smallest Targeted Fix |
| :--- | :--- |
| **17. Unwanted background music appears** | Explicitly specify `"No music. No score. No soundtrack."` in `SOUND` and `LOCKS` (or strip native audio in post via `sound_designer`). |
| **18. Spoken line is dropped or rushed** | Enforce **`<= 2.0` spoken words per second** per timed beat and verify via `cli.py preflight`. |
| **19. Spoken line repeats twice** | Write each dialogue line exactly once inside its timed beat and add `"Each line is spoken once."` |
| **20. Voices sound flat / robotic** | Give every line an active emotion and intention; avoid the word `"calm"`. |
| **21. Garbled text or subtitles burn in** | Set `on_screen_text: false` (Flow) or lock `"No text on screen. No subtitles. Signs and screens remain blank."` (Kling). |

---

## Higher-Risk Shots (Flag to Director / User Before Spending Credits)
- Legible in-scene text that carries plot meaning (prefer Remotion/post overlay or tight macro `start_end_frames`).
- Two characters speaking simultaneously (split into alternating beats or external `DX` stems).
- Intricate finger manipulation in a wide shot (cut to a tight close-up insert).
- Real-person likenesses (strictly prohibited on Google Flow; allowed under `exec-higgsfield` **only** with explicit consent and solely via a stylized character sheet, never passing a raw photo to the video model).
