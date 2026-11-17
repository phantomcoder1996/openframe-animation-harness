---
name: production-packager
description: Assemble, validate, and export the complete animation production directory. Verifies schema conformance, ensures no shot exceeds the 10-second limit, checks Google Flow @tag linkages, and compiles both human copy-pasteable prompt cards and machine-readable JSON manifests.
---

# Production Packaging & Conforming Skill

This skill organizes, programmatically validates, and exports the final generative animation package into a clean, serialized production studio folder.


## 1. Production Package Directory Architecture

```
[Output Production Directory]
├── 00_story_and_screenplay/
│   ├── narrative_treatment.md         # Refined story arc, themes, and dramatic stakes
│   ├── scene_breakdown.md             # Sequential scene overview with emotional polarities
│   └── full_screenplay.txt            # Complete script with dialogue and blocking
├── 01_asset_locking/
│   ├── asset_registry.json            # Master asset database with Google Flow @tags
│   ├── world_state_timeline.json      # Dynamic entity state tracker across scenes (CANVAS)
│   ├── characters/                    # 4-view turnaround prompts per character
│   ├── locations/                     # Master location plate prompts (Wide master, reverse, zones)
│   └── props/                         # 4-angle hero prop reference prompts
├── 02_storyboard_previs/
│   └── storyboard_sheet_prompt.txt    # 16-panel composite visual storyboard prompt
├── 03_production_prompts/
│   ├── Scene_01/
│   │   ├── scene_manifest.json        # Formal machine schema with shot metadata
│   │   ├── SHOT_001_veo_3.1.txt       # Copy-pasteable Veo 3.1 prompt card
│   │   ├── SHOT_002_gemini_omni.txt   # Copy-pasteable Gemini Omni Flash prompt card
│   │   └── compound_timestamp_veo.txt # (Optional) Multi-shot compound timestamp prompt
│   └── Scene_02/ ...
├── 04_audio_and_post/
│   ├── audio_stems_manifest.json      # 4-stem soundstage breakdown (DX, AMB, SFX, MX)
│   ├── dialogue_tracks.txt            # Voice delivery notes and line timing
│   └── post_conform_guide.md          # NLE assembly, J/L-cuts, LUT timing, neural upscaling
└── PRODUCTION_BIBLE.md                # Master production guide and step-by-step rendering roadmap
```

## 2. Deterministic Validation & Conformance Checklist

Before finalizing any production package, execute programmatic validation via the deterministic toolkit:

```bash
python -m tools.studio_toolkit.cli validate project_master.json
```

The validator verifies:
1. **The 10-Second Ceiling**: Every individual shot duration must be $\le 10.0$ seconds. Shots exceeding 10s are rejected.
2. **Google Flow Tag Hygiene**: Every registered character, location, and hero prop must possess a valid `@tag` handle starting with `@`.
3. **Conditioning Integrity**: In shot manifests, every referenced asset handle must match an asset in `asset_registry.json`.
4. **Engine-Specific Prompt Schema**:
   - Veo 3.1 shots must implement the ordered formula (`[Subject & Action] + [Shot & Camera]...`) or `veo_interpolation_prompt` with dialogue inside the timeline.
   - Gemini Omni Flash shots must include structured keys (`goal`, `input_roles`, `scene`, `motion`, `constraints`).
   - All prompts must pass the `generative-film-craft` pre-flight checklist (positive-only phrasing, one camera move, renderable actions, dialogue in timeline).
5. **Transition Metadata**: Non-final shots must declare cut types (`continuous_take` vs `deliberate_cut`, Cut-on-Action, Shot-Reverse-Shot, Motivated Cutaway) and audio offsets.

## 3. Package Export Execution

Once validated, compile the master package to disk:

```bash
python -m tools.studio_toolkit.cli export project_master.json ./output_production_studio
```

---

## 4. Google Flow MCP Packaging & Media Sync (`flow_*`)

When producing media through the `flow` MCP server:
1. **Session & Asset Inventory (Free First, Paid Last)**: Call `flow_status` first, then `flow_assets` and `flow_characters` (or `flow_new_project` when starting fresh) to keep Flow project state aligned with `asset_registry.json`. Lock all characters, locations, props, and keyframes as 0-credit stills before spending video credits.
2. **Batch Scene Planning & Download Without Paying Twice**: Send scenes together in one `flow_generate` call so `scene-01…N` numbering and `chain_previous` / `reference_previous` work cleanly. If a clip or still finished in Flow without landing locally, retrieve it via `flow_download` (free, including 1080p/2K upscales).
3. **Frame-by-Frame QA Before Assembly**: Inspect every rendered video clip frame by frame at ~8 fps (glitches and morphs happen mid-motion, not on the first/last frame). Never sign off from thumbnails alone.
4. **Final Assembly & Captions**: Stitch the validated shot sequence with `flow_assemble` (matching `loudness`, `duck_music`, B-roll `inserts`, and `trims` that prevent `0.03–0.05s` audio overhang). Transcribe with `flow_transcribe`, manually verify names and word splits with the user, and burn styled captions / export `.srt` with `flow_captions`.
5. **Link Output Media to RAG**: Register downloaded files from `~/flow-mcp-out/<project>/` into `movie_memory.db` using `cli.py db-link-media`.
