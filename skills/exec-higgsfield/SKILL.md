---
name: exec-higgsfield
description: Execution & MCP interface skill for Higgsfield (higgsfield MCP connector). Dispatches verbatim Kling 4.5 Preview prompts with mandatory price-first approval, 480p draft-first -> 1080p upscale workflow, ffmpeg contact-sheet QA, consented user-photo sheet rules, and live movie_memory.db sync.
---

# Execution Skill — Higgsfield MCP (`exec-higgsfield`)

Pure tool-interface skill for executing **verbatim subagent prompts** on **Higgsfield** (`kling-4.5-preview`) via the `higgsfield` MCP connector.

---

## 1. Prerequisites & Pre-Flight Checks
1. **Dependencies:** Confirm the `higgsfield` MCP connector (or the optional `@higgsfield/cli` setup below), `python3`, and `ffmpeg` are available before queuing jobs.
2. **Optional CLI Setup (`@higgsfield/cli`):** If the `higgsfield` MCP connector is not configured in your environment, you can optionally install and authenticate the Higgsfield CLI and companion skills:
   ```bash
   # 1. Install the CLI globally
   npm i -g @higgsfield/cli

   # 2. Authenticate in the browser
   higgsfield auth login

   # 3. Install companion Higgsfield skills (optional)
   npx skills add higgsfield-ai/skills
   ```
3. **Model Discovery:** Verify live model IDs, duration limits, and parameters via `models_explore`.
4. **Continuity & Signals Pre-Flight (`movie_memory.db`):**
   - Run `cli.py db-signals --db <project_dir>/movie_memory.db` (and `cli.py db-dependents` if regenerating an upstream asset/shot).
   - Never overwrite `approved`/`locked` rows without explicit user request or an active signal.
5. **Prompt Pre-Flight Gate:** Run `cli.py preflight <prompt_file> --model kling-4.5-preview --seconds <S> --refs <N>` and confirm **`PASS`** before spending credits.

---

## 2. Hard Rules (Never Break)
1. **Price First, Always:** Before **every** paid draft or `1080p` upscale, call `estimate_video_cost`, show the exact credit cost to the user, and wait for explicit approval.
2. **Draft First (`480p` → `1080p`):** Always generate `480p` drafts (`draft: true`) first. Only upscale the user-approved draft to `1080p` via `draft_job_id`.
3. **Never Auto-Play Audio Out Loud:** Present downloaded clips muted.
4. **Honest QA Disclosure:** When inspecting a clip via contact sheet frames, explicitly state what you **did** check (visual frames, continuity, framing) and what you **did not** check (audio/speech/music and fine frame-to-frame motion).
5. **Consented User-Photo Policy (Higgsfield-Only Exception):**
   - Original characters are created from descriptive prompts by default.
   - Real-person likenesses are permitted **only** with explicit consent of the person depicted, used solely to generate a stylized character sheet (never sent directly to the video model—only the approved stylized sheet is passed in `image_references`).

---

## 3. Dispatch Workflow (`kling-4.5-preview`)

### Step A — `480p` Draft Generation
1. Confirm `image_references` (`<= 10`, matching `<<<image_1>>>..<<<image_N>>>` in the verbatim prompt) **or** `first_frame`/`last_frame` (mutually exclusive).
2. Choose `prompt_mode`:
   - `"precision"` when the shot list must be followed strictly as written.
   - `"director"` for dynamic action exploration (standard pro cadence: 2 `"precision"` drafts + 1 `"director"` draft when budget allows, or 1 draft when iterating quickly).
3. Call `estimate_video_cost` → get user yes → submit job (`model: "kling_4_5_preview"`, `resolution: "480p"`, `draft: true`).
4. Poll exclusively with `jobs_wait`. Download to `<project>/assets/videos/<SHOT_ID>__draft_take<N>.mp4`.
5. Immediately register the draft take in `movie_memory.db`:
   ```bash
   python3 tools/studio_toolkit/cli.py db-link-media \
     --db <project_dir>/movie_memory.db \
     --shot-id <SHOT_ID> \
     --video <project_dir>/assets/videos/<SHOT_ID>__draft_take<N>.mp4 \
     --provider higgsfield \
     --model kling-4.5-preview \
     --provider-handle "<draft_job_id>" \
     --conditioning-mode <reference_images|start_end_frames|start_frame_only> \
     --credits <ACTUAL_CREDITS> \
     --prompt "<EXACT_VERBATIM_PROMPT>"
   ```

### Step B — Contact-Sheet Visual QA
Generate a `1 fps` contact sheet before showing the user:
```bash
ffmpeg -v error -i <draft.mp4> -vf "fps=1,scale=320:-1,tile=6x5" -frames:v 1 <draft_strip.jpg>
```
Inspect `<draft_strip.jpg>` with `read_file`, report what works, what drifted, and what was not checked (audio & motion).
- **If fixes are needed:** Route back to `cinematographer` referencing `skills/generative-film-craft/references/fixes.md`, save the updated prompt, re-run `cli.py preflight`, and draft again.
- **If safety filter blocks:** Credits are refunded by Higgsfield; route back to `cinematographer` to apply safety-compliant fantasy phrasing (`video-prompting_kling` §4) and retry.

### Step C — `1080p` Final Upscale
1. Once the user approves a draft, call `estimate_video_cost` for `resolution: "1080p"` and wait for user yes.
2. Submit upscale with `draft_job_id` of the approved draft and `resolution: "1080p"`.
3. Poll with `jobs_wait`, download to `<project>/assets/videos/<SHOT_ID>.mp4` (or `__take<N>.mp4`), verify frames, and immediately register as the canonical locked/approved take in `movie_memory.db` via `cli.py db-link-media` (and clear any satisfied signal via `cli.py db-signal-done`).
