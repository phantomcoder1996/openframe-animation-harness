---
name: google-flow-execution
description: Execute multi-agent animation studio outputs inside Google Flow via the flow MCP server (flow_status, flow_generate, flow_continue, flow_wait, flow_download, flow_narrate, flow_assemble, flow_transcribe, flow_captions) without ever bypassing subagent prompts, triggering 'Not found' gallery search errors on long prompts, or overwriting local files. Load this skill before calling any flow_* tool or formatting [FLOW COMPOSER PROMPT] blocks.
---

# Google Flow MCP Execution & Prompt Formatting Playbook (`google-flow-execution`)

This skill governs how the **Coordinator** executes subagent outputs inside Google Flow (`flow_*` MCP tools) and how **`art_director`**, **`keyframe_artist`**, and **`cinematographer`** format their **`[FLOW COMPOSER PROMPT]`** blocks so that subagent outputs execute cleanly in Flow **without triggering `"Not found"` gallery search failures**.

---

## 1. Why Long Prompts Cause `"Not found"` in Google Flow (Empirical Root Cause)

When `flow-mcp` runs in the browser, it uses Flow's top search bar in two places:
1. **Attaching References / Assets (`asset:<title>` or `asset:<character_name>`):**
   - When you pass `asset:<title>` in `reference_images`, `first_frame`, `last_frame`, `from_asset`, or `flow_download`, `flow-mcp` types `<title>` into Flow's asset search bar.
   - **Rule:** Always pass the **short asset title** from `flow_assets` (e.g., `asset:Reem sipping coffee at desk` or `asset:DayIntheLifeAI_Storyboard-scene-02`) or the **short character name** from `flow_characters` (e.g., `asset:Jana`)—never a long sentence.
2. **Locating & Renaming Newly Generated Tiles:**
   - After Flow finishes generating an image or video, `flow-mcp` locates the new tile in the project gallery by typing the **prompt text** into Flow's search bar (and in `flow_agent_images`, Flow's Agent Mode rewrites the prompt, so searching for a long input paragraph returns `"Not found"` on every single tile!).
   - Even in `flow_generate`, if the prompt is a long multi-sentence paragraph (80–150 words) or contains special characters (`#hex` codes, `@tags`, brackets `[...]`, colons `:`, or nested quotes), Flow's search bar truncates or fails to match the tile, resulting in repeated `"Not found"` errors and failed downloads.
   - Furthermore, because your **attached reference images** (`reference_images` or `first_frame`/`last_frame`) already supply the character design, color palette, and set geometry visually, repeating 100 words of hex codes and prop inventories in the Flow composer text is redundant.

---

## 2. How Subagents Must Write the `[FLOW COMPOSER EXECUTION]` Block

To keep full technical documentation in `<project>/prompts/` while giving Google Flow a **search-safe, 100% reliable composer prompt**, every subagent (`art_director`, `keyframe_artist`, `cinematographer`) must output **two parts** for each asset, keyframe, or shot:
1. **The Full Technical Specification** (for the Series Bible, Continuity RAG DB, and human review).
2. **A Compact `[FLOW COMPOSER EXECUTION]` Block** containing:
   - **`references` / `first_frame` / `last_frame`:** Exact short `asset:<title>` handles or file paths to attach.
   - **`[FLOW COMPOSER PROMPT]` (Strictly 1–2 sentences, 20–45 words max):**
     - **Short & Search-Safe:** 1 to 2 concise sentences (`20–45 words` maximum).
     - **No Special Symbols That Break Search:** Zero `#hex` codes, zero `@tags`, zero square brackets `[...]`, zero colons `:`, and zero double quotes `"` (use single words or plain letters for any on-screen text).
     - **Focus Only on the Visual Delta / Action + Camera:** Since the attached `reference_images` or `first_frame`/`last_frame` already lock the character look, colors, and room layout, state only the **framing/camera move** and the **specific pose or UI change**.
     - **Positive-Only Phrasing (`generative-film-craft`):** Only describe what is visible on screen (e.g., *"the open silver laptop displays a clean dark charcoal code editor screen"* rather than *"no stickers on the screen"*).

### Examples of Correct `[FLOW COMPOSER EXECUTION]` Blocks

#### Example 1: `keyframe_artist` — `Frame 0` (Start Frame)
```text
[FLOW COMPOSER EXECUTION]:
- reference_images: ["/abs/path/to/assets/jana.jpeg", "asset:Jana Desk Master Plate"]
- [FLOW COMPOSER PROMPT]: Minimalist 2D stick-figure motion-comic medium side-profile shot of Jana in her lilac hijab and gold headphones calmly sipping a red-heart coffee mug at her morning desk while 8 AI chat windows stream on her ultrawide monitor and her mechanical keyboard sits untouched on the far right.
```

#### Example 2: `keyframe_artist` — `Frame N` (Delta-Edit End Frame)
```text
[FLOW COMPOSER EXECUTION]:
- reference_images: ["asset:DayIntheLifeAI_Keyframes-scene-01"]
- [FLOW COMPOSER PROMPT]: Minimalist 2D stick-figure motion-comic desk scene matching the reference image after the camera pushes 25 percent closer to the ultrawide monitor as Jana lowers her red-heart coffee mug halfway with a calm closed smile.
```

#### Example 3: `cinematographer` — `Veo 3.1` Video Interpolation
```text
[FLOW COMPOSER EXECUTION]:
- model: "Veo 3.1 - Lite"
- first_frame: "asset:DayIntheLifeAI_Keyframes-scene-01"
- last_frame: "asset:DayIntheLifeAI_Keyframes-scene-02"
- on_screen_text: true
- [FLOW COMPOSER PROMPT]: Medium side-profile 2D stick-figure motion-comic shot where Jana calmly sips her red-heart coffee mug from 0 to 3 seconds with a static closed mouth, then lowers the mug as the camera smoothly pushes in toward the 8 AI chat windows on her ultrawide monitor from 3 to 6.5 seconds.
```

---

## 3. The Iron Law of Orchestration for the Coordinator

1. **Zero Ad-Hoc Prompts by the Coordinator:**
   - The Coordinator **MUST NEVER** invent prompts on the fly. Every `flow_generate` or `flow_continue` call must use the exact `[FLOW COMPOSER EXECUTION]` block from the owning subagent's saved file in `<project>/prompts/`:
     - Stage 2 Asset Plates (`@char_*`, `@loc_*`, `@prop_*`) $\to$ `01_art_director_asset_locks.md` (`art_director`)
     - Stage 3 Shot Keyframes (`Frame 0` & `Frame N`) $\to$ `03_keyframe_and_storyboard_prompts.md` (`keyframe_artist`)
     - Stage 4 Video Clips (`Veo 3.1` / `Omni 1.1 Flash`) $\to$ `04_cinematographer_video_prompts.md` (`cinematographer`)
     - Stage 5 Voice & Soundstage $\to$ `02_voice_director_tts_prompts.md` (`voice_director`) & `05_soundstage_and_audio_cues.md` (`sound_designer`)
2. **Route Revisions Back to the Owning Subagent:**
   - If a shot needs a fix or regeneration, `send_message` to the owning subagent (`art_director`, `keyframe_artist`, or `cinematographer`) to produce the updated 1–2 sentence `[FLOW COMPOSER EXECUTION]` block, save it to `<project>/prompts/`, and execute that exact block.

---

## 4. Tool Selection & Execution Rules in Google Flow

1. **Use `flow_generate` (`type: "image"`) Instead of `flow_agent_images`:**
   - `flow_agent_images` rewrites prompts inside Flow's Agent Mode and then searches for your input prompt string in the gallery, causing `"Not found"` errors and a slow 1-by-1 regeneration loop.
   - Always use `flow_generate` (`type: "image"`, `0 credits`) with the subagent's short 1–2 sentence `[FLOW COMPOSER PROMPT]` and `reference_images`.
2. **Check `flow_assets` Before Regenerating:**
   - Every tile in Flow gets a short title (visible via `flow_assets`) and is automatically renamed by `flow_generate` to `<project>-scene-XX`.
   - Always reference existing Flow images/videos by their short `asset:<title>` name (or local file path), and use `flow_download` (`0 credits`) if an asset already exists in `flow_assets`.
3. **Protect Local File Numbering on Subset Regenerations:**
   - `flow_generate` numbers output files `scene-01`, `scene-02`, … based on the array index in `scenes`. When regenerating 1–2 specific shots, always use a dedicated `project` folder name (e.g., `"<Project>_Shot_07_Fix"`) so existing `scene-01` files are never overwritten.
4. **Flow Composer Mutual Exclusion (`first_frame`/`last_frame` vs. `reference_images`):**
   - Flow's composer accepts **either** `first_frame` + `last_frame` **or** `reference_images`, never both on `flow_generate`. Use `flow_continue` (`attach: ["<character_name>"]`) when a video clip requires both a start frame and an attached Flow character simultaneously.
