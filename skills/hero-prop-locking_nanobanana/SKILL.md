---
name: hero-prop-locking_nanobanana
description: Derived hero-prop-locking prompting rules for Google Nano Banana (2.1 / Pro / 2 Lite). Extends hero-prop-locking for 4-view isolated prop sheets, inert-vs-active states, and readable UI/icon metaphors (zero API calls).
---

# Hero Prop Locking — Nano Banana (`2.1` / `Pro` / `2 Lite`)

Extends base `hero-prop-locking` for the **Nano Banana** image model group. Execution is handled separately by `exec-google-flow`.

## Model-Specific Rules
1. **4-View Isolated Prop Sheet (`16:9`):**
   - Prompt 4 orthographic angles (front, side, 3/4, top/detail) on a **plain neutral grey studio backdrop** with zero hands or characters touching the prop.
2. **UI & Screen Props (Audience-Readable Metaphors):**
   - For monitors, laptops, or phones, describe **visual UI icons/metaphors** (e.g., split terminal panes with a coding-bot icon and a coral-red error X / warning triangle, or a green `APPROVED` badge) rather than tiny illegible paragraphs.
   - Use **`Nano Banana Pro`** if crisp in-world UI text (`COST: $12.00`, `PR #304`) is essential.
3. **Inert vs. Active States:**
   - Specify exact orientation (e.g., upright mug, upright water bottle with black loop cap at top) so downstream keyframes never flip or fuse props into character anatomy.
4. **Clean Composer Prose:**
   - Keep `[FLOW COMPOSER PROMPT]` free of `#hex`, `@tags`, and `[brackets]`.
