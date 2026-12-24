# OpenFrame Animation Harness — Shot & Sequence Recipes (`recipes/`)

This directory holds **model-agnostic, genre- and choreography-specific production recipes** that `cinematographer` Pass A can activate via **`skills/shot-recipe-router/SKILL.md`** for a single shot or a multi-shot sequence.

When no recipe matches a scene or shot, the pipeline falls back cleanly to the standard **`shot-transition-planner` + `generative-film-craft` + active `video-prompting_<model_group>`** flow.

---

## Recipe File Contract

Every recipe file (`recipes/<recipe-id>.md`) must begin with YAML frontmatter so `shot-recipe-router` can match it deterministically:

```yaml
---
id: action-fight
name: High-Velocity Action & Fight Choreography
scope: [single_shot, multi_shot, sequence]
triggers:
  - fight
  - duel
  - combat
  - boss battle
  - power-up
  - sakuga
compatible_models: [kling-4.5-preview, omni-1.2, veo-3.1, seedance-2.0]
preferred_take_shapes: [ONE_TAKE, CUTS]
optional_art_assets: [character_action_sheet_3zone]
---
```

### Required Sections Inside Each Recipe
1. **When to Activate / When to Skip:** Clear dramatic criteria so the router avoids false positives.
2. **Core Craft & Choreography Rules:** Model-agnostic rhythm, staging, camera, lighting, VFX, and audio rules.
3. **Model Adaptation Matrix:** How to execute the recipe on long-window models (`kling-4.5-preview` up to 45s) vs. short/medium-window models (`omni-1.2` <=15s, `veo-3.1` 8s, `seedance-2.0` <=15s).
4. **Optional Art / Asset Handoffs:** Any special character sheet panels or prop states to request from `art_director`.

---

## Available Recipes

| Recipe ID | File | Scope | Best For |
| :--- | :--- | :--- | :--- |
| `action-fight` | [`action-fight.md`](action-fight.md) | `single_shot`, `multi_shot`, `sequence` | Duels, boss fights, power-ups, sakuga kinetic bursts |
| `everyday-kinetic` | [`everyday-kinetic.md`](everyday-kinetic.md) | `single_shot`, `multi_shot`, `sequence` | Real-life / slice-of-life stories elevated with hero-object framing and calm-vs-sakuga contrast |
