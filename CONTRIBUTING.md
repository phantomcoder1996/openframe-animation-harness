# Contributing to OpenFrame Animation Harness

Thank you for contributing to **`openframe-animation-harness`**! This guide explains how the plugin is structured, the naming conventions to follow, and how to extend it with new models, skills, or agents.

---

## 1. Architecture Overview

```text
openframe-animation-harness/
├── plugin.json                # Plugin manifest (name, version, keywords, logo)
├── model_registry.json        # Central routing table: model -> prompt_skills + execution_skill
├── rules/AGENTS.md            # Coordinator orchestration rules & 5-stage pipeline
├── agents/                    # 8 specialized subagent personas (snake_case.md)
├── skills/                    # Modular prompting, locking, guidebook & execution skills
├── templates/                 # Universal image & video prompt templates
├── tools/studio_toolkit/      # Python CLI & SQLite Continuity RAG DB (movie_memory.db)
└── docs/                      # Schema & architecture docs
```

---

## 2. Naming Conventions

Consistent naming lets the Coordinator and `model_registry.json` auto-discover and route skills cleanly:

| Component | Convention | Examples |
| :--- | :--- | :--- |
| **Agents** (`agents/`) | `snake_case.md` | `art_director.md`, `cinematographer.md`, `keyframe_artist.md` |
| **Base Skills** (`skills/`) | `kebab-case/SKILL.md` | `character-locking`, `shot-transition-planner`, `tts-prompting` |
| **Guidebook Skills** (`skills/`) | `guidebook-<modality>/SKILL.md` | `guidebook-imagegen`, `guidebook-videogen` |
| **Derived Prompting Skills** (`skills/`) | `<base>_<model-group>/SKILL.md` | `character-locking_nanobanana`, `video-prompting_veo-omni`, `tts-prompting_fish-audio` |
| **Execution Skills** (`skills/`) | `exec-<provider>/SKILL.md` | `exec-google-flow`, `exec-google-tts`, `exec-fish-audio`, `exec-elevenlabs` |
| **Templates** (`templates/<modality>/`) | `NN_<name>.template.md` | `01_character_turnaround_4view.template.md` |
| **Toolkit** (`tools/studio_toolkit/`) | `snake_case.py` | `cli.py`, `memory_db.py`, `validator.py`, `exporter.py` |

> [!NOTE]
> Every `SKILL.md` must include YAML frontmatter with `name:` (matching its folder name exactly) and `description:`.

---

## 3. How to Add Functionality

### A. Add a New Model to an Existing Provider
1. Open [`model_registry.json`](model_registry.json) and add an entry under `"models"`:
   - Set `"modality"` (`"image"`, `"video"`, or `"audio"`), `"model_group"`, `"prompt_skills"`, `"execution_skill"`, and `"mcp_server"`.
   - Include model constraints (`max_refs`, `max_duration_sec`, `discrete_durations_sec`, `conditioning_modes`, `locked_speed`).
2. Update the corresponding guidebook (`skills/guidebook-imagegen/SKILL.md` or `skills/guidebook-videogen/SKILL.md`) with the new model's strengths, limits, and cost tier.

### B. Add a Derived Prompting Skill (`<base>_<model-group>`)
1. Create `skills/<base>_<model-group>/SKILL.md`.
2. Extend the base skill (never duplicate base craft rules—only specify model-group formatting, limits, and syntax).
3. Reference the new skill in `model_registry.json` under `"prompt_skills"`.
4. **Zero API Calls:** Prompting skills must never execute MCP/REST calls directly; execution belongs strictly to `exec-*` skills.

### C. Add a New Execution Provider (`exec-<provider>`)
1. Create `skills/exec-<provider>/SKILL.md` with YAML frontmatter `name: exec-<provider>`.
2. Document:
   - Required MCP server or REST/CLI endpoint and environment variables (add any new env vars to `.env.example`).
   - Pre-flight `cli.py db-signals` check, verbatim prompt dispatch, post-generation `cli.py db-link-media` (for image/video/asset) or `cli.py db-record-audio` (for `DX`/`SFX`/`MX`/`AMB` audio) registration with `--provider`, `--model`, `--provider-handle`, `--credits`, and exact `--prompt`, plus `cli.py db-signal-done`.
3. Register models using `"execution_skill": "exec-<provider>"` in `model_registry.json`.

### D. Add or Extend an Agent
1. Create or edit `agents/<role_name>.md` (`snake_case`).
2. Specify the agent's responsibilities, which skills it loads, what files it saves under `<project>/prompts/`, and its handoff contract.
3. Add the agent to the roster table in `rules/AGENTS.md`.

---

## 4. Core Rules to Follow

1. **The Iron Law (Zero Ad-Hoc Prompts):** The Coordinator never invents or rewrites prompts inline. Always route prompt creation/fixes to the owning agent and execute the verbatim saved prompt.
2. **`movie_memory.db` as Single Source of Truth:** All asset locks, takes, credits, and regeneration signals live in `<project>/movie_memory.db`. Never reintroduce `STUDIO_TRUTH.json` or a duplicate `project_master.json` (`validate --db` and `export --db` operate directly on SQLite).
3. **Provider-Agnostic Schema & Handles:** Always use `asset_tag` (`@char_*`, `@loc_*`, `@prop_*`, `@voice_*`) and `provider` + `provider_handle` in manifests, skills, and DB calls—never tie core schemas or CLI contracts to a single provider (`flow_handle` / `flow_tag`).
4. **Modality-Accurate DB Registration:** Use `db-link-media` for `image_shots`, `video_shots`, and `assets`, and `db-record-audio` for `audio_shots`. Always pass the exact prompt, `--provider`, `--model`, `--provider-handle`, and `--credits` that produced the take, and never pass keyframe/take filenames as `--shot-id`.
5. **Keep the Plugin Project-Agnostic:** Never hardcode character names, project folder names, or single-language assumptions into agents, skills, or `tools/studio_toolkit/`.
6. **Git & Secret Hygiene:** Never commit `.env`, `*.env`, `movie_memory.db`, `.DS_Store`, `__pycache__/`, or binary media (`*.mp4`, `*.wav`, `*.jpeg`, `*.png`) from test projects.
7. **Conventional Commits:** Use scoped Conventional Commits (e.g., `feat(skills): add exec-runway provider`, `fix(toolkit): handle empty shot refs`).

---

## 5. Pre-PR Verification Checklist

- [ ] `model_registry.json` and `plugin.json` are valid JSON, and every referenced skill folder exists in `skills/`.
- [ ] `python3 tools/studio_toolkit/cli.py --help` runs without errors.
- [ ] No hardcoded project names, personal paths, or secrets appear in any modified file.
