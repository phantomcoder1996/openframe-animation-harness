---
name: guidebook-videogen
description: Comprehensive, extensible video model selection guidebook for cinematographer Pass A. Verified against community & official capabilities (Veo 3.1 Lite/Fast/Quality, Gemini Omni 1.1/1.2 Flash, Seedance 2.0, Kling 3.0 Omni, Kling 4.5 Preview) covering reference image/video limits, start/end frames, duration windows, relative cost tiers, native audio, and popular use cases.
---

# Video Generation Model Selection Guidebook (`guidebook-videogen`)

Use this guidebook during **Pass A (`04a_cinematographer_shot_plan.md`)** to choose the optimal `video_model` and `conditioning_mode` for every shot.

> [!IMPORTANT]
> **Project Allowlist Gate:** Never select a model that is not enabled in **`SERIES_BIBLE.md`'s Project Model Allowlist**. Filter this guidebook to the project's allowlisted models, check exact runtime caps in `model_registry.json`, then pick the best fit per shot. *(Note: exact credit prices vary dynamically by platform/tier/resolution and are governed by the Coordinator.)*

---

## 1. Verified Model Profiles (Capabilities, Popular Use Cases & Watch-Outs)

### A. Google Veo 3.1 (`Lite` / `Fast` / `Quality`)
- **Tiers & Relative Cost:** `Lite` (budget/high-volume drafts & social), `Fast` (speed + fidelity balance for testing motion paths), `Quality` (flagship hero shots, 4K, sharpest consistency; ~6x `Lite` credit cost).
- **Duration & Cadence:** `4, 6, or 8s` (24fps); **`8s` required** when using `first_frame` + `last_frame`, `reference_images`, or `Extend` (`+7s` hops).
- **Conditioning Modes:**
  - **`reference_images` ("Ingredients"):** Up to **3 reference images** (character + prop + background/style) blended into one `8s` scene.
  - **`start_end_frames`:** Precision Start + End Frame control.
  - *(In Flow Composer, `reference_images` and `first_frame`/`last_frame` are mutually exclusive.)*
- **Native Audio:** Always-on native dialogue (~120ms lip-sync), SFX, and ambience. When using external V.O., prompt quiet/dry acoustics or strip audio in assembly.
- **Popular Use Cases:** Talking heads & precision lip-sync dialogue, AI filmmaking with native sound, product catalog/demo shots (`Ingredients`), seamless loops & smooth continuous `First -> Last Frame` transitions, and A/B prototyping (`Lite`).
- **Watch-Outs:** Avoid jarring narrative teleports between `First` and `Last` frames (works best for smooth/continuous motion); capped at `8s` per base clip.

### B. Google Gemini Omni Flash (`1.1` / `1.2`)
- **Tiers & Relative Cost:** `360p` drafts cost ~1/3 of `720p`; `Omni 1.2 Flash` is ~30% cheaper per second than `1.1` while upgrading physics, continuity, and reference adherence (upscalable to `1080p`/`4K` on supported tiers).
- **Duration & Cadence:** `Omni 1.1 Flash` up to **`10s`**; `Omni 1.2 Flash` up to **`15s`** native (plus **Omni Extend** for sequence continuation).
- **Conditioning Modes (Primary Strength = Multimodal References):**
  - **`reference_images` ("Ingredients"):** Used heavily with **up to 6 reference images** (characters, style boards, props, locations) to lock multi-shot identity **without** always needing Start/End frames.
  - **Video References & Conversational Editing (`1.2`):** Supports **video-to-video inputs / video references** and multi-turn conversational edits (e.g., relight, swap props, shift angle) without regenerating from scratch.
  - **`start_end_frames` / `start_frame_only`:** Also supported for locked endpoints and UI/2D state transforms.
- **Native Audio:** Synchronized SFX, ambience, and speech (`1.2` improves multi-speaker routing & lip-sync).
- **Popular Use Cases:** Multi-reference character/brand consistency (`<=6` refs) without rigid End Frames, `10–15s` multi-beat acting & dialogue (`1.2`), conversational video-to-video edits & relighting, fast `360p` prototyping, `720p` 2D/UI state transitions, and seamless **Omni Extend** continuations.
- **Watch-Outs:** On `1.1`, extended shots can suffer occasional jump cuts or lower reference adherence (prefer `1.2` for `>8s` or multi-ref shots). Omit wide `@loc_*` on tight shots (`plate_scope`) to prevent camera-angle cloning.

### C. ByteDance Seedance (`2.0`)
- **Duration & Cadence:** Up to **`15s`** standalone clip generation; chainable by feeding prior clips back as references.
- **Conditioning Modes (Multimodal `@-tag` Leader):**
  - Up to **9 images + 3 videos + 3 audio clips** in a single call using `@Image1` / `@Video1` syntax, plus `first/last` frame guidance.
- **Native Audio:** Native audio inputs (`<=3` clips) + synchronized soundscapes/dialogue.
- **Popular Use Cases:** Reference-heavy multi-asset continuity (`9` images + `3` videos + `3` audio), granular camera vector steering (pans, tracking, push-ins), smooth stylized/2D animation motion & action physics, and carrying camera/atmospheric continuity from prior video clips.
- **Watch-Outs:** Multimodal `@-refs` and strict `first/last` frame interpolation are typically separate modes.

### D. Kling (`3.0 Omni` / `4.5 Preview` via Higgsfield)
- **Kling 4.5 Preview (`kling-4.5-preview`, Higgsfield):**
  - **Tiers & Relative Cost:** `480p` draft (`draft: true`, ~`1 credit/s`) → `1080p` upscale via `draft_job_id` only for approved takes.
  - **Duration & Cadence:** **`3s` to `45s`** continuous (`ONE TAKE`) or multi-cut (`CUTS` / `MONTAGE`) in a single generation.
  - **Conditioning Modes:** Up to **`10` reference pictures** (`<<<image_1>>>..<<<image_10>>>`, e.g., character sheets + place plate + 3–4 style/impact keyframes) **OR** `first_frame` + `last_frame` (mutually exclusive). Supports `prompt_mode: "precision"` (strict script adherence) and `"director"` (expanded action/camera choreography).
  - **Native Audio:** Synchronized voices, SFX, and optional music (explicitly lock `"No music."` when using an external score; speech paced at `<= 2.0` words/s).
  - **Popular Use Cases:** Long-form `15–45s` anime/stylized action fights (`action-fight` recipe), multi-cut dialogue/story sequences in one take, reference-heavy ensembles (`<=10` refs), and cheap `480p` multi-take exploration before `1080p` finalization.
  - **Watch-Outs:** Requires deterministic pre-flight validation (`cli.py preflight`) to prevent timeline gaps/overlaps and speech rushing; safety filter may block aggressive combat wording unless framed as fantasy/family-friendly.
- **Kling 3.0 / 3.0 Omni:**
  - **Duration & Cadence:** Up to **`15s`** standalone clips.
  - **Conditioning Modes:** **Elements UI** (`<=7` multi-angle refs), **Custom Storyboard Mode** (`<=6` per-shot prompts), **Start/End Frame Interpolation**, and **Video-to-Video Motion Transfer**.
  - **Native Audio:** Full synchronized dialogue/SFX/lip-sync with explicit **Native Audio On/Off** control.
  - **Watch-Outs:** Can add unwanted camera drama to static shots unless the camera is explicitly locked down.

---

## 2. Popular Use-Case Decision Matrix

| Use Case / Shot Type | 1st Choice (If Allowlisted) | 2nd Choice (If Allowlisted) | Recommended Conditioning |
| :--- | :--- | :--- | :--- |
| **Multi-Ref Character/Scene Consistency (No End Frame Needed)** | `omni-1.2` (`<=6` refs) | `seedance-2.0` (`<=9` imgs) / `veo-3.1` (`<=3` refs) | `reference_images` |
| **Video-to-Video Reference, Relight, or Conversational Edit** | `omni-1.2` | `seedance-2.0` (`<=3` vid refs) | `video_ref` / `edit` |
| **Talking Head & Precision Lip-Sync (`<=8s`)** | `veo-3.1` | `omni-1.2` | `reference_images` or `start_end_frames` |
| **Extended Acting / Multi-Beat Dialogue (`10–15s`)** | `omni-1.2` | `kling-3.0-omni` / `seedance-2.0` | `reference_images` |
| **UI / 2D State Transform or Seamless Loop (`Frame 0 -> Frame N`)** | `omni-1.1-flash` / `omni-1.2` | `veo-3.1` (`Lite`/`Quality`) | `start_end_frames` |
| **Stylized / Animated Rig Motion & Camera Steering** | `seedance-2.0` | `omni-1.2` / `veo-3.1` | `reference_images` or `start_end_frames` |
| **Multi-Cut Sequence / Shot-Reverse-Shot in 1 Generation** | `kling-4.5-preview` (`3–45s`, `CUTS`) | `kling-3.0-omni` (Storyboard) / `omni-1.2` | `reference_images` / `storyboard` |
| **Long-Form Action Fight / Sakuga Choreography (`15–45s`)** | `kling-4.5-preview` (`<=10` refs, `480p` draft → `1080p`) | `omni-1.2` (`<=15s` micro-shots) / `seedance-2.0` | `reference_images` (`precision`/`director`) |
| **High-Velocity Action & Motion Transfer** | `kling-4.5-preview` / `kling-3.0-omni` | `seedance-2.0` | `reference_images` / `video_ref` |
| **In-Scene Typography / Commercial Product Ad** | `kling-3.0-omni` | `veo-3.1` (`Quality` / `Ingredients`) | `Elements` / `reference_images` |
| **Fast Cheap Drafts / Motion-Path Testing** | `omni-1.1-flash` (`360p`) / `veo-3.1-lite` | `omni-1.2` | `start_end_frames` / `reference_images` |

---

## 3. How to Extend This Guidebook
When adding a new video model to `model_registry.json`:
1. Add its **Model Profile** under `§1` (Tiers/Relative Cost, Duration, Conditioning Modes & Ref Caps, Native Audio, Popular Use Cases, Watch-Outs).
2. Add or update rows in `§2` where it is a 1st or 2nd choice.
3. Keep model-specific prompt syntax in `video-prompting_<model_group>/SKILL.md` and API/MCP dispatch in `exec_<provider>/SKILL.md`.
