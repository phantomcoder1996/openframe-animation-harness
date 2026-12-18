# Movie Continuity RAG Database Schema (`movie_memory.db`)

SQLite schema implemented by [`memory_db.py`](../tools/studio_toolkit/memory_db.py) with `PRAGMA foreign_keys = ON`.  
All media tables use provider-agnostic columns (`provider`, `model`, `prompt`, `provider_prompt`, `provider_handle`, `asset_tag`, `metadata_json`) so any generation backend (`google_flow`, `google_tts`, `higgsfield`, `fish_audio`, `elevenlabs`, `local`, etc.) can be stored uniformly.

## ER Diagram

```mermaid
erDiagram
    scenes ||--o{ shots : "1 scene has many shots"
    shots ||--o{ image_shots : "1 shot has many frame/image rows"
    shots ||--o{ video_shots : "1 shot has many video take rows"
    shots ||--o{ audio_shots : "1 shot has many audio stem/TTS rows"
    shots ||--o{ signals : "1 shot has many pending agent signals"
    shots ||--o{ shot_assets : "1 shot uses many assets"
    assets ||--o{ shot_assets : "referenced by shots"
    image_shots ||--o{ image_shot_references : "anchored/conditioned on assets or frame_0"
    assets ||--o{ image_shot_references : "referenced by image takes"
    image_shots ||--o{ video_shot_references : "referenced by video takes"
    assets ||--o{ video_shot_references : "referenced by video takes"
    video_shots ||--o{ video_shot_references : "uses image_shots or assets"

    scenes {
        TEXT scene_id PK
        TEXT narrative_title
        TEXT updated_at
    }

    shots {
        TEXT shot_id PK
        TEXT scene_id FK
        INTEGER shot_number
        TEXT shot_type
        TEXT location_tag
        TEXT lighting_vector
        TEXT camera_angle
        TEXT focal_length
        TEXT camera_motion
        REAL duration_seconds
        TEXT character_tags_json
        TEXT prop_tags_json
        TEXT chained_from_shot_id
        TEXT transition_json
        TEXT approval_status
        TEXT review_note
        TEXT searchable_text
        TEXT updated_at
    }

    image_shots {
        INTEGER id PK
        TEXT shot_id FK
        TEXT frame_role
        INTEGER take_number
        TEXT provider
        TEXT model
        TEXT prompt
        TEXT provider_prompt
        TEXT image_path
        TEXT provider_handle
        INTEGER anchor_image_shot_id FK
        INTEGER credits
        REAL cost_usd
        TEXT approval_status
        TEXT review_note
        TEXT metadata_json
        TEXT created_at
    }

    video_shots {
        INTEGER id PK
        TEXT shot_id FK
        INTEGER take_number
        TEXT provider
        TEXT model
        TEXT conditioning_mode
        TEXT prompt
        TEXT provider_prompt
        TEXT video_path
        TEXT provider_handle
        INTEGER first_image_shot_id FK
        INTEGER last_image_shot_id FK
        TEXT first_frame_path
        TEXT last_frame_path
        INTEGER credits
        REAL cost_usd
        TEXT approval_status
        TEXT review_note
        TEXT metadata_json
        TEXT created_at
    }

    video_shot_references {
        INTEGER id PK
        INTEGER video_shot_id FK
        TEXT input_role
        INTEGER image_shot_id FK
        TEXT asset_id FK
    }

    image_shot_references {
        INTEGER id PK
        INTEGER image_shot_id FK
        TEXT input_role
        INTEGER ref_image_shot_id FK
        TEXT asset_id FK
    }

    shot_assets {
        INTEGER id PK
        TEXT shot_id FK
        TEXT asset_id FK
        TEXT role
    }

    audio_shots {
        INTEGER id PK
        TEXT shot_id FK
        TEXT stem_type
        TEXT language
        INTEGER take_number
        TEXT provider
        TEXT model
        TEXT prompt
        TEXT provider_prompt
        TEXT audio_path
        INTEGER has_audio
        TEXT provider_handle
        INTEGER credits
        REAL cost_usd
        TEXT approval_status
        TEXT review_note
        TEXT metadata_json
        TEXT created_at
    }

    signals {
        INTEGER id PK
        TEXT scene_id
        TEXT shot_id FK
        TEXT target_table
        TEXT target_id
        TEXT signal_type
        TEXT instruction
        TEXT created_at
    }

    assets {
        TEXT asset_id PK
        TEXT asset_tag
        TEXT category
        TEXT name
        TEXT appearance_state
        TEXT description
        TEXT locking_prompt
        TEXT provider
        TEXT provider_handle
        TEXT media_uri
        TEXT extra_json
        TEXT approval_status
        TEXT review_note
        TEXT rejected_takes_json
        TEXT updated_at
    }
```

## Relationships & Cascade Rules

- **`scenes` → `shots`**: `shots.scene_id` references `scenes(scene_id) ON DELETE CASCADE`.
- **`shots` → `signals`**: `signals.shot_id` is a nullable FK referencing `shots(shot_id) ON DELETE CASCADE` for human-to-agent regeneration/modification instructions. Agents query `signals` (and `db-dependents`) before generation and delete executed signals via `db-signal-done`.
- **`video_shots` → `image_shots`**: `first_image_shot_id` and `last_image_shot_id` are nullable FKs referencing `image_shots(id) ON DELETE SET NULL` for `start_end_frames` conditioning.
- **`video_shot_references`**: Junction table linking a `video_shots(id)` row (`ON DELETE CASCADE`) to any number of `image_shots(id)` and/or `assets(asset_id)` rows (`ON DELETE CASCADE`) with `input_role` (`first_frame | last_frame | reference_image | character_ref | location_plate | prop_ref`).
- **`image_shot_references` & `image_shots.anchor_image_shot_id`**: FK links from `frame_N` to `frame_0` (`anchor_image_shot_id`) and from `image_shots(id)` to referenced `assets(asset_id)` / `image_shots(id)` (`ON DELETE CASCADE`).
- **`shot_assets`**: Junction table linking `shots(shot_id)` to `assets(asset_id)` (`ON DELETE CASCADE`) by FK ID so `db-dependents` resolves asset → shot/image/video dependencies strictly by ID.

## Take slots and canonical media

SQLite view `media_take_slots` defines the identities shared by Studio, costs and exports:

| Table | Independent slot |
| --- | --- |
| `asset_takes` | `asset_id` |
| `image_shots` | `shot_id`, `frame_role` |
| `video_shots` | `shot_id` |
| `audio_shots` | `shot_id`, uppercase `stem_type`, lowercase `language`, `cue_id` |

`asset_takes` retains each asset generation's take number, provider, model, prompt,
media URI, handle, credits, approval, review note and metadata, with an `asset_id`
foreign key to `assets`.

`canonical_media_takes` selects one row per slot: highest numbered **locked** take,
otherwise highest numbered **approved** take, using row ID as a deterministic
tie-breaker. Empty media paths are never canonical. Pending/rejected takes and
unrecorded dialogue placeholders remain history, not approved playback.
Unique indexes protect take numbers, media paths and one lock per slot.

`db-query` returns `slot_key` and `is_canonical` on every take, along with a
`consistency` audit. Studio must consume those flags rather than infer identity,
approval or version numbers from filenames. Scene suffixes such as `SCENE_03B`
are valid identities. A filename's `__take7` need not equal its database take number.

Dialogue languages and distinct SFX/MX/AMB cue IDs are independent slots, not
retries of one another. Credit totals include asset takes; effective spend follows
the same canonical row across provider/model rollups. A prompt-only audio
placeholder does not count as a generated retry.

`db-repair --dry-run` previews structural repairs without changing rows.
Applied repairs use a SQLite backup, preserve historical rows and approvals,
and normalize verified legacy project-prefixed paths. Missing historical prompts
or generation references are reported as provenance warnings, never reconstructed
from a newer shot plan or guessed from current canonical frames.
