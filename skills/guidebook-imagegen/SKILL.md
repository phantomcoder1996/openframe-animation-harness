---
name: guidebook-imagegen
description: Comprehensive, extensible image model selection guidebook for art_director and keyframe_artist. Verified against community & official capabilities (Nano Banana 2.1/Pro, FLUX Kontext/2/3, Seedream 4.5/5.0 Pro, Imagen 3) covering reference limits, character consistency, Delta-Edit/inpainting, text/UI rendering, and popular use cases.
---

# Image Generation Model Selection Guidebook (`guidebook-imagegen`)

Use this guidebook when selecting an image model for **asset locking (`art_director`)** and **shot keyframes (`keyframe_artist`)**.

> [!IMPORTANT]
> **Project Allowlist Gate:** Never select an image model that is not enabled in **`SERIES_BIBLE.md`'s Project Model Allowlist**. Filter this guidebook to the project's allowlisted image models, check exact runtime caps in `model_registry.json`, then pick the best fit per asset or keyframe.

---

## 1. Verified Model Profiles (Capabilities, Popular Use Cases & Watch-Outs)

### A. Google Nano Banana (`2.1` / `Pro`)
- **Relative Speed & Tier:** `2.1` (fast, default 0-credit stills in Flow); `Pro` (higher detail for complex anatomy, intricate textures, or multi-panel sheets).
- **Reference & Editing Strengths:** Strong multi-image fusion (`<=3` `asset:<title>` refs in Flow Composer) and top-tier **conversational Delta-Edits** (ideal for `Frame N` anchored on `Frame 0`, changing only pose/camera/UI digits while keeping background geometry locked).
- **Text / UI Rendering:** Reliable text placement for comic panels, UI badges (`COST: $12.00`), and infographics when given explicit quoted text.
- **Popular Use Cases:** 4-view character/prop turnarounds, empty Master Location Plates, `Frame 0` Multi-Image Fusion, `Frame N` Delta-Edits anchored on `Frame 0`, and day-to-night lighting variants.
- **Watch-Outs:** Clones wide `@loc_*` framing on tight shots unless `plate_scope` omits the wide plate; requires explicit replacement digits/text in `Frame N` prompts or it will keep `Frame 0`'s text unchanged.

### B. FLUX (`Kontext` / `FLUX.2` / `FLUX.3`)
- **Reference & Editing Strengths:** Industry leader for **in-context character identity retention** (~90–95% retention) and localized/global edits without artifacts. Supports stacking **up to 10+ reference images** (separating character, style, and layout references on native/API runners).
- **Text / UI Rendering:** Clean short phrases and signage.
- **Popular Use Cases:** Multi-character scenes needing >3 simultaneous reference inputs, localized outfit/pose/background swaps (`Kontext`), and photorealistic or painterly consistency across long sequences.
- **Watch-Outs:** For dense multi-line UI or non-Latin typography, pair or fall back to `Seedream` or `Nano Banana`.

### C. ByteDance Seedream (`4.5` / `5.0 Pro`)
- **Reference & Editing Strengths:** Strong multi-reference blending for commercial staging, mascot/product mockups, and style transfer.
- **Text / UI Rendering:** **Typographic powerhouse** (~99% spelling accuracy on dense multi-line posters, logos, UI screens, and multi-language text).
- **Popular Use Cases:** Complex in-world UI screens, code terminals, posters, title cards, commercial product mockups, and dense multi-language signage.
- **Watch-Outs:** Less conversational than `Nano Banana` / `FLUX Kontext` for iterative `Frame N` pose deltas.

### D. Google Imagen 3
- **Reference & Editing Strengths:** High structural fidelity and natural photographic lighting.
- **Popular Use Cases:** Photorealistic establishing plates, natural human lighting studies (only when realistic styling is explicitly requested).
- **Watch-Outs:** Less suited for non-realistic 2D stick-figure/anime character turnarounds compared to `Nano Banana` or `FLUX`.

---

## 2. Popular Use-Case Decision Matrix

| Use Case / Image Task | 1st Choice (If Allowlisted) | 2nd Choice (If Allowlisted) | Key Rule |
| :--- | :--- | :--- | :--- |
| **4-View Character Sheet (`16:9`, `#FFFFFF`) / Prop Sheet (`#808080`)** | `nano-banana-2.1` / `nano-banana-pro` | `flux-kontext` | Use `Pro` for intricate faces/top-right circular-arc close-up inset; `2.1` for fast bold-ink 2D. |
| **Empty Master Location Plate & Day/Night Variants** | `nano-banana-2.1` | `flux-2` / `imagen-3` | Generate daylight first, then anchor night variant on daylight plate. |
| **`Frame 0` Multi-Image Fusion (`<=3` refs)** | `nano-banana-2.1` / `nano-banana-pro` | `flux-kontext` | Enforce `plate_scope` (omit wide `@loc_*` on tight shots). |
| **`Frame N` Delta-Edit Anchored on `Frame 0`** | `nano-banana-pro` / `nano-banana-2.1` | `flux-kontext` | Attach `Frame 0` only; state exact changed pose/camera/UI digits. |
| **Dense UI Screens, Posters & Multi-Line Text** | `seedream-5.0-pro` | `nano-banana-pro` | Spell out exact text/digits in quotes. |
| **Heavy Multi-Ref Scene (`>3` refs) / Outfit Swap** | `flux-kontext` / `flux-2` | `seedream-5.0-pro` | Separate character, style, and layout refs cleanly. |

---

## 3. How to Extend This Guidebook
When adding a new image model to `model_registry.json`:
1. Add its **Model Profile** under `§1` (Speed/Tier, Reference & Editing Strengths, Text/UI Rendering, Popular Use Cases, Watch-Outs).
2. Add or update rows in `§2` where it is a 1st or 2nd choice.
3. Keep model-specific prompt syntax in `<base>_<model_group>/SKILL.md` and API/MCP dispatch in `exec_<provider>/SKILL.md`.
