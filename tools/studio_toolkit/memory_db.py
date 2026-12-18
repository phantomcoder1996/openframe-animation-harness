"""
Movie Continuity RAG Database (SQLite + Hybrid TF-IDF Cosine / Keyword / Entity Graph + JSON Mirror).
Normalized relational schema:
  scenes -> shots -> image_shots / video_shots / audio_shots
  video_shot_references -> links video_shots to image_shots and/or assets
Provider-agnostic columns (provider, model, prompt, provider_prompt, provider_handle, metadata_json)
support Google Flow, Higgsfield, Fish Audio, ElevenLabs, local FFmpeg, or any future tool.
Zero external dependencies (Python standard library only).
"""

import json
import math
import re
import sqlite3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "as", "is", "are", "was", "were", "be", "been", "into",
    "that", "this", "it", "its", "his", "her", "their", "our", "through", "over",
    "under", "across", "while", "both", "each", "only", "zero", "frame", "shot"
}


def _tokenize(text: str) -> List[str]:
    if not text:
        return []
    tokens = re.findall(r"@[a-zA-Z0-9_]+|[a-zA-Z0-9#]+", text.lower())
    return [t for t in tokens if len(t) > 1 and t not in STOPWORDS]


def _cosine_similarity(vec_a: Dict[str, float], vec_b: Dict[str, float]) -> float:
    if not vec_a or not vec_b:
        return 0.0
    common = set(vec_a.keys()) & set(vec_b.keys())
    dot = sum(vec_a[k] * vec_b[k] for k in common)
    norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def _format_omni_prompt_text(omni_dict: Dict[str, Any]) -> str:
    if not omni_dict:
        return ""
    lines = []
    for k, v in omni_dict.items():
        if isinstance(v, (dict, list)):
            lines.append(f"[{k.upper()}]: {json.dumps(v, ensure_ascii=False)}")
        else:
            lines.append(f"[{k.upper()}]: {v}")
    return "\n".join(lines)


def _load_model_registry_maps() -> Tuple[Dict[str, str], Dict[str, str]]:
    """Build (compact_alias -> canonical_model, canonical_model -> provider) strictly from model_registry.json."""
    model_lookup: Dict[str, str] = {}
    provider_lookup: Dict[str, str] = {}
    reg_path = Path(__file__).resolve().parents[2] / "model_registry.json"
    if reg_path.exists():
        try:
            data = json.loads(reg_path.read_text(encoding="utf-8"))
            for key, entry in data.get("models", {}).items():
                canonical = str(key)
                compact = re.sub(r"[\s_-]+", "", canonical.lower())
                model_lookup[compact] = canonical
                for alias in entry.get("aliases", []) or []:
                    a_compact = re.sub(r"[\s_-]+", "", str(alias).lower())
                    if a_compact:
                        model_lookup[a_compact] = canonical
                prov = str(entry.get("provider") or "").strip()
                if prov:
                    provider_lookup[canonical] = prov
        except Exception:
            pass
    return model_lookup, provider_lookup


def _normalize_model_name(model: str = "") -> str:
    raw = str(model or "").strip()
    if not raw:
        return ""
    compact = re.sub(r"[\s_-]+", "", raw.lower())
    model_lookup, _ = _load_model_registry_maps()
    return model_lookup.get(compact, raw)


def _infer_provider(model: str = "", explicit_provider: str = "") -> str:
    if explicit_provider:
        return explicit_provider
    canonical = _normalize_model_name(model)
    if not canonical:
        return ""
    _, provider_lookup = _load_model_registry_maps()
    return provider_lookup.get(canonical, "")


class MovieContinuityDB:
    """
    Persistent Movie Continuity RAG Database backed by SQLite3 and mirrored to JSON.
    """

    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.json_mirror_path = self.db_path.with_name(self.db_path.stem + "_db.json")
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _table_columns(self, conn: sqlite3.Connection, table: str) -> set:
        return {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}

    def _table_exists(self, conn: sqlite3.Connection, table: str) -> bool:
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,)
        ).fetchone()
        return row is not None

    def _init_schema(self) -> None:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            needs_legacy_migration = False
            if self._table_exists(conn, "shots"):
                shot_cols = self._table_columns(conn, "shots")
                if "shot_index" in shot_cols or "start_frame_prompt" in shot_cols or not self._table_exists(conn, "image_shots"):
                    needs_legacy_migration = True

            if needs_legacy_migration:
                self._migrate_legacy_schema(conn)
            else:
                self._create_v2_tables(conn)
                self._ensure_v2_columns(conn)
            self._ensure_take_views(conn)
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def _ensure_take_views(conn: sqlite3.Connection) -> None:
        conn.executescript("""
            CREATE VIEW IF NOT EXISTS media_take_slots AS
            SELECT 'image_shots' AS table_name, id AS row_id,
                   shot_id || ':' || frame_role AS slot_key,
                   shot_id, take_number, approval_status, image_path AS media_path
            FROM image_shots
            UNION ALL
            SELECT 'video_shots', id, shot_id, shot_id, take_number, approval_status, video_path
            FROM video_shots
            UNION ALL
            SELECT 'audio_shots', id,
                   shot_id || ':' || UPPER(COALESCE(stem_type, 'DX')) || ':' ||
                   LOWER(COALESCE(language, '')) || ':' || COALESCE(cue_id, ''),
                   shot_id, take_number, approval_status, audio_path
            FROM audio_shots
            UNION ALL
            SELECT 'asset_takes', id, asset_id, NULL, take_number, approval_status, media_uri
            FROM asset_takes;

            CREATE VIEW IF NOT EXISTS canonical_media_takes AS
            SELECT table_name, row_id, slot_key, shot_id, take_number, approval_status, media_path
            FROM (
                SELECT *, ROW_NUMBER() OVER (
                    PARTITION BY table_name, slot_key
                    ORDER BY CASE approval_status WHEN 'locked' THEN 0 ELSE 1 END,
                             take_number DESC, row_id DESC
                ) AS priority
                FROM media_take_slots
                WHERE approval_status IN ('locked', 'approved')
                  AND TRIM(COALESCE(media_path, '')) != ''
            )
            WHERE priority = 1;
        """)

    def _create_v2_tables(self, conn: sqlite3.Connection) -> None:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS assets (
                asset_id TEXT PRIMARY KEY,
                asset_tag TEXT NOT NULL DEFAULT '',
                flow_tag TEXT NOT NULL DEFAULT '',
                category TEXT NOT NULL,
                name TEXT,
                appearance_state TEXT DEFAULT 'default',
                description TEXT,
                locking_prompt TEXT,
                provider TEXT DEFAULT '',
                provider_handle TEXT DEFAULT '',
                media_uri TEXT,
                extra_json TEXT,
                approval_status TEXT DEFAULT 'pending',
                review_note TEXT DEFAULT '',
                rejected_takes_json TEXT DEFAULT '[]',
                updated_at TEXT
            );

            CREATE TABLE IF NOT EXISTS scenes (
                scene_id TEXT PRIMARY KEY,
                narrative_title TEXT,
                updated_at TEXT
            );

            CREATE TABLE IF NOT EXISTS shots (
                shot_id TEXT PRIMARY KEY,
                scene_id TEXT NOT NULL,
                shot_number INTEGER NOT NULL DEFAULT 1,
                shot_type TEXT NOT NULL DEFAULT 'video',
                location_tag TEXT DEFAULT '',
                lighting_vector TEXT DEFAULT '',
                camera_angle TEXT DEFAULT '',
                focal_length TEXT DEFAULT '',
                camera_motion TEXT DEFAULT '',
                duration_seconds REAL,
                character_tags_json TEXT DEFAULT '[]',
                prop_tags_json TEXT DEFAULT '[]',
                chained_from_shot_id TEXT,
                transition_json TEXT DEFAULT '{}',
                approval_status TEXT DEFAULT 'pending',
                review_note TEXT DEFAULT '',
                searchable_text TEXT DEFAULT '',
                updated_at TEXT,
                FOREIGN KEY (scene_id) REFERENCES scenes(scene_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS image_shots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                shot_id TEXT NOT NULL,
                frame_role TEXT NOT NULL DEFAULT 'frame_0',
                take_number INTEGER NOT NULL DEFAULT 1,
                provider TEXT DEFAULT '',
                model TEXT DEFAULT '',
                prompt TEXT DEFAULT '',
                provider_prompt TEXT DEFAULT '',
                image_path TEXT DEFAULT '',
                provider_handle TEXT DEFAULT '',
                anchor_image_shot_id INTEGER,
                credits INTEGER DEFAULT 0,
                cost_usd REAL DEFAULT 0.0,
                approval_status TEXT DEFAULT 'pending',
                review_note TEXT DEFAULT '',
                metadata_json TEXT DEFAULT '{}',
                created_at TEXT,
                FOREIGN KEY (shot_id) REFERENCES shots(shot_id) ON DELETE CASCADE,
                FOREIGN KEY (anchor_image_shot_id) REFERENCES image_shots(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS shot_assets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                shot_id TEXT NOT NULL,
                asset_id TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'reference',
                FOREIGN KEY (shot_id) REFERENCES shots(shot_id) ON DELETE CASCADE,
                FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE,
                UNIQUE(shot_id, asset_id, role)
            );

            CREATE TABLE IF NOT EXISTS image_shot_references (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                image_shot_id INTEGER NOT NULL,
                input_role TEXT NOT NULL DEFAULT 'reference_image',
                ref_image_shot_id INTEGER,
                asset_id TEXT,
                FOREIGN KEY (image_shot_id) REFERENCES image_shots(id) ON DELETE CASCADE,
                FOREIGN KEY (ref_image_shot_id) REFERENCES image_shots(id) ON DELETE CASCADE,
                FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE,
                CHECK ((ref_image_shot_id IS NOT NULL) OR (asset_id IS NOT NULL))
            );

            CREATE TABLE IF NOT EXISTS video_shots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                shot_id TEXT NOT NULL,
                take_number INTEGER NOT NULL DEFAULT 1,
                provider TEXT DEFAULT '',
                model TEXT DEFAULT '',
                conditioning_mode TEXT DEFAULT '',
                prompt TEXT DEFAULT '',
                provider_prompt TEXT DEFAULT '',
                video_path TEXT DEFAULT '',
                provider_handle TEXT DEFAULT '',
                first_image_shot_id INTEGER,
                last_image_shot_id INTEGER,
                first_frame_path TEXT DEFAULT '',
                last_frame_path TEXT DEFAULT '',
                credits INTEGER DEFAULT 0,
                cost_usd REAL DEFAULT 0.0,
                approval_status TEXT DEFAULT 'pending',
                review_note TEXT DEFAULT '',
                metadata_json TEXT DEFAULT '{}',
                created_at TEXT,
                FOREIGN KEY (shot_id) REFERENCES shots(shot_id) ON DELETE CASCADE,
                FOREIGN KEY (first_image_shot_id) REFERENCES image_shots(id) ON DELETE SET NULL,
                FOREIGN KEY (last_image_shot_id) REFERENCES image_shots(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS video_shot_references (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_shot_id INTEGER NOT NULL,
                input_role TEXT NOT NULL DEFAULT 'reference_image',
                image_shot_id INTEGER,
                asset_id TEXT,
                FOREIGN KEY (video_shot_id) REFERENCES video_shots(id) ON DELETE CASCADE,
                FOREIGN KEY (image_shot_id) REFERENCES image_shots(id) ON DELETE CASCADE,
                FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE,
                CHECK ((image_shot_id IS NOT NULL) OR (asset_id IS NOT NULL))
            );

            CREATE TABLE IF NOT EXISTS audio_shots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                shot_id TEXT NOT NULL,
                stem_type TEXT NOT NULL DEFAULT 'DX',
                language TEXT DEFAULT '',
                cue_id TEXT NOT NULL DEFAULT '',
                take_number INTEGER NOT NULL DEFAULT 1,
                provider TEXT DEFAULT '',
                model TEXT DEFAULT '',
                prompt TEXT DEFAULT '',
                provider_prompt TEXT DEFAULT '',
                audio_path TEXT DEFAULT '',
                has_audio INTEGER NOT NULL DEFAULT 0,
                provider_handle TEXT DEFAULT '',
                credits INTEGER DEFAULT 0,
                cost_usd REAL DEFAULT 0.0,
                approval_status TEXT DEFAULT 'pending',
                review_note TEXT DEFAULT '',
                metadata_json TEXT DEFAULT '{}',
                created_at TEXT,
                FOREIGN KEY (shot_id) REFERENCES shots(shot_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS asset_takes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_id TEXT NOT NULL,
                take_number INTEGER NOT NULL DEFAULT 1,
                provider TEXT DEFAULT '',
                model TEXT DEFAULT '',
                prompt TEXT DEFAULT '',
                media_uri TEXT DEFAULT '',
                provider_handle TEXT DEFAULT '',
                credits INTEGER DEFAULT 0,
                cost_usd REAL DEFAULT 0.0,
                approval_status TEXT DEFAULT 'pending',
                review_note TEXT DEFAULT '',
                metadata_json TEXT DEFAULT '{}',
                created_at TEXT,
                FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scene_id TEXT DEFAULT '',
                shot_id TEXT,
                target_table TEXT NOT NULL,
                target_id TEXT NOT NULL,
                signal_type TEXT NOT NULL DEFAULT 'regenerate',
                instruction TEXT DEFAULT '',
                created_at TEXT,
                FOREIGN KEY (shot_id) REFERENCES shots(shot_id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_assets_tag ON assets(asset_tag);
            CREATE INDEX IF NOT EXISTS idx_shots_scene_id ON shots(scene_id);
            CREATE INDEX IF NOT EXISTS idx_shots_location_tag ON shots(location_tag);
            CREATE INDEX IF NOT EXISTS idx_image_shots_shot_id ON image_shots(shot_id);
            CREATE INDEX IF NOT EXISTS idx_video_shots_shot_id ON video_shots(shot_id);
            CREATE INDEX IF NOT EXISTS idx_video_refs_video_id ON video_shot_references(video_shot_id);
            CREATE INDEX IF NOT EXISTS idx_audio_shots_shot_id ON audio_shots(shot_id);
            CREATE INDEX IF NOT EXISTS idx_signals_shot_id ON signals(shot_id);
            """
        )

    def _ensure_v2_columns(self, conn: sqlite3.Connection) -> None:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scene_id TEXT DEFAULT '',
                shot_id TEXT,
                target_table TEXT NOT NULL,
                target_id TEXT NOT NULL,
                signal_type TEXT NOT NULL DEFAULT 'regenerate',
                instruction TEXT DEFAULT '',
                created_at TEXT,
                FOREIGN KEY (shot_id) REFERENCES shots(shot_id) ON DELETE CASCADE
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_signals_shot_id ON signals(shot_id)")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS shot_assets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                shot_id TEXT NOT NULL,
                asset_id TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'reference',
                FOREIGN KEY (shot_id) REFERENCES shots(shot_id) ON DELETE CASCADE,
                FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE,
                UNIQUE(shot_id, asset_id, role)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS image_shot_references (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                image_shot_id INTEGER NOT NULL,
                input_role TEXT NOT NULL DEFAULT 'reference_image',
                ref_image_shot_id INTEGER,
                asset_id TEXT,
                FOREIGN KEY (image_shot_id) REFERENCES image_shots(id) ON DELETE CASCADE,
                FOREIGN KEY (ref_image_shot_id) REFERENCES image_shots(id) ON DELETE CASCADE,
                FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE,
                CHECK ((ref_image_shot_id IS NOT NULL) OR (asset_id IS NOT NULL))
            )
            """
        )
        img_cols = self._table_columns(conn, "image_shots")
        if "anchor_image_shot_id" not in img_cols:
            conn.execute("ALTER TABLE image_shots ADD COLUMN anchor_image_shot_id INTEGER")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_image_shots_anchor ON image_shots(anchor_image_shot_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_shot_assets_shot ON shot_assets(shot_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_shot_assets_asset ON shot_assets(asset_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_image_refs_img_id ON image_shot_references(image_shot_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_image_refs_asset_id ON image_shot_references(asset_id)")
        asset_cols = self._table_columns(conn, "assets")
        for col_name, col_def in [
            ("asset_tag", "TEXT NOT NULL DEFAULT ''"),
            ("provider", "TEXT DEFAULT ''"),
            ("provider_handle", "TEXT DEFAULT ''"),
            ("approval_status", "TEXT DEFAULT 'pending'"),
            ("review_note", "TEXT DEFAULT ''"),
            ("rejected_takes_json", "TEXT DEFAULT '[]'"),
        ]:
            if col_name not in asset_cols:
                conn.execute(f"ALTER TABLE assets ADD COLUMN {col_name} {col_def}")
        if "flow_tag" in asset_cols:
            conn.execute(
                "UPDATE assets SET asset_tag = flow_tag WHERE COALESCE(asset_tag, '') = '' AND COALESCE(flow_tag, '') != ''"
            )
        audio_cols = self._table_columns(conn, "audio_shots")
        if "has_audio" not in audio_cols:
            conn.execute("ALTER TABLE audio_shots ADD COLUMN has_audio INTEGER NOT NULL DEFAULT 0")
            conn.execute(
                "UPDATE audio_shots SET has_audio = CASE WHEN TRIM(COALESCE(audio_path, '')) != '' THEN 1 ELSE 0 END"
            )
        if "cue_id" not in audio_cols:
            conn.execute("ALTER TABLE audio_shots ADD COLUMN cue_id TEXT NOT NULL DEFAULT ''")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS asset_takes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_id TEXT NOT NULL,
                take_number INTEGER NOT NULL DEFAULT 1,
                provider TEXT DEFAULT '',
                model TEXT DEFAULT '',
                prompt TEXT DEFAULT '',
                media_uri TEXT DEFAULT '',
                provider_handle TEXT DEFAULT '',
                credits INTEGER DEFAULT 0,
                cost_usd REAL DEFAULT 0.0,
                approval_status TEXT DEFAULT 'pending',
                review_note TEXT DEFAULT '',
                metadata_json TEXT DEFAULT '{}',
                created_at TEXT,
                FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_asset_takes_asset_id ON asset_takes(asset_id)")
        for tbl in ("image_shots", "video_shots", "audio_shots", "asset_takes"):
            if "cost_usd" not in self._table_columns(conn, tbl):
                conn.execute(f"ALTER TABLE {tbl} ADD COLUMN cost_usd REAL DEFAULT 0.0")
        self._ensure_v2_indexes(conn, strict=False)

    @staticmethod
    def _ensure_v2_indexes(conn: sqlite3.Connection, strict: bool = True) -> None:
        """Create unique slot/path indexes. When strict=False, skip if pre-repair legacy duplicates exist."""
        stmts = [
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_image_slot_take ON image_shots(shot_id, frame_role, take_number)",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_image_path ON image_shots(image_path) WHERE TRIM(COALESCE(image_path, '')) != ''",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_video_slot_take ON video_shots(shot_id, take_number)",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_video_path ON video_shots(video_path) WHERE TRIM(COALESCE(video_path, '')) != ''",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_audio_slot_take ON audio_shots(shot_id, stem_type, COALESCE(language, ''), COALESCE(cue_id, ''), take_number)",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_audio_path ON audio_shots(audio_path) WHERE TRIM(COALESCE(audio_path, '')) != ''",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_asset_take ON asset_takes(asset_id, take_number)",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_image_lock ON image_shots(shot_id, frame_role) WHERE approval_status = 'locked'",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_video_lock ON video_shots(shot_id) WHERE approval_status = 'locked'",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_audio_lock ON audio_shots(shot_id, UPPER(stem_type), LOWER(COALESCE(language, '')), COALESCE(cue_id, '')) WHERE approval_status = 'locked'",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_uq_asset_lock ON asset_takes(asset_id) WHERE approval_status = 'locked'",
        ]
        for sql in stmts:
            try:
                conn.execute(sql)
            except sqlite3.IntegrityError:
                if strict:
                    raise

    def _migrate_legacy_schema(self, conn: sqlite3.Connection) -> None:
        """Migrate legacy flat scenes/shots/scene_shots tables into normalized v2 tables."""
        now = datetime.now(timezone.utc).isoformat()
        conn.execute("PRAGMA foreign_keys = OFF")

        legacy_assets = [dict(r) for r in conn.execute("SELECT * FROM assets").fetchall()] if self._table_exists(conn, "assets") else []
        legacy_scenes = [dict(r) for r in conn.execute("SELECT * FROM scenes").fetchall()] if self._table_exists(conn, "scenes") else []
        legacy_shots = [dict(r) for r in conn.execute("SELECT * FROM shots").fetchall()] if self._table_exists(conn, "shots") else []

        conn.executescript(
            """
            DROP TABLE IF EXISTS scene_shots;
            DROP TABLE IF EXISTS video_shot_references;
            DROP TABLE IF EXISTS video_shots;
            DROP TABLE IF EXISTS image_shots;
            DROP TABLE IF EXISTS audio_shots;
            DROP TABLE IF EXISTS shots;
            DROP TABLE IF EXISTS scenes;
            DROP TABLE IF EXISTS assets;
            """
        )
        self._create_v2_tables(conn)

        for a in legacy_assets:
            tag = a.get("asset_tag") or a.get("flow_tag") or ""
            conn.execute(
                """
                INSERT OR REPLACE INTO assets (
                    asset_id, asset_tag, flow_tag, category, name, appearance_state,
                    description, locking_prompt, provider, provider_handle, media_uri,
                    extra_json, approval_status, review_note, rejected_takes_json, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    a["asset_id"],
                    tag,
                    tag,
                    a.get("category", "character"),
                    a.get("name", a["asset_id"]),
                    a.get("appearance_state", "default"),
                    a.get("description", ""),
                    a.get("locking_prompt", ""),
                    a.get("provider", ""),
                    a.get("provider_handle", ""),
                    a.get("media_uri", ""),
                    a.get("extra_json", "{}"),
                    a.get("approval_status", "pending"),
                    a.get("review_note", ""),
                    a.get("rejected_takes_json", "[]"),
                    a.get("updated_at", now),
                ),
            )

        for sc in legacy_scenes:
            conn.execute(
                "INSERT OR IGNORE INTO scenes (scene_id, narrative_title, updated_at) VALUES (?, ?, ?)",
                (sc["scene_id"], sc.get("narrative_title", sc["scene_id"]), sc.get("updated_at", now)),
            )

        for sh in legacy_shots:
            scene_id = sh.get("scene_id") or "SCENE_01"
            conn.execute(
                "INSERT OR IGNORE INTO scenes (scene_id, narrative_title, updated_at) VALUES (?, ?, ?)",
                (scene_id, scene_id, sh.get("updated_at", now)),
            )
            shot_id = sh["shot_id"]
            shot_num = sh.get("shot_number") or sh.get("shot_index") or 1
            raw_type = (sh.get("shot_type") or "").lower()
            shot_type = "image" if raw_type in ("image", "still") else "video"
            conn.execute(
                """
                INSERT OR REPLACE INTO shots (
                    shot_id, scene_id, shot_number, shot_type, location_tag, lighting_vector,
                    camera_angle, focal_length, camera_motion, duration_seconds,
                    character_tags_json, prop_tags_json, chained_from_shot_id, transition_json,
                    approval_status, review_note, searchable_text, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    shot_id,
                    scene_id,
                    shot_num,
                    shot_type,
                    sh.get("location_tag", ""),
                    sh.get("lighting_vector") or sh.get("lighting_stage") or "",
                    sh.get("camera_angle", ""),
                    sh.get("focal_length", ""),
                    sh.get("camera_motion", ""),
                    sh.get("duration_seconds"),
                    sh.get("character_tags_json", "[]"),
                    sh.get("prop_tags_json", "[]"),
                    sh.get("chained_from_shot_id"),
                    sh.get("transition_json", "{}"),
                    sh.get("approval_status", "pending"),
                    sh.get("review_note", ""),
                    sh.get("searchable_text", ""),
                    sh.get("updated_at", now),
                ),
            )

            first_img_id: Optional[int] = None
            last_img_id: Optional[int] = None
            if sh.get("start_frame_prompt") or sh.get("start_frame_uri"):
                cur = conn.execute(
                    """
                    INSERT INTO image_shots (
                        shot_id, frame_role, take_number, provider, model, prompt, image_path,
                        approval_status, review_note, created_at
                    ) VALUES (?, 'frame_0', 1, ?, '', ?, ?, ?, ?, ?)
                    """,
                    (
                        shot_id,
                        _infer_provider(sh.get("primary_engine", "")),
                        sh.get("start_frame_prompt", ""),
                        sh.get("start_frame_uri", ""),
                        sh.get("approval_status", "pending"),
                        sh.get("review_note", ""),
                        sh.get("updated_at", now),
                    ),
                )
                first_img_id = cur.lastrowid

            if sh.get("end_frame_prompt") or sh.get("end_frame_uri"):
                cur = conn.execute(
                    """
                    INSERT INTO image_shots (
                        shot_id, frame_role, take_number, provider, model, prompt, image_path,
                        approval_status, review_note, created_at
                    ) VALUES (?, 'frame_N', 1, ?, '', ?, ?, ?, ?, ?)
                    """,
                    (
                        shot_id,
                        _infer_provider(sh.get("primary_engine", "")),
                        sh.get("end_frame_prompt", ""),
                        sh.get("end_frame_uri", ""),
                        sh.get("approval_status", "pending"),
                        sh.get("review_note", ""),
                        sh.get("updated_at", now),
                    ),
                )
                last_img_id = cur.lastrowid

            vid_prompt = sh.get("veo_interpolation_prompt") or sh.get("veo_cinematographic_prompt") or sh.get("omni_formatted_prompt") or ""
            vid_path = sh.get("rendered_video_uri") or sh.get("veo_video_uri") or sh.get("omni_video_uri") or ""
            if vid_prompt or vid_path:
                engine = sh.get("primary_engine", "")
                cur = conn.execute(
                    """
                    INSERT INTO video_shots (
                        shot_id, take_number, provider, model, conditioning_mode, prompt, provider_prompt,
                        video_path, first_image_shot_id, last_image_shot_id, first_frame_path, last_frame_path,
                        approval_status, review_note, created_at
                    ) VALUES (?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        shot_id,
                        _infer_provider(engine),
                        engine,
                        "start_end_frames" if (first_img_id or last_img_id) else "reference_images",
                        vid_prompt,
                        sh.get("omni_formatted_prompt", ""),
                        vid_path,
                        first_img_id,
                        last_img_id,
                        sh.get("start_frame_uri", ""),
                        sh.get("end_frame_uri", ""),
                        sh.get("approval_status", "pending"),
                        sh.get("review_note", ""),
                        sh.get("updated_at", now),
                    ),
                )
                v_id = cur.lastrowid
                if first_img_id:
                    conn.execute(
                        "INSERT INTO video_shot_references (video_shot_id, input_role, image_shot_id) VALUES (?, 'first_frame', ?)",
                        (v_id, first_img_id),
                    )
                if last_img_id:
                    conn.execute(
                        "INSERT INTO video_shot_references (video_shot_id, input_role, image_shot_id) VALUES (?, 'last_frame', ?)",
                        (v_id, last_img_id),
                    )

            if sh.get("audio_stems_json"):
                try:
                    stems = json.loads(sh["audio_stems_json"] or "{}")
                    if isinstance(stems, dict):
                        for stem_k, stem_val in stems.items():
                            if not stem_val:
                                continue
                            prompt_str = stem_val if isinstance(stem_val, str) else json.dumps(stem_val, ensure_ascii=False)
                            conn.execute(
                                """
                                INSERT INTO audio_shots (
                                    shot_id, stem_type, take_number, prompt, approval_status, created_at
                                ) VALUES (?, ?, 1, ?, ?, ?)
                                """,
                                (shot_id, str(stem_k).upper()[:12], prompt_str, sh.get("approval_status", "pending"), now),
                            )
                except Exception:
                    pass

            self.rebuild_shot_searchable_text(conn, shot_id)

        conn.execute("PRAGMA foreign_keys = ON")

    def rebuild_shot_searchable_text(self, conn: sqlite3.Connection, shot_id: str) -> None:
        """Recompute shots.searchable_text from shot metadata + all child image/video/audio prompts."""
        sh = conn.execute("SELECT * FROM shots WHERE shot_id = ?", (shot_id,)).fetchone()
        if not sh:
            return
        parts = [
            sh["shot_id"],
            sh["scene_id"],
            sh["shot_type"],
            sh["location_tag"],
            sh["lighting_vector"],
            sh["camera_angle"],
            sh["focal_length"],
            sh["camera_motion"],
            sh["character_tags_json"],
            sh["prop_tags_json"],
        ]
        for row in conn.execute("SELECT frame_role, prompt, provider_prompt, model FROM image_shots WHERE shot_id = ?", (shot_id,)).fetchall():
            parts.extend([row["frame_role"], row["model"], row["prompt"], row["provider_prompt"]])
        for row in conn.execute("SELECT model, conditioning_mode, prompt, provider_prompt FROM video_shots WHERE shot_id = ?", (shot_id,)).fetchall():
            parts.extend([row["model"], row["conditioning_mode"], row["prompt"], row["provider_prompt"]])
        for row in conn.execute("SELECT stem_type, language, model, prompt FROM audio_shots WHERE shot_id = ?", (shot_id,)).fetchall():
            parts.extend([row["stem_type"], row["language"], row["model"], row["prompt"]])

        searchable = " ".join(str(p) for p in parts if p)
        conn.execute("UPDATE shots SET searchable_text = ? WHERE shot_id = ?", (searchable, shot_id))

    def upsert_image_shot(
        self,
        conn: sqlite3.Connection,
        shot_id: str,
        frame_role: str = "frame_0",
        take_number: int = 1,
        provider: str = "",
        model: str = "",
        prompt: str = "",
        provider_prompt: str = "",
        image_path: str = "",
        provider_handle: str = "",
        anchor_image_shot_id: Optional[int] = None,
        credits: int = 0,
        cost_usd: float = 0.0,
        approval_status: str = "pending",
        review_note: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> int:
        now = datetime.now(timezone.utc).isoformat()
        model = _normalize_model_name(model)
        prov = _infer_provider(model, provider)
        if anchor_image_shot_id is None and frame_role == "frame_N":
            f0 = conn.execute(
                """
                SELECT id FROM image_shots
                WHERE shot_id = ? AND frame_role = 'frame_0' AND COALESCE(approval_status, 'pending') != 'rejected'
                ORDER BY CASE approval_status WHEN 'locked' THEN 0 WHEN 'approved' THEN 1 ELSE 2 END, take_number DESC, id DESC
                LIMIT 1
                """,
                (shot_id,),
            ).fetchone()
            if f0:
                anchor_image_shot_id = int(f0["id"])
        existing = conn.execute(
            "SELECT * FROM image_shots WHERE shot_id = ? AND frame_role = ? AND take_number = ?",
            (shot_id, frame_role, take_number),
        ).fetchone()
        meta_json = json.dumps(metadata or {}, ensure_ascii=False)
        if existing:
            conn.execute(
                """
                UPDATE image_shots SET
                    provider = CASE WHEN ? != '' THEN ? ELSE provider END,
                    model = CASE WHEN ? != '' THEN ? ELSE model END,
                    prompt = CASE WHEN ? != '' THEN ? ELSE prompt END,
                    provider_prompt = CASE WHEN ? != '' THEN ? ELSE provider_prompt END,
                    image_path = CASE WHEN ? != '' THEN ? ELSE image_path END,
                    provider_handle = CASE WHEN ? != '' THEN ? ELSE provider_handle END,
                    anchor_image_shot_id = COALESCE(?, anchor_image_shot_id),
                    credits = CASE WHEN ? > 0 THEN ? ELSE credits END,
                    cost_usd = CASE WHEN ? > 0 THEN ? ELSE cost_usd END,
                    approval_status = COALESCE(?, approval_status),
                    review_note = CASE WHEN ? != '' THEN ? ELSE review_note END,
                    metadata_json = CASE WHEN ? != '{}' THEN ? ELSE metadata_json END
                WHERE id = ?
                """,
                (
                    prov, prov, model, model, prompt, prompt, provider_prompt, provider_prompt,
                    image_path, image_path, provider_handle, provider_handle,
                    anchor_image_shot_id,
                    credits, credits, cost_usd, cost_usd, approval_status, review_note, review_note,
                    meta_json, meta_json, existing["id"],
                ),
            )
            return int(existing["id"])
        cur = conn.execute(
            """
            INSERT INTO image_shots (
                shot_id, frame_role, take_number, provider, model, prompt, provider_prompt,
                image_path, provider_handle, anchor_image_shot_id, credits, cost_usd, approval_status, review_note, metadata_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                shot_id, frame_role, take_number, prov, model, prompt, provider_prompt,
                image_path, provider_handle, anchor_image_shot_id, credits, cost_usd, approval_status or "pending", review_note, meta_json, now,
            ),
        )
        return int(cur.lastrowid)

    def upsert_video_shot(
        self,
        conn: sqlite3.Connection,
        shot_id: str,
        take_number: int = 1,
        provider: str = "",
        model: str = "",
        conditioning_mode: str = "",
        prompt: str = "",
        provider_prompt: str = "",
        video_path: str = "",
        provider_handle: str = "",
        first_image_shot_id: Optional[int] = None,
        last_image_shot_id: Optional[int] = None,
        first_frame_path: str = "",
        last_frame_path: str = "",
        credits: int = 0,
        cost_usd: float = 0.0,
        approval_status: str = "pending",
        review_note: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> int:
        now = datetime.now(timezone.utc).isoformat()
        model = _normalize_model_name(model)
        prov = _infer_provider(model, provider)
        existing = conn.execute(
            "SELECT * FROM video_shots WHERE shot_id = ? AND take_number = ?",
            (shot_id, take_number),
        ).fetchone()
        meta_json = json.dumps(metadata or {}, ensure_ascii=False)
        if existing:
            conn.execute(
                """
                UPDATE video_shots SET
                    provider = CASE WHEN ? != '' THEN ? ELSE provider END,
                    model = CASE WHEN ? != '' THEN ? ELSE model END,
                    conditioning_mode = CASE WHEN ? != '' THEN ? ELSE conditioning_mode END,
                    prompt = CASE WHEN ? != '' THEN ? ELSE prompt END,
                    provider_prompt = CASE WHEN ? != '' THEN ? ELSE provider_prompt END,
                    video_path = CASE WHEN ? != '' THEN ? ELSE video_path END,
                    provider_handle = CASE WHEN ? != '' THEN ? ELSE provider_handle END,
                    first_image_shot_id = COALESCE(?, first_image_shot_id),
                    last_image_shot_id = COALESCE(?, last_image_shot_id),
                    first_frame_path = CASE WHEN ? != '' THEN ? ELSE first_frame_path END,
                    last_frame_path = CASE WHEN ? != '' THEN ? ELSE last_frame_path END,
                    credits = CASE WHEN ? > 0 THEN ? ELSE credits END,
                    cost_usd = CASE WHEN ? > 0 THEN ? ELSE cost_usd END,
                    approval_status = COALESCE(?, approval_status),
                    review_note = CASE WHEN ? != '' THEN ? ELSE review_note END,
                    metadata_json = CASE WHEN ? != '{}' THEN ? ELSE metadata_json END
                WHERE id = ?
                """,
                (
                    prov, prov, model, model, conditioning_mode, conditioning_mode,
                    prompt, prompt, provider_prompt, provider_prompt,
                    video_path, video_path, provider_handle, provider_handle,
                    first_image_shot_id, last_image_shot_id,
                    first_frame_path, first_frame_path, last_frame_path, last_frame_path,
                    credits, credits, cost_usd, cost_usd, approval_status, review_note, review_note,
                    meta_json, meta_json, existing["id"],
                ),
            )
            return int(existing["id"])
        cur = conn.execute(
            """
            INSERT INTO video_shots (
                shot_id, take_number, provider, model, conditioning_mode, prompt, provider_prompt,
                video_path, provider_handle, first_image_shot_id, last_image_shot_id,
                first_frame_path, last_frame_path, credits, cost_usd, approval_status, review_note, metadata_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                shot_id, take_number, prov, model, conditioning_mode, prompt, provider_prompt,
                video_path, provider_handle, first_image_shot_id, last_image_shot_id,
                first_frame_path, last_frame_path, credits, cost_usd, approval_status or "pending", review_note, meta_json, now,
            ),
        )
        return int(cur.lastrowid)

    def link_video_reference(
        self,
        conn: sqlite3.Connection,
        video_shot_id: int,
        input_role: str = "reference_image",
        image_shot_id: Optional[int] = None,
        asset_id: Optional[str] = None,
    ) -> None:
        if not image_shot_id and not asset_id:
            return
        existing = conn.execute(
            """
            SELECT id FROM video_shot_references
            WHERE video_shot_id = ? AND input_role = ?
              AND COALESCE(image_shot_id, -1) = COALESCE(?, -1)
              AND COALESCE(asset_id, '') = COALESCE(?, '')
            """,
            (video_shot_id, input_role, image_shot_id, asset_id),
        ).fetchone()
        if not existing:
            conn.execute(
                """
                INSERT INTO video_shot_references (video_shot_id, input_role, image_shot_id, asset_id)
                VALUES (?, ?, ?, ?)
                """,
                (video_shot_id, input_role, image_shot_id, asset_id),
            )

    @staticmethod
    def _resolve_asset_id(conn: sqlite3.Connection, token: str) -> Optional[str]:
        tok = (token or "").strip()
        if not tok:
            return None
        row = conn.execute(
            "SELECT asset_id FROM assets WHERE asset_id = ? OR LOWER(asset_tag) = LOWER(?) OR LOWER(flow_tag) = LOWER(?)",
            (tok, tok, tok),
        ).fetchone()
        return str(row["asset_id"]) if row else None

    @staticmethod
    def link_shot_asset(conn: sqlite3.Connection, shot_id: str, asset_id: Optional[str], role: str = "reference") -> None:
        if not shot_id or not asset_id:
            return
        conn.execute(
            "INSERT OR IGNORE INTO shot_assets (shot_id, asset_id, role) VALUES (?, ?, ?)",
            (shot_id, asset_id, role),
        )

    @staticmethod
    def link_image_reference(
        conn: sqlite3.Connection,
        image_shot_id: int,
        input_role: str = "reference_image",
        ref_image_shot_id: Optional[int] = None,
        asset_id: Optional[str] = None,
    ) -> None:
        if not ref_image_shot_id and not asset_id:
            return
        existing = conn.execute(
            """
            SELECT id FROM image_shot_references
            WHERE image_shot_id = ? AND input_role = ?
              AND COALESCE(ref_image_shot_id, -1) = COALESCE(?, -1)
              AND COALESCE(asset_id, '') = COALESCE(?, '')
            """,
            (image_shot_id, input_role, ref_image_shot_id, asset_id),
        ).fetchone()
        if not existing:
            conn.execute(
                "INSERT INTO image_shot_references (image_shot_id, input_role, ref_image_shot_id, asset_id) VALUES (?, ?, ?, ?)",
                (image_shot_id, input_role, ref_image_shot_id, asset_id),
            )

    def upsert_audio_shot(
        self,
        conn: sqlite3.Connection,
        shot_id: str,
        stem_type: str = "DX",
        language: str = "",
        cue_id: str = "",
        take_number: int = 1,
        provider: str = "",
        model: str = "",
        prompt: str = "",
        provider_prompt: str = "",
        audio_path: str = "",
        provider_handle: str = "",
        credits: int = 0,
        cost_usd: float = 0.0,
        approval_status: str = "pending",
        review_note: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> int:
        now = datetime.now(timezone.utc).isoformat()
        stem_type = (stem_type or "DX").strip().upper()
        language = (language or "").strip().lower()
        cue_id = (cue_id or "").strip()
        if stem_type != "DX" and not cue_id:
            cue_id = Path(audio_path).stem if audio_path else provider_handle or stem_type.lower()
        model = _normalize_model_name(model)
        prov = _infer_provider(model, provider)
        existing = conn.execute(
            """
            SELECT * FROM audio_shots
            WHERE shot_id = ? AND stem_type = ? AND COALESCE(language, '') = COALESCE(?, '')
              AND COALESCE(cue_id, '') = COALESCE(?, '') AND take_number = ?
            """,
            (shot_id, stem_type, language, cue_id, take_number),
        ).fetchone()
        meta_json = json.dumps(metadata or {}, ensure_ascii=False)
        if existing:
            conn.execute(
                """
                UPDATE audio_shots SET
                    provider = CASE WHEN ? != '' THEN ? ELSE provider END,
                    model = CASE WHEN ? != '' THEN ? ELSE model END,
                    prompt = CASE WHEN ? != '' THEN ? ELSE prompt END,
                    provider_prompt = CASE WHEN ? != '' THEN ? ELSE provider_prompt END,
                    audio_path = CASE WHEN ? != '' THEN ? ELSE audio_path END,
                    has_audio = CASE WHEN TRIM(COALESCE(NULLIF(?, ''), audio_path, '')) != '' THEN 1 ELSE 0 END,
                    provider_handle = CASE WHEN ? != '' THEN ? ELSE provider_handle END,
                    credits = CASE WHEN ? > 0 THEN ? ELSE credits END,
                    cost_usd = CASE WHEN ? > 0 THEN ? ELSE cost_usd END,
                    approval_status = COALESCE(?, approval_status),
                    review_note = CASE WHEN ? != '' THEN ? ELSE review_note END,
                    metadata_json = CASE WHEN ? != '{}' THEN ? ELSE metadata_json END
                WHERE id = ?
                """,
                (
                    prov, prov, model, model, prompt, prompt, provider_prompt, provider_prompt,
                    audio_path, audio_path, audio_path, provider_handle, provider_handle,
                    credits, credits, cost_usd, cost_usd, approval_status, review_note, review_note,
                    meta_json, meta_json, existing["id"],
                ),
            )
            return int(existing["id"])
        has_audio = 1 if (audio_path or "").strip() else 0
        cur = conn.execute(
            """
            INSERT INTO audio_shots (
                shot_id, stem_type, language, cue_id, take_number, provider, model, prompt, provider_prompt,
                audio_path, has_audio, provider_handle, credits, cost_usd, approval_status, review_note, metadata_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                shot_id, stem_type, language, cue_id or "", take_number, prov, model, prompt, provider_prompt,
                audio_path, has_audio, provider_handle, credits, cost_usd, approval_status or "pending", review_note, meta_json, now,
            ),
        )
        return int(cur.lastrowid)

    def ingest_manifest(self, data: Dict[str, Any]) -> Dict[str, int]:
        """
        Ingests a project master JSON or standalone scene reference JSON into the normalized DB.
        """
        now = datetime.now(timezone.utc).isoformat()
        stats = {"assets_upserted": 0, "scenes_upserted": 0, "shots_upserted": 0}

        with self._connect() as conn:
            # 1. Ingest Asset Registry
            registry = data.get("asset_registry", {})
            for category in ["characters", "locations", "props", "voices"]:
                for item in registry.get(category, []):
                    asset_id = item.get("asset_id")
                    if not asset_id:
                        continue
                    asset_tag = item.get("asset_tag") or item.get("flow_tag", "")
                    name = item.get("name", asset_id)
                    app_state = item.get("appearance_state", "default")
                    desc = item.get("description", "")
                    prompt = item.get("locking_prompt") or item.get("voice_prompt", "")
                    incoming_uri = item.get("media_uri") or item.get("uri") or ""
                    provider = item.get("provider", "")
                    provider_handle = item.get("provider_handle", "")

                    existing = conn.execute(
                        "SELECT media_uri FROM assets WHERE asset_id = ?", (asset_id,)
                    ).fetchone()
                    media_uri = incoming_uri or (existing["media_uri"] if existing else "")

                    extra = {
                        k: v
                        for k, v in item.items()
                        if k
                        not in {
                            "asset_id", "asset_tag", "flow_tag", "name", "appearance_state",
                            "description", "locking_prompt", "voice_prompt", "media_uri", "uri",
                            "provider", "provider_handle",
                        }
                    }

                    conn.execute(
                        """
                        INSERT INTO assets (
                            asset_id, asset_tag, flow_tag, category, name, appearance_state,
                            description, locking_prompt, provider, provider_handle, media_uri, extra_json, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(asset_id) DO UPDATE SET
                            asset_tag=excluded.asset_tag,
                            flow_tag=excluded.flow_tag,
                            category=excluded.category,
                            name=excluded.name,
                            appearance_state=excluded.appearance_state,
                            description=excluded.description,
                            locking_prompt=excluded.locking_prompt,
                            provider=CASE WHEN excluded.provider != '' THEN excluded.provider ELSE assets.provider END,
                            provider_handle=CASE WHEN excluded.provider_handle != '' THEN excluded.provider_handle ELSE assets.provider_handle END,
                            media_uri=excluded.media_uri,
                            extra_json=excluded.extra_json,
                            updated_at=excluded.updated_at
                        """,
                        (
                            asset_id, asset_tag, asset_tag, category.rstrip("s"), name, app_state,
                            desc, prompt, provider, provider_handle, media_uri,
                            json.dumps(extra, ensure_ascii=False), now,
                        ),
                    )
                    stats["assets_upserted"] += 1
                    if media_uri:
                        has_take = conn.execute(
                            "SELECT 1 FROM asset_takes WHERE asset_id = ? LIMIT 1", (asset_id,)
                        ).fetchone()
                        if not has_take:
                            conn.execute(
                                """
                                INSERT INTO asset_takes (
                                    asset_id, take_number, provider, prompt, media_uri, provider_handle,
                                    credits, approval_status, created_at
                                ) VALUES (?, 1, ?, ?, ?, ?, 0, 'approved', ?)
                                """,
                                (asset_id, provider, prompt, media_uri, provider_handle, now),
                            )

            # 2. Ingest Scenes & Shots
            scenes_list = data.get("scenes")
            if not scenes_list and "scene_id" in data:
                scenes_list = [data]

            for scene in scenes_list or []:
                scene_id = scene.get("scene_id")
                if not scene_id:
                    continue
                narrative_title = scene.get("narrative_title") or scene.get("title") or scene_id
                scene_loc_tag = scene.get("location_flow_tag") or scene.get("location_tag") or ""
                scene_lighting = scene.get("lighting_vector") or ""

                conn.execute(
                    """
                    INSERT INTO scenes (scene_id, narrative_title, updated_at)
                    VALUES (?, ?, ?)
                    ON CONFLICT(scene_id) DO UPDATE SET
                        narrative_title=excluded.narrative_title,
                        updated_at=excluded.updated_at
                    """,
                    (scene_id, narrative_title, now),
                )
                stats["scenes_upserted"] += 1

                for idx, shot in enumerate(scene.get("shots", []), start=1):
                    shot_id = shot.get("shot_id") or f"{scene_id}_SHOT_{idx:02d}"
                    shot_number = shot.get("shot_number") or shot.get("shot_index") or idx
                    raw_type = (shot.get("shot_type") or "").lower()
                    shot_type = "image" if raw_type in ("image", "still") else "video"
                    shot_loc_tag = shot.get("location_tag") or scene_loc_tag
                    shot_lighting = shot.get("lighting_vector") or shot.get("lighting_stage") or scene_lighting

                    cam = shot.get("camera_specs", {}) if isinstance(shot.get("camera_specs"), dict) else {}
                    camera_angle = shot.get("camera_angle") or cam.get("shot_size", "")
                    focal_length = shot.get("focal_length") or cam.get("focal_length", "")
                    camera_motion = shot.get("camera_motion") or cam.get("camera_motion", "")
                    duration = shot.get("duration_seconds")
                    chained_from = shot.get("chained_from_shot_id") or ""

                    char_tags = shot.get("character_tags", [])
                    prop_tags = shot.get("prop_tags", [])
                    cond_assets = shot.get("conditioning_assets") or shot.get("reference_materials", [])

                    conn.execute(
                        """
                        INSERT INTO shots (
                            shot_id, scene_id, shot_number, shot_type, location_tag, lighting_vector,
                            camera_angle, focal_length, camera_motion, duration_seconds,
                            character_tags_json, prop_tags_json, chained_from_shot_id, transition_json, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(shot_id) DO UPDATE SET
                            scene_id=excluded.scene_id,
                            shot_number=excluded.shot_number,
                            shot_type=excluded.shot_type,
                            location_tag=excluded.location_tag,
                            lighting_vector=excluded.lighting_vector,
                            camera_angle=excluded.camera_angle,
                            focal_length=excluded.focal_length,
                            camera_motion=excluded.camera_motion,
                            duration_seconds=excluded.duration_seconds,
                            character_tags_json=excluded.character_tags_json,
                            prop_tags_json=excluded.prop_tags_json,
                            chained_from_shot_id=excluded.chained_from_shot_id,
                            transition_json=excluded.transition_json,
                            updated_at=excluded.updated_at
                        """,
                        (
                            shot_id, scene_id, shot_number, shot_type, shot_loc_tag, shot_lighting,
                            camera_angle, focal_length, camera_motion, duration,
                            json.dumps(char_tags, ensure_ascii=False),
                            json.dumps(prop_tags, ensure_ascii=False),
                            chained_from,
                            json.dumps(shot.get("transition_to_next", {}), ensure_ascii=False),
                            now,
                        ),
                    )

                    if shot_loc_tag:
                        self.link_shot_asset(conn, shot_id, self._resolve_asset_id(conn, shot_loc_tag), "location")
                    for ct in char_tags:
                        self.link_shot_asset(conn, shot_id, self._resolve_asset_id(conn, ct), "character")
                    for pt in prop_tags:
                        self.link_shot_asset(conn, shot_id, self._resolve_asset_id(conn, pt), "prop")

                    start_prompt = shot.get("start_frame_prompt") or ""
                    end_prompt = shot.get("end_frame_prompt") or ""
                    start_uri = shot.get("start_frame_image_uri") or shot.get("start_frame_uri") or ""
                    end_uri = shot.get("end_frame_image_uri") or shot.get("end_frame_uri") or ""
                    primary_engine = shot.get("primary_engine") or ""

                    first_img_id = None
                    last_img_id = None
                    if start_prompt or start_uri:
                        first_img_id = self.upsert_image_shot(
                            conn, shot_id=shot_id, frame_role="frame_0", take_number=1,
                            model=shot.get("image_model", ""), prompt=start_prompt, image_path=start_uri,
                        )
                        for ct in char_tags + prop_tags + ([loc_tag] if loc_tag else []):
                            aid = self._resolve_asset_id(conn, ct)
                            if aid:
                                self.link_image_reference(conn, first_img_id, "reference_image", asset_id=aid)
                    if end_prompt or end_uri:
                        last_img_id = self.upsert_image_shot(
                            conn, shot_id=shot_id, frame_role="frame_N", take_number=1,
                            model=shot.get("image_model", ""), prompt=end_prompt, image_path=end_uri,
                            anchor_image_shot_id=first_img_id,
                        )
                        if first_img_id:
                            self.link_image_reference(conn, last_img_id, "anchor_frame", ref_image_shot_id=first_img_id)

                    omni_struct = shot.get("omni_structured_prompt") or {}
                    omni_formatted = _format_omni_prompt_text(omni_struct)
                    vid_prompt = (
                        shot.get("veo_interpolation_prompt")
                        or shot.get("veo_cinematographic_prompt")
                        or shot.get("video_prompt")
                        or omni_formatted
                        or ""
                    )
                    vid_uri = (
                        shot.get("rendered_video_uri")
                        or shot.get("veo_video_uri")
                        or shot.get("omni_video_uri")
                        or ""
                    )
                    if vid_prompt or vid_uri:
                        v_id = self.upsert_video_shot(
                            conn,
                            shot_id=shot_id,
                            take_number=1,
                            model=primary_engine,
                            conditioning_mode="start_end_frames" if (first_img_id or last_img_id) else "reference_images",
                            prompt=vid_prompt,
                            provider_prompt=omni_formatted,
                            video_path=vid_uri,
                            first_image_shot_id=first_img_id,
                            last_image_shot_id=last_img_id,
                            first_frame_path=start_uri,
                            last_frame_path=end_uri,
                        )
                        if first_img_id:
                            self.link_video_reference(conn, v_id, "first_frame", image_shot_id=first_img_id)
                        if last_img_id:
                            self.link_video_reference(conn, v_id, "last_frame", image_shot_id=last_img_id)
                        for ref in cond_assets:
                            if isinstance(ref, str):
                                asset_row = conn.execute(
                                    "SELECT asset_id FROM assets WHERE asset_id = ? OR asset_tag = ?",
                                    (ref, ref),
                                ).fetchone()
                                if asset_row:
                                    self.link_video_reference(conn, v_id, "reference_image", asset_id=asset_row["asset_id"])

                    stems = shot.get("audio_post_stems") or {}
                    if isinstance(stems, dict):
                        for stem_k, stem_v in stems.items():
                            if stem_v:
                                p_str = stem_v if isinstance(stem_v, str) else json.dumps(stem_v, ensure_ascii=False)
                                self.upsert_audio_shot(conn, shot_id=shot_id, stem_type=str(stem_k).upper()[:12], prompt=p_str)

                    self.rebuild_shot_searchable_text(conn, shot_id)
                    stats["shots_upserted"] += 1

        return stats

    @staticmethod
    def _resolve_take_for_new_media(
        conn: sqlite3.Connection,
        table: str,
        where_sql: str,
        where_params: tuple,
        path_col: str,
        new_path: str,
    ) -> int:
        """Auto-version takes when linking a new media path, rejecting prior takes and preventing cross-slot path collisions."""
        if (new_path or "").strip():
            conflict = conn.execute(
                f"SELECT id FROM {table} WHERE {path_col} = ? AND NOT ({where_sql})",
                (new_path,) + where_params,
            ).fetchone()
            if conflict:
                raise ValueError(f"Path '{new_path}' is already owned by another {table} slot (id={conflict['id']}).")
        rows = conn.execute(
            f"SELECT id, take_number, {path_col} FROM {table} WHERE {where_sql} ORDER BY take_number DESC",
            where_params,
        ).fetchall()
        if not rows:
            return 1
        for r in rows:
            if (r[path_col] or "") == new_path:
                return int(r["take_number"])
        has_prior_media = any((r[path_col] or "").strip() != "" for r in rows)
        if not has_prior_media:
            return int(rows[0]["take_number"])
        conn.execute(
            f"UPDATE {table} SET approval_status = 'rejected' WHERE {where_sql} AND COALESCE({path_col}, '') != ''",
            where_params,
        )
        max_take = max(int(r["take_number"] or 1) for r in rows)
        return max_take + 1

    def link_media(
        self,
        shot_id: Optional[str] = None,
        asset_id: Optional[str] = None,
        start_frame_uri: Optional[str] = None,
        end_frame_uri: Optional[str] = None,
        video_uri: Optional[str] = None,
        veo_video_uri: Optional[str] = None,
        omni_video_uri: Optional[str] = None,
        media_uri: Optional[str] = None,
        credits: int = 0,
        cost_usd: float = 0.0,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        provider_handle: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        prompt: Optional[str] = None,
        start_prompt: Optional[str] = None,
        end_prompt: Optional[str] = None,
        provider_prompt: Optional[str] = None,
        conditioning_mode: Optional[str] = None,
        refs: Optional[List[str]] = None,
        anchor_frame_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Links generated image, video, or asset file paths in the normalized DB.

        Each take stores the exact prompt that produced it. `prompt` is the video
        prompt when a video is linked; otherwise it is used for the frame(s).
        `start_prompt` / `end_prompt` override it per frame.
        """
        now = datetime.now(timezone.utc).isoformat()
        result: Dict[str, Any] = {"updated": False}

        with self._connect() as conn:
            if shot_id:
                row = conn.execute("SELECT * FROM shots WHERE shot_id = ?", (shot_id,)).fetchone()
                if not row:
                    raise ValueError(f"Shot '{shot_id}' not found in Continuity RAG DB.")
                first_id = None
                last_id = None
                chosen_video = video_uri or veo_video_uri or omni_video_uri
                frame_fallback_prompt = (prompt or "") if chosen_video is None else ""
                if start_frame_uri is not None:
                    start_take = self._resolve_take_for_new_media(
                        conn, "image_shots", "shot_id = ? AND frame_role = ?", (shot_id, "frame_0"),
                        "image_path", start_frame_uri,
                    )
                    first_id = self.upsert_image_shot(
                        conn,
                        shot_id=shot_id,
                        frame_role="frame_0",
                        take_number=start_take,
                        provider=provider or "",
                        model=model or "",
                        prompt=start_prompt or frame_fallback_prompt,
                        image_path=start_frame_uri,
                        provider_handle=provider_handle or "",
                        credits=credits if (end_frame_uri is None and chosen_video is None) else 0,
                        cost_usd=cost_usd if (end_frame_uri is None and chosen_video is None) else 0.0,
                        approval_status="approved",
                        metadata=metadata,
                    )
                if end_frame_uri is not None:
                    end_take = self._resolve_take_for_new_media(
                        conn, "image_shots", "shot_id = ? AND frame_role = ?", (shot_id, "frame_N"),
                        "image_path", end_frame_uri,
                    )
                    last_id = self.upsert_image_shot(
                        conn,
                        shot_id=shot_id,
                        frame_role="frame_N",
                        take_number=end_take,
                        provider=provider or "",
                        model=model or "",
                        prompt=end_prompt or frame_fallback_prompt,
                        image_path=end_frame_uri,
                        provider_handle=provider_handle or "",
                        anchor_image_shot_id=anchor_frame_id or first_id,
                        credits=credits if chosen_video is None else 0,
                        cost_usd=cost_usd if chosen_video is None else 0.0,
                        approval_status="approved",
                        metadata=metadata,
                    )
                if first_id is not None and refs:
                    for tok in refs:
                        if tok.isdigit() or tok.startswith("image_shot:"):
                            rid = int(tok.split(":", 1)[-1])
                            self.link_image_reference(conn, first_id, "reference_image", ref_image_shot_id=rid)
                        else:
                            aid = self._resolve_asset_id(conn, tok)
                            if aid:
                                self.link_image_reference(conn, first_id, "reference_image", asset_id=aid)
                                self.link_shot_asset(conn, shot_id, aid, "reference")
                if last_id is not None:
                    eff_anchor = anchor_frame_id or first_id
                    if eff_anchor:
                        self.link_image_reference(conn, last_id, "anchor_frame", ref_image_shot_id=eff_anchor)
                if chosen_video is not None:
                    model_guess = model or ("veo_3_1" if veo_video_uri else ("omni_1_2" if omni_video_uri else ""))
                    video_take = self._resolve_take_for_new_media(
                        conn, "video_shots", "shot_id = ?", (shot_id,),
                        "video_path", chosen_video,
                    )
                    vid_id = self.upsert_video_shot(
                        conn,
                        shot_id=shot_id,
                        take_number=video_take,
                        provider=provider or "",
                        model=model_guess,
                        conditioning_mode=conditioning_mode or "",
                        prompt=prompt or "",
                        provider_prompt=provider_prompt or "",
                        video_path=chosen_video,
                        provider_handle=provider_handle or "",
                        credits=credits,
                        cost_usd=cost_usd,
                        metadata=metadata,
                        first_image_shot_id=first_id,
                        last_image_shot_id=last_id,
                        first_frame_path=start_frame_uri or "",
                        last_frame_path=end_frame_uri or "",
                        approval_status="approved",
                    )
                    if first_id:
                        self.link_video_reference(conn, vid_id, "first_frame", image_shot_id=first_id)
                    if last_id:
                        self.link_video_reference(conn, vid_id, "last_frame", image_shot_id=last_id)
                    for tok in refs or []:
                        if tok.isdigit() or tok.startswith("image_shot:"):
                            rid = int(tok.split(":", 1)[-1])
                            self.link_video_reference(conn, vid_id, "reference_image", image_shot_id=rid)
                        else:
                            aid = self._resolve_asset_id(conn, tok)
                            if aid:
                                self.link_video_reference(conn, vid_id, "reference_image", asset_id=aid)
                                self.link_shot_asset(conn, shot_id, aid, "reference")
                conn.execute("UPDATE shots SET updated_at = ? WHERE shot_id = ?", (now, shot_id))
                result = {"updated": True, "type": "shot", "shot_id": shot_id}
                warnings = []
                if start_frame_uri is not None and not (start_prompt or frame_fallback_prompt):
                    warnings.append("frame_0 take saved without its prompt; pass --start-prompt with the exact prompt sent")
                if end_frame_uri is not None and not (end_prompt or frame_fallback_prompt):
                    warnings.append("frame_N take saved without its prompt; pass --end-prompt with the exact prompt sent")
                if chosen_video is not None and not prompt:
                    warnings.append("video take saved without its prompt; pass --prompt with the exact prompt sent")
                if warnings:
                    result["warnings"] = warnings
            elif asset_id:
                aid = self._resolve_asset_id(conn, asset_id)
                row = conn.execute("SELECT * FROM assets WHERE asset_id = ?", (aid,)).fetchone() if aid else None
                if not row:
                    raise ValueError(f"Asset '{asset_id}' not found in Continuity RAG DB.")
                new_media = media_uri if media_uri is not None else row["media_uri"]
                new_model = _normalize_model_name(model or "")
                new_provider = _infer_provider(new_model, provider or "") or row["provider"]
                new_handle = provider_handle if provider_handle is not None else row["provider_handle"]
                new_prompt = prompt if prompt is not None else row["locking_prompt"]
                new_status = "locked" if (new_media or new_handle) else row["approval_status"]
                if new_media:
                    at_take = self._resolve_take_for_new_media(
                        conn, "asset_takes", "asset_id = ?", (row["asset_id"],), "media_uri", new_media
                    )
                    conn.execute(
                        "UPDATE asset_takes SET approval_status = 'approved' WHERE asset_id = ? AND approval_status = 'locked'",
                        (row["asset_id"],),
                    )
                    existing_at = conn.execute(
                        "SELECT id FROM asset_takes WHERE asset_id = ? AND take_number = ?",
                        (row["asset_id"], at_take),
                    ).fetchone()
                    meta_json = json.dumps(metadata or {}, ensure_ascii=False)
                    if existing_at:
                        conn.execute(
                            """
                            UPDATE asset_takes SET
                              provider = CASE WHEN ? != '' THEN ? ELSE provider END,
                              model = CASE WHEN ? != '' THEN ? ELSE model END,
                              prompt = CASE WHEN ? != '' THEN ? ELSE prompt END,
                              media_uri = ?,
                              provider_handle = CASE WHEN ? != '' THEN ? ELSE provider_handle END,
                              credits = CASE WHEN ? > 0 THEN ? ELSE credits END,
                              cost_usd = CASE WHEN ? > 0 THEN ? ELSE cost_usd END,
                              approval_status = 'locked'
                            WHERE id = ?
                            """,
                            (
                                new_provider, new_provider, new_model, new_model,
                                new_prompt or "", new_prompt or "", new_media,
                                new_handle or "", new_handle or "", credits, credits, cost_usd, cost_usd, existing_at["id"],
                            ),
                        )
                    else:
                        conn.execute(
                            """
                            INSERT INTO asset_takes (
                              asset_id, take_number, provider, model, prompt, media_uri,
                              provider_handle, credits, cost_usd, approval_status, metadata_json, created_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'locked', ?, ?)
                            """,
                            (
                                row["asset_id"], at_take, new_provider, new_model,
                                new_prompt or "", new_media, new_handle or "", credits, cost_usd, meta_json, now,
                            ),
                        )
                conn.execute(
                    """
                    UPDATE assets SET
                      media_uri = ?,
                      provider = ?,
                      provider_handle = ?,
                      locking_prompt = ?,
                      approval_status = ?,
                      updated_at = ?
                    WHERE asset_id = ?
                    """,
                    (new_media, new_provider, new_handle, new_prompt, new_status, now, row["asset_id"]),
                )
                result = {
                    "updated": True,
                    "type": "asset",
                    "asset_id": row["asset_id"],
                    "asset_tag": row["asset_tag"] or row["flow_tag"],
                    "provider": new_provider,
                    "provider_handle": new_handle,
                    "media_uri": new_media,
                    "approval_status": new_status,
                }
        return result

    def _fetch_shot_children(
        self, conn: sqlite3.Connection, shot_id: str, include_rejected: bool = False
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
        status_clause = "" if include_rejected else " AND COALESCE(approval_status, 'pending') != 'rejected'"
        images = [
            dict(r)
            for r in conn.execute(
                f"SELECT * FROM image_shots WHERE shot_id = ?{status_clause} ORDER BY frame_role, take_number, id",
                (shot_id,),
            ).fetchall()
        ]
        videos = [
            dict(r)
            for r in conn.execute(
                f"SELECT * FROM video_shots WHERE shot_id = ?{status_clause} ORDER BY take_number, id",
                (shot_id,),
            ).fetchall()
        ]
        for v in videos:
            refs = [
                dict(rr)
                for rr in conn.execute(
                    """
                    SELECT r.*, img.image_path AS ref_image_path, img.frame_role AS ref_frame_role,
                           ast.asset_tag AS ref_asset_tag, ast.name AS ref_asset_name
                    FROM video_shot_references r
                    LEFT JOIN image_shots img ON r.image_shot_id = img.id
                    LEFT JOIN assets ast ON r.asset_id = ast.asset_id
                    WHERE r.video_shot_id = ?
                    ORDER BY r.id
                    """,
                    (v["id"],),
                ).fetchall()
            ]
            v["references"] = refs
        audios = [
            dict(r)
            for r in conn.execute(
                f"SELECT * FROM audio_shots WHERE shot_id = ?{status_clause} ORDER BY stem_type, take_number, id",
                (shot_id,),
            ).fetchall()
        ]
        return images, videos, audios

    def rag_search(
        self,
        query: str = "",
        tags: Optional[List[str]] = None,
        location: Optional[str] = None,
        angle: Optional[str] = None,
        lighting: Optional[str] = None,
        top_k: int = 5,
        include_rejected: bool = False,
    ) -> Dict[str, Any]:
        """
        Hybrid RAG Search over the normalized Movie Continuity DB.
        Excludes rejected shots, image_shots, video_shots, audio_shots, and assets by default.
        """
        tags_norm = [t.strip().lower() for t in (tags or []) if t.strip()]
        loc_norm = (location or "").strip().lower()
        angle_norm = (angle or "").strip().lower()
        light_norm = (lighting or "").strip().lower()

        with self._connect() as conn:
            if include_rejected:
                shot_rows = conn.execute("SELECT * FROM shots").fetchall()
                asset_rows = conn.execute("SELECT * FROM assets").fetchall()
            else:
                shot_rows = conn.execute(
                    "SELECT * FROM shots WHERE COALESCE(approval_status, 'pending') != 'rejected'"
                ).fetchall()
                asset_rows = conn.execute(
                    "SELECT * FROM assets WHERE COALESCE(approval_status, 'pending') != 'rejected'"
                ).fetchall()

            if not shot_rows:
                return {"matched_shots": [], "matched_assets": []}

            docs_tokens: List[List[str]] = []
            df_counter: Counter = Counter()
            for r in shot_rows:
                toks = _tokenize(r["searchable_text"] or "")
                docs_tokens.append(toks)
                for ut in set(toks):
                    df_counter[ut] += 1

            num_docs = len(shot_rows)
            query_tokens = _tokenize(
                " ".join(filter(None, [query, " ".join(tags_norm), loc_norm, angle_norm, light_norm]))
            )
            q_tf = Counter(query_tokens)
            q_vec = {
                tok: count * (math.log((1 + num_docs) / (1 + df_counter.get(tok, 0))) + 1.0)
                for tok, count in q_tf.items()
            }

            scored_shots: List[Tuple[float, Dict[str, Any]]] = []
            for idx, r in enumerate(shot_rows):
                d_tf = Counter(docs_tokens[idx])
                d_vec = {
                    tok: count * (math.log((1 + num_docs) / (1 + df_counter.get(tok, 0))) + 1.0)
                    for tok, count in d_tf.items()
                }
                tfidf_sim = _cosine_similarity(q_vec, d_vec) if q_vec else 0.5

                char_list = [t.lower() for t in json.loads(r["character_tags_json"] or "[]")]
                prop_list = [t.lower() for t in json.loads(r["prop_tags_json"] or "[]")]
                shot_loc = (r["location_tag"] or "").lower()
                all_shot_tags = set(char_list + prop_list + ([shot_loc] if shot_loc else []))

                tag_score = 0.0
                if tags_norm:
                    matched_t = sum(1 for t in tags_norm if t in all_shot_tags)
                    tag_score = matched_t / len(tags_norm)

                filter_score = 0.0
                filter_checks = 0
                searchable_l = (r["searchable_text"] or "").lower()
                if loc_norm:
                    filter_checks += 1
                    if loc_norm in shot_loc or loc_norm in searchable_l:
                        filter_score += 1.0
                if angle_norm:
                    filter_checks += 1
                    hay = f"{r['shot_type']} {r['camera_angle']} {searchable_l}".lower()
                    if angle_norm in hay:
                        filter_score += 1.0
                if light_norm:
                    filter_checks += 1
                    hay = f"{r['lighting_vector']} {searchable_l}".lower()
                    if light_norm in hay:
                        filter_score += 1.0

                norm_filter_score = (filter_score / filter_checks) if filter_checks > 0 else 0.5
                hybrid_score = 0.50 * tfidf_sim + 0.30 * tag_score + 0.20 * norm_filter_score
                if loc_norm and loc_norm not in shot_loc and loc_norm not in searchable_l:
                    hybrid_score *= 0.25

                images, videos, audios = self._fetch_shot_children(conn, r["shot_id"], include_rejected=include_rejected)
                shot_record = {
                    "shot_id": r["shot_id"],
                    "scene_id": r["scene_id"],
                    "shot_number": r["shot_number"],
                    "shot_type": r["shot_type"],
                    "relevance_score": round(hybrid_score, 4),
                    "location_tag": r["location_tag"],
                    "lighting_vector": r["lighting_vector"],
                    "camera_angle": r["camera_angle"],
                    "focal_length": r["focal_length"],
                    "camera_motion": r["camera_motion"],
                    "duration_seconds": r["duration_seconds"],
                    "chained_from_shot_id": r["chained_from_shot_id"],
                    "approval_status": r["approval_status"],
                    "entities": {
                        "characters": json.loads(r["character_tags_json"] or "[]"),
                        "location": r["location_tag"],
                        "props": json.loads(r["prop_tags_json"] or "[]"),
                    },
                    "image_shots": images,
                    "video_shots": videos,
                    "audio_shots": audios,
                }
                scored_shots.append((hybrid_score, shot_record))

            scored_shots.sort(key=lambda x: x[0], reverse=True)
            top_shots = [item[1] for item in scored_shots[:top_k]]

            matched_assets = []
            wanted_tags = set(tags_norm)
            if loc_norm:
                wanted_tags.add(loc_norm)
            for ar in asset_rows:
                tag = (ar["asset_tag"] or ar["flow_tag"] or "").lower()
                if tag in wanted_tags or any(wt in (ar["name"] or "").lower() for wt in wanted_tags):
                    matched_assets.append(
                        {
                            "asset_id": ar["asset_id"],
                            "asset_tag": ar["asset_tag"] or ar["flow_tag"],
                            "category": ar["category"],
                            "name": ar["name"],
                            "appearance_state": ar["appearance_state"],
                            "provider": ar["provider"],
                            "provider_handle": ar["provider_handle"],
                            "media_uri": ar["media_uri"],
                            "locking_prompt": ar["locking_prompt"],
                        }
                    )

        return {
            "query": query,
            "filters": {
                "tags": tags_norm,
                "location": loc_norm,
                "angle": angle_norm,
                "lighting": light_norm,
            },
            "matched_assets": matched_assets,
            "matched_shots": top_shots,
        }

    def build_context_pack(
        self,
        tags: Optional[List[str]] = None,
        location: Optional[str] = None,
        query: str = "",
        top_k: int = 5,
    ) -> Dict[str, Any]:
        """Builds a compact Continuity Context Pack for subagents."""
        res = self.rag_search(query=query, tags=tags, location=location, top_k=top_k)
        return {
            "continuity_pack_generated_at": datetime.now(timezone.utc).isoformat(),
            "database_path": str(self.db_path),
            "locked_assets": res["matched_assets"],
            "prior_shots": [
                {
                    "shot_id": s["shot_id"],
                    "scene_id": s["scene_id"],
                    "shot_number": s["shot_number"],
                    "shot_type": s["shot_type"],
                    "location_tag": s["location_tag"],
                    "lighting_vector": s["lighting_vector"],
                    "camera_angle": s["camera_angle"],
                    "focal_length": s["focal_length"],
                    "image_shots": s["image_shots"],
                    "video_shots": s["video_shots"],
                    "audio_shots": s["audio_shots"],
                }
                for s in res["matched_shots"]
            ],
        }

    def export_json_mirror(self) -> Path:
        """Exports the normalized SQLite database to a human-readable JSON mirror."""
        with self._connect() as conn:
            assets = [dict(r) for r in conn.execute("SELECT * FROM assets ORDER BY category, asset_id").fetchall()]
            scenes = [dict(r) for r in conn.execute("SELECT * FROM scenes ORDER BY scene_id").fetchall()]
            shots = [dict(r) for r in conn.execute("SELECT * FROM shots ORDER BY scene_id, shot_number").fetchall()]
            image_shots = [dict(r) for r in conn.execute("SELECT * FROM image_shots ORDER BY shot_id, frame_role, take_number").fetchall()]
            video_shots = [dict(r) for r in conn.execute("SELECT * FROM video_shots ORDER BY shot_id, take_number").fetchall()]
            video_refs = [dict(r) for r in conn.execute("SELECT * FROM video_shot_references ORDER BY video_shot_id, id").fetchall()]
            audio_shots = [dict(r) for r in conn.execute("SELECT * FROM audio_shots ORDER BY shot_id, stem_type, take_number").fetchall()]

        for s in shots:
            s.pop("searchable_text", None)

        mirror_payload = {
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "sqlite_source": str(self.db_path),
            "assets": assets,
            "scenes": scenes,
            "shots": shots,
            "image_shots": image_shots,
            "video_shots": video_shots,
            "video_shot_references": video_refs,
            "audio_shots": audio_shots,
        }
        self.json_mirror_path.write_text(
            json.dumps(mirror_payload, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return self.json_mirror_path

    def update_record(
        self,
        record_type: str,
        record_id: str,
        approval_status: Optional[str] = None,
        review_note: Optional[str] = None,
        rejected_takes: Optional[List[str]] = None,
        start_frame_uri: Optional[str] = None,
        end_frame_uri: Optional[str] = None,
        video_uri: Optional[str] = None,
        media_uri: Optional[str] = None,
        title: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Update approval status, review notes, or media URIs directly in SQLite."""
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            if record_type == "scene":
                row = conn.execute("SELECT * FROM scenes WHERE scene_id = ?", (record_id,)).fetchone()
                if not row:
                    conn.execute(
                        "INSERT INTO scenes (scene_id, narrative_title, updated_at) VALUES (?, ?, ?)",
                        (record_id, title or record_id, now),
                    )
                elif title is not None:
                    conn.execute(
                        "UPDATE scenes SET narrative_title = ?, updated_at = ? WHERE scene_id = ?",
                        (title, now, record_id),
                    )
                return dict(conn.execute("SELECT * FROM scenes WHERE scene_id = ?", (record_id,)).fetchone())

            if record_type == "shot":
                if re.search(r"(_frame_[0Nn]|__take\d+)", record_id):
                    raise ValueError(
                        f"Invalid shot_id '{record_id}': looks like a keyframe/take filename. "
                        "Use the base shot_id (e.g. SCENE_01_SHOT_02) or --type image_shot / video_shot."
                    )
                row = conn.execute("SELECT * FROM shots WHERE shot_id = ?", (record_id,)).fetchone()
                if not row:
                    raise ValueError(f"Shot '{record_id}' not found in shots table.")
                conn.execute(
                    """
                    UPDATE shots SET
                      approval_status = COALESCE(?, approval_status),
                      review_note = COALESCE(?, review_note),
                      updated_at = ?
                    WHERE shot_id = ?
                    """,
                    (approval_status, review_note, now, record_id),
                )
                if start_frame_uri is not None:
                    self.upsert_image_shot(conn, shot_id=record_id, frame_role="frame_0", image_path=start_frame_uri)
                if end_frame_uri is not None:
                    self.upsert_image_shot(conn, shot_id=record_id, frame_role="frame_N", image_path=end_frame_uri)
                if video_uri is not None:
                    self.upsert_video_shot(conn, shot_id=record_id, video_path=video_uri)
                return dict(conn.execute("SELECT * FROM shots WHERE shot_id = ?", (record_id,)).fetchone())

            if record_type == "image_shot":
                row_id = int(record_id)
                row = conn.execute("SELECT * FROM image_shots WHERE id = ?", (row_id,)).fetchone()
                if not row:
                    raise ValueError(f"image_shots row id={record_id} not found.")
                if approval_status == "locked":
                    conn.execute(
                        "UPDATE image_shots SET approval_status = 'approved' WHERE shot_id = ? AND frame_role = ? AND id != ? AND approval_status = 'locked'",
                        (row["shot_id"], row["frame_role"], row_id),
                    )
                conn.execute(
                    """
                    UPDATE image_shots SET
                      approval_status = COALESCE(?, approval_status),
                      review_note = COALESCE(?, review_note),
                      image_path = COALESCE(?, image_path)
                    WHERE id = ?
                    """,
                    (approval_status, review_note, media_uri, row_id),
                )
                return dict(conn.execute("SELECT * FROM image_shots WHERE id = ?", (row_id,)).fetchone())

            if record_type == "video_shot":
                row_id = int(record_id)
                row = conn.execute("SELECT * FROM video_shots WHERE id = ?", (row_id,)).fetchone()
                if not row:
                    raise ValueError(f"video_shots row id={record_id} not found.")
                if approval_status == "locked":
                    conn.execute(
                        "UPDATE video_shots SET approval_status = 'approved' WHERE shot_id = ? AND id != ? AND approval_status = 'locked'",
                        (row["shot_id"], row_id),
                    )
                conn.execute(
                    """
                    UPDATE video_shots SET
                      approval_status = COALESCE(?, approval_status),
                      review_note = COALESCE(?, review_note),
                      video_path = COALESCE(?, video_path)
                    WHERE id = ?
                    """,
                    (approval_status, review_note, video_uri or media_uri, row_id),
                )
                return dict(conn.execute("SELECT * FROM video_shots WHERE id = ?", (row_id,)).fetchone())

            if record_type == "audio_shot":
                row_id = int(record_id)
                row = conn.execute("SELECT * FROM audio_shots WHERE id = ?", (row_id,)).fetchone()
                if not row:
                    raise ValueError(f"audio_shots row id={record_id} not found.")
                if approval_status == "locked":
                    conn.execute(
                        "UPDATE audio_shots SET approval_status = 'approved' WHERE shot_id = ? AND stem_type = ? AND COALESCE(language, '') = COALESCE(?, '') AND COALESCE(cue_id, '') = COALESCE(?, '') AND id != ? AND approval_status = 'locked'",
                        (row["shot_id"], row["stem_type"], row["language"], row["cue_id"], row_id),
                    )
                conn.execute(
                    """
                    UPDATE audio_shots SET
                      approval_status = COALESCE(?, approval_status),
                      review_note = COALESCE(?, review_note),
                      audio_path = COALESCE(?, audio_path),
                      has_audio = CASE WHEN TRIM(COALESCE(?, audio_path, '')) != '' THEN 1 ELSE 0 END
                    WHERE id = ?
                    """,
                    (approval_status, review_note, media_uri, media_uri, row_id),
                )
                return dict(conn.execute("SELECT * FROM audio_shots WHERE id = ?", (row_id,)).fetchone())

            if record_type == "asset_take":
                row_id = int(record_id)
                row = conn.execute("SELECT * FROM asset_takes WHERE id = ?", (row_id,)).fetchone()
                if not row:
                    raise ValueError(f"asset_takes row id={record_id} not found.")
                if approval_status == "locked":
                    conn.execute(
                        "UPDATE asset_takes SET approval_status = 'approved' WHERE asset_id = ? AND id != ? AND approval_status = 'locked'",
                        (row["asset_id"], row_id),
                    )
                conn.execute(
                    """
                    UPDATE asset_takes SET
                      approval_status = COALESCE(?, approval_status),
                      review_note = COALESCE(?, review_note),
                      media_uri = COALESCE(?, media_uri)
                    WHERE id = ?
                    """,
                    (approval_status, review_note, media_uri, row_id),
                )
                updated = dict(conn.execute("SELECT * FROM asset_takes WHERE id = ?", (row_id,)).fetchone())
                self._sync_asset_take(conn, row["asset_id"], now)
                return updated

            if record_type == "asset":
                aid = self._resolve_asset_id(conn, record_id)
                row = conn.execute("SELECT * FROM assets WHERE asset_id = ?", (aid,)).fetchone() if aid else None
                if not row:
                    raise ValueError(f"Asset '{record_id}' not found in assets table.")
                rej_json = json.dumps(rejected_takes, ensure_ascii=False) if rejected_takes is not None else None
                conn.execute(
                    """
                    UPDATE assets SET
                      approval_status = COALESCE(?, approval_status),
                      review_note = COALESCE(?, review_note),
                      rejected_takes_json = COALESCE(?, rejected_takes_json),
                      media_uri = COALESCE(?, media_uri),
                      updated_at = ?
                    WHERE asset_id = ?
                    """,
                    (approval_status, review_note, rej_json, media_uri, now, row["asset_id"]),
                )
                if media_uri is not None or approval_status is not None:
                    uri = media_uri if media_uri is not None else row["media_uri"]
                    take = conn.execute(
                        "SELECT id FROM asset_takes WHERE asset_id = ? AND media_uri = ? ORDER BY take_number DESC LIMIT 1",
                        (row["asset_id"], uri),
                    ).fetchone()
                    if take:
                        if approval_status == "locked":
                            conn.execute("UPDATE asset_takes SET approval_status = 'approved' WHERE asset_id = ? AND approval_status = 'locked'", (row["asset_id"],))
                        conn.execute(
                            "UPDATE asset_takes SET approval_status = COALESCE(?, approval_status), review_note = COALESCE(?, review_note) WHERE id = ?",
                            (approval_status, review_note, take["id"]),
                        )
                        self._sync_asset_take(conn, row["asset_id"], now)
                return dict(conn.execute("SELECT * FROM assets WHERE asset_id = ?", (row["asset_id"],)).fetchone())

        raise ValueError(f"Unsupported record_type: {record_type}")

    @staticmethod
    def _sync_asset_take(conn: sqlite3.Connection, asset_id: str, now: str) -> None:
        canonical = conn.execute(
            """SELECT t.* FROM asset_takes t JOIN canonical_media_takes c
               ON c.table_name = 'asset_takes' AND c.row_id = t.id WHERE t.asset_id = ?""",
            (asset_id,),
        ).fetchone()
        if canonical:
            conn.execute(
                """UPDATE assets SET media_uri = ?, approval_status = ?, provider = ?, provider_handle = ?,
                   locking_prompt = ?, updated_at = ? WHERE asset_id = ?""",
                (canonical["media_uri"], canonical["approval_status"], canonical["provider"],
                 canonical["provider_handle"], canonical["prompt"], now, asset_id),
            )
        else:
            conn.execute("UPDATE assets SET approval_status = 'pending', updated_at = ? WHERE asset_id = ?", (now, asset_id))

    def find_dependents(self, target_table: str, target_id: str) -> List[Dict[str, Any]]:
        """
        Discover downstream active dependents in topological regeneration order
        (image_shots -> video_shots -> chained shots) by querying foreign keys and tags.
        Returns only the single active/latest non-rejected take per dependent slot (never historical/rejected takes).
        """
        deps: List[Dict[str, Any]] = []
        seen = set()

        def _pick_active_takes(rows: List[sqlite3.Row], key_fn) -> List[sqlite3.Row]:
            grouped: Dict[Any, List[sqlite3.Row]] = {}
            for r in rows:
                if (r["approval_status"] or "").lower() == "rejected":
                    continue
                grouped.setdefault(key_fn(r), []).append(r)
            picked: List[sqlite3.Row] = []
            for grp in grouped.values():
                grp_sorted = sorted(grp, key=lambda x: (int(x["take_number"] or 1), int(x["id"])))
                locked = next((x for x in reversed(grp_sorted) if x["approval_status"] == "locked"), None)
                approved = next((x for x in reversed(grp_sorted) if x["approval_status"] == "approved"), None)
                picked.append(locked or approved or grp_sorted[-1])
            return picked

        def _add(
            table: str,
            row_id: Any,
            shot_id: str,
            reason: str,
            approval_status: str = "pending",
            label: str = "",
        ) -> None:
            resolved_label = label or shot_id or f"{table} #{row_id}"
            key = (table, str(row_id))
            if key in seen:
                return
            seen.add(key)
            deps.append(
                {
                    "table": table,
                    "id": str(row_id),
                    "shot_id": shot_id,
                    "label": resolved_label,
                    "reason": reason,
                    "approval_status": approval_status or "pending",
                }
            )

        with self._connect() as conn:
            t = target_table.lower()
            if t == "image_shot":
                img = conn.execute("SELECT * FROM image_shots WHERE id = ?", (int(target_id),)).fetchone()
                if not img:
                    return []
                sid = img["shot_id"]
                if img["frame_role"] == "frame_0":
                    fn_rows = conn.execute(
                        """
                        SELECT id, shot_id, frame_role, take_number, image_path, approval_status
                        FROM image_shots
                        WHERE anchor_image_shot_id = ?
                           OR id IN (SELECT image_shot_id FROM image_shot_references WHERE ref_image_shot_id = ?)
                           OR (anchor_image_shot_id IS NULL AND shot_id = ? AND frame_role = 'frame_N')
                        """,
                        (int(target_id), int(target_id), sid),
                    ).fetchall()
                    for fn in _pick_active_takes(fn_rows, lambda r: (r["shot_id"], r["frame_role"])):
                        lbl = Path(fn["image_path"]).stem if fn["image_path"] else f"{fn['shot_id']} {fn['frame_role']} take {fn['take_number']}"
                        _add("image_shot", fn["id"], fn["shot_id"], f"frame_N Delta-Edit anchored on frame_0 #{target_id}", fn["approval_status"], lbl)
                else:
                    ref_rows = conn.execute(
                        """
                        SELECT i.id, i.shot_id, i.frame_role, i.take_number, i.image_path, i.approval_status
                        FROM image_shots i
                        JOIN image_shot_references r ON r.image_shot_id = i.id
                        WHERE r.ref_image_shot_id = ?
                        """,
                        (int(target_id),),
                    ).fetchall()
                    for ri in _pick_active_takes(ref_rows, lambda r: (r["shot_id"], r["frame_role"])):
                        lbl = Path(ri["image_path"]).stem if ri["image_path"] else f"{ri['shot_id']} {ri['frame_role']} take {ri['take_number']}"
                        _add("image_shot", ri["id"], ri["shot_id"], f"image_shot references #{target_id}", ri["approval_status"], lbl)
                vs_rows = conn.execute(
                    """
                    SELECT DISTINCT v.id, v.shot_id, v.take_number, v.video_path, v.approval_status
                    FROM video_shots v
                    LEFT JOIN video_shot_references r ON r.video_shot_id = v.id
                    WHERE v.first_image_shot_id = ? OR v.last_image_shot_id = ? OR r.image_shot_id = ?
                    """,
                    (int(target_id), int(target_id), int(target_id)),
                ).fetchall()
                for vs in _pick_active_takes(vs_rows, lambda r: r["shot_id"]):
                    lbl = Path(vs["video_path"]).stem if vs["video_path"] else f"{vs['shot_id']} video take {vs['take_number']}"
                    _add("video_shot", vs["id"], vs["shot_id"], f"video_shot conditioned on image_shot #{target_id}", vs["approval_status"], lbl)
                for ch in conn.execute(
                    "SELECT shot_id, approval_status FROM shots WHERE chained_from_shot_id = ?",
                    (sid,),
                ).fetchall():
                    _add("shot", ch["shot_id"], ch["shot_id"], f"chained from {sid}", ch["approval_status"], ch["shot_id"])

            elif t == "asset":
                tok = (target_id or "").strip()
                arow = conn.execute(
                    """
                    SELECT * FROM assets
                    WHERE asset_id = ?
                       OR LOWER(asset_tag) = LOWER(?)
                       OR LOWER(flow_tag) = LOWER(?)
                       OR LOWER(name) = LOWER(?)
                       OR LOWER(COALESCE(media_uri, '')) = LOWER(?)
                       OR LOWER(COALESCE(media_uri, '')) LIKE '%/' || LOWER(?)
                    LIMIT 1
                    """,
                    (tok, tok, tok, tok, tok, tok),
                ).fetchone()
                if not arow:
                    return []
                aid = arow["asset_id"]
                # 1. Direct FK references from image_shot_references and video_shot_references
                im_ref_rows = conn.execute(
                    """
                    SELECT DISTINCT i.id, i.shot_id, i.frame_role, i.take_number, i.image_path, i.approval_status
                    FROM image_shots i
                    JOIN image_shot_references r ON r.image_shot_id = i.id
                    WHERE r.asset_id = ?
                    """,
                    (aid,),
                ).fetchall()
                vs_ref_rows = conn.execute(
                    """
                    SELECT DISTINCT v.id, v.shot_id, v.take_number, v.video_path, v.approval_status
                    FROM video_shots v
                    JOIN video_shot_references r ON r.video_shot_id = v.id
                    WHERE r.asset_id = ?
                    """,
                    (aid,),
                ).fetchall()
                # 2. FK references via shot_assets junction table
                sa_im_rows = conn.execute(
                    """
                    SELECT DISTINCT i.id, i.shot_id, i.frame_role, i.take_number, i.image_path, i.approval_status
                    FROM image_shots i
                    JOIN shot_assets sa ON sa.shot_id = i.shot_id
                    WHERE sa.asset_id = ?
                    """,
                    (aid,),
                ).fetchall()
                sa_vs_rows = conn.execute(
                    """
                    SELECT DISTINCT v.id, v.shot_id, v.take_number, v.video_path, v.approval_status
                    FROM video_shots v
                    JOIN shot_assets sa ON sa.shot_id = v.shot_id
                    WHERE sa.asset_id = ?
                    """,
                    (aid,),
                ).fetchall()
                for im in _pick_active_takes(im_ref_rows + sa_im_rows, lambda r: (r["shot_id"], r["frame_role"])):
                    lbl = Path(im["image_path"]).stem if im["image_path"] else f"{im['shot_id']} {im['frame_role']} take {im['take_number']}"
                    _add("image_shot", im["id"], im["shot_id"], f"image_shot references asset {aid}", im["approval_status"], lbl)
                for vs in _pick_active_takes(vs_ref_rows + sa_vs_rows, lambda r: r["shot_id"]):
                    lbl = Path(vs["video_path"]).stem if vs["video_path"] else f"{vs['shot_id']} video take {vs['take_number']}"
                    _add("video_shot", vs["id"], vs["shot_id"], f"video_shot references asset {aid}", vs["approval_status"], lbl)

            elif t == "shot":
                im_rows = conn.execute("SELECT id, shot_id, frame_role, take_number, image_path, approval_status FROM image_shots WHERE shot_id = ?", (target_id,)).fetchall()
                for im in _pick_active_takes(im_rows, lambda r: (r["shot_id"], r["frame_role"])):
                    lbl = Path(im["image_path"]).stem if im["image_path"] else f"{im['shot_id']} {im['frame_role']} take {im['take_number']}"
                    _add("image_shot", im["id"], im["shot_id"], f"child image of {target_id}", im["approval_status"], lbl)
                vs_rows = conn.execute("SELECT id, shot_id, take_number, video_path, approval_status FROM video_shots WHERE shot_id = ?", (target_id,)).fetchall()
                for vs in _pick_active_takes(vs_rows, lambda r: r["shot_id"]):
                    lbl = Path(vs["video_path"]).stem if vs["video_path"] else f"{vs['shot_id']} video take {vs['take_number']}"
                    _add("video_shot", vs["id"], vs["shot_id"], f"child video of {target_id}", vs["approval_status"], lbl)
                au_rows = conn.execute("SELECT id, shot_id, stem_type, language, take_number, audio_path, approval_status FROM audio_shots WHERE shot_id = ?", (target_id,)).fetchall()
                for au in _pick_active_takes(au_rows, lambda r: (r["shot_id"], r["stem_type"], r["language"])):
                    lbl = Path(au["audio_path"]).stem if au["audio_path"] else f"{au['shot_id']} {au['stem_type']} take {au['take_number']}"
                    _add("audio_shot", au["id"], au["shot_id"], f"child audio of {target_id}", au["approval_status"], lbl)
                for ch in conn.execute("SELECT shot_id, approval_status FROM shots WHERE chained_from_shot_id = ?", (target_id,)).fetchall():
                    _add("shot", ch["shot_id"], ch["shot_id"], f"chained from {target_id}", ch["approval_status"], ch["shot_id"])

        return deps

    def add_signal(
        self,
        target_table: str,
        target_id: str,
        scene_id: str = "",
        shot_id: Optional[str] = None,
        signal_type: str = "regenerate",
        instruction: str = "",
    ) -> Dict[str, Any]:
        """Insert a human-to-agent signal into the signals queue table."""
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            resolved_target = target_id
            if target_table.lower() == "asset":
                aid = self._resolve_asset_id(conn, target_id)
                if not aid:
                    tok = (target_id or "").strip()
                    arow = conn.execute(
                        """
                        SELECT asset_id FROM assets
                        WHERE LOWER(name) = LOWER(?)
                           OR LOWER(COALESCE(media_uri, '')) = LOWER(?)
                           OR LOWER(COALESCE(media_uri, '')) LIKE '%/' || LOWER(?)
                        LIMIT 1
                        """,
                        (tok, tok, tok),
                    ).fetchone()
                    if arow:
                        aid = str(arow["asset_id"])
                if aid:
                    resolved_target = aid
            resolved_scene = scene_id
            resolved_shot = shot_id
            if target_table in ("image_shot", "video_shot", "audio_shot") and str(resolved_target).isdigit():
                tbl = {"image_shot": "image_shots", "video_shot": "video_shots", "audio_shot": "audio_shots"}[target_table]
                row = conn.execute(f"SELECT shot_id FROM {tbl} WHERE id = ?", (int(resolved_target),)).fetchone()
                if row and row["shot_id"]:
                    resolved_shot = row["shot_id"]
            elif not resolved_shot and target_table == "shot":
                resolved_shot = resolved_target

            if resolved_shot:
                srow = conn.execute("SELECT shot_id, scene_id FROM shots WHERE shot_id = ?", (resolved_shot,)).fetchone()
                if not srow:
                    stripped = re.sub(r"_frame_[0N]$", "", str(resolved_shot), flags=re.IGNORECASE)
                    if stripped != resolved_shot:
                        srow = conn.execute("SELECT shot_id, scene_id FROM shots WHERE shot_id = ?", (stripped,)).fetchone()
                if srow:
                    resolved_shot = srow["shot_id"]
                    if not resolved_scene:
                        resolved_scene = srow["scene_id"]
                else:
                    resolved_shot = None

            cur = conn.execute(
                """
                INSERT INTO signals (scene_id, shot_id, target_table, target_id, signal_type, instruction, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (resolved_scene or "", resolved_shot, target_table, str(resolved_target), signal_type, instruction, now),
            )
            sig = dict(conn.execute("SELECT * FROM signals WHERE id = ?", (cur.lastrowid,)).fetchone())
        sig["dependents"] = self.find_dependents(sig["target_table"], sig["target_id"])
        return sig

    def list_signals(self, shot_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Return all pending signals ordered oldest-first, enriched with DB-discovered dependents."""
        with self._connect() as conn:
            if shot_id:
                rows = conn.execute("SELECT * FROM signals WHERE shot_id = ? ORDER BY id ASC", (shot_id,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM signals ORDER BY id ASC").fetchall()
            signals = [dict(r) for r in rows]
        for sig in signals:
            sig["dependents"] = self.find_dependents(sig["target_table"], sig["target_id"])
        return signals

    def delete_signal(self, signal_id: int) -> Dict[str, Any]:
        """Delete an executed signal, first saving its instruction as the target's review_note.

        This keeps the human "why" next to the take it was about, so rejected takes
        stay useful for later prompt/failure analysis.
        """
        note_saved = False
        with self._connect() as conn:
            sig = conn.execute("SELECT * FROM signals WHERE id = ?", (int(signal_id),)).fetchone()
            if sig and (sig["instruction"] or "").strip():
                note = f"[{sig['signal_type']}] {sig['instruction'].strip()}"
                target = {
                    "image_shot": ("image_shots", "id"),
                    "video_shot": ("video_shots", "id"),
                    "audio_shot": ("audio_shots", "id"),
                    "shot": ("shots", "shot_id"),
                    "asset": ("assets", "asset_id"),
                }.get(sig["target_table"])
                key_val = None
                if target:
                    table, key = target
                    key_val = int(sig["target_id"]) if key == "id" else sig["target_id"]
                if sig["target_table"] == "shot":
                    # Shot targets may point at a keyframe (SHOT_frame_0 / SHOT_frame_N__take2):
                    # save the note on the image take that was active when the signal was sent.
                    m = re.match(r"^(.+?)_frame_([0Nn])(?:__take(\d+))?$", str(sig["target_id"]))
                    if m:
                        base, role, take = m.group(1), f"frame_{m.group(2).upper()}", m.group(3)
                        if take:
                            img = conn.execute(
                                "SELECT id FROM image_shots WHERE shot_id = ? AND frame_role = ? AND take_number = ?",
                                (base, role, int(take)),
                            ).fetchone()
                        else:
                            # Latest take that already existed when the signal was created.
                            img = conn.execute(
                                """
                                SELECT id FROM image_shots WHERE shot_id = ? AND frame_role = ?
                                ORDER BY (COALESCE(created_at, '') <= ?) DESC, take_number DESC LIMIT 1
                                """,
                                (base, role, sig["created_at"] or ""),
                            ).fetchone()
                        if img:
                            table, key, key_val = "image_shots", "id", int(img["id"])
                        else:
                            table, key, key_val = "shots", "shot_id", base
                        target = (table, key)
                if target:
                    cur = conn.execute(
                        f"""
                        UPDATE {table} SET review_note = CASE
                            WHEN COALESCE(review_note, '') = '' THEN ?
                            WHEN instr(review_note, ?) > 0 THEN review_note
                            ELSE review_note || char(10) || ?
                        END
                        WHERE {key} = ?
                        """,
                        (note, note, note, key_val),
                    )
                    note_saved = cur.rowcount > 0
            conn.execute("DELETE FROM signals WHERE id = ?", (int(signal_id),))
        return {"deleted": True, "id": int(signal_id), "review_note_saved": note_saved}

    def add_audio_take(
        self,
        shot_id: str,
        audio_path: str,
        language: str = "en",
        stem_type: str = "DX",
        cue_id: str = "",
        provider: str = "human_mic",
        model: str = "human_mic",
        prompt: str = "",
        approval_status: str = "locked",
        provider_handle: str = "",
        credits: int = 0,
        cost_usd: float = 0.0,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Insert a new audio take and enforce single-lock per (shot_id, stem_type, language, cue_id)."""
        now = datetime.now(timezone.utc).isoformat()
        norm_model = _normalize_model_name(model)
        norm_prov = _infer_provider(norm_model, provider)
        lang_norm = (language or "").strip().lower()
        stem_norm = (stem_type or "DX").strip().upper()
        if stem_norm == "DX":
            lang_norm = lang_norm or "en"
            eff_cue = (cue_id or "").strip()
        else:
            eff_cue = (cue_id or "").strip() or (Path(audio_path).stem if (audio_path or "").strip() else (provider_handle or stem_norm.lower()))
        with self._connect() as conn:
            if (audio_path or "").strip():
                conflict = conn.execute(
                    """
                    SELECT id FROM audio_shots
                    WHERE audio_path = ?
                      AND NOT (shot_id = ? AND stem_type = ? AND COALESCE(language, '') = ? AND COALESCE(cue_id, '') = ?)
                    """,
                    (audio_path, shot_id, stem_norm, lang_norm, eff_cue),
                ).fetchone()
                if conflict:
                    raise ValueError(f"Audio path '{audio_path}' is already owned by another audio_shots slot (id={conflict['id']}).")
            existing_shot = conn.execute("SELECT scene_id FROM shots WHERE shot_id = ?", (shot_id,)).fetchone()
            if existing_shot:
                scene_id = existing_shot["scene_id"]
            else:
                scene_id = "_".join(shot_id.split("_")[:2]) if "_" in shot_id else "SCENE_01"
                idx_m = re.search(r"SHOT_(\d+)", shot_id, re.I)
                shot_num = int(idx_m.group(1)) if idx_m else 1
                conn.execute(
                    "INSERT OR IGNORE INTO scenes (scene_id, narrative_title, updated_at) VALUES (?, ?, ?)",
                    (scene_id, scene_id, now),
                )
                conn.execute(
                    "INSERT OR IGNORE INTO shots (shot_id, scene_id, shot_number, shot_type, updated_at) VALUES (?, ?, ?, 'video', ?)",
                    (shot_id, scene_id, shot_num, now),
                )
            max_row = conn.execute(
                "SELECT COALESCE(MAX(take_number), 0) AS m FROM audio_shots WHERE shot_id = ? AND stem_type = ? AND COALESCE(language, '') = ? AND COALESCE(cue_id, '') = ?",
                (shot_id, stem_norm, lang_norm, eff_cue),
            ).fetchone()
            next_take = int(max_row["m"]) + 1
            if approval_status == "locked":
                conn.execute(
                    "UPDATE audio_shots SET approval_status = 'approved' WHERE shot_id = ? AND stem_type = ? AND COALESCE(language, '') = ? AND COALESCE(cue_id, '') = ? AND approval_status = 'locked'",
                    (shot_id, stem_norm, lang_norm, eff_cue),
                )
            has_audio = 1 if (audio_path or "").strip() else 0
            meta_json = json.dumps(metadata or {}, ensure_ascii=False)
            cur = conn.execute(
                """
                INSERT INTO audio_shots (
                    shot_id, stem_type, language, cue_id, take_number, provider, model, prompt,
                    audio_path, has_audio, provider_handle, credits, cost_usd, approval_status, metadata_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (shot_id, stem_norm, lang_norm, eff_cue, next_take, norm_prov, norm_model, prompt, audio_path, has_audio, provider_handle, credits, float(cost_usd or 0.0), approval_status, meta_json, now),
            )
            row = dict(conn.execute("SELECT * FROM audio_shots WHERE id = ?", (cur.lastrowid,)).fetchone())
        return row

    @staticmethod
    def _annotate_canonical_slots(rows: List[Dict[str, Any]], key_fn, path_col: Optional[str] = None) -> None:
        """Annotate each row with slot_key and is_canonical (single canonical take per slot: locked > highest approved)."""
        groups: Dict[str, List[Dict[str, Any]]] = {}
        for r in rows:
            sk = key_fn(r)
            r["slot_key"] = sk
            r["is_canonical"] = False
            groups.setdefault(sk, []).append(r)
        for grp in groups.values():
            pool = [r for r in grp if (not path_col or str(r.get(path_col) or "").strip())]
            ordered = sorted(pool, key=lambda r: (int(r.get("take_number") or 1), int(r.get("id") or 0)))
            locked = [r for r in ordered if r.get("approval_status") == "locked"]
            approved = [r for r in ordered if r.get("approval_status") == "approved"]
            winner = locked[-1] if locked else (approved[-1] if approved else None)
            if winner is not None:
                winner["is_canonical"] = True

    def query_dashboard(self, query: str = "", status_filter: str = "all") -> Dict[str, Any]:
        """Return full normalized DB snapshot + optional RAG search matches for the Studio DB Visualizer."""
        with self._connect() as conn:
            assets = [dict(r) for r in conn.execute("SELECT * FROM assets ORDER BY category, asset_id").fetchall()]
            asset_takes = [dict(r) for r in conn.execute("SELECT * FROM asset_takes ORDER BY asset_id, take_number, id").fetchall()]
            scenes = [dict(r) for r in conn.execute("SELECT * FROM scenes ORDER BY scene_id").fetchall()]
            shots = [dict(r) for r in conn.execute("SELECT * FROM shots ORDER BY scene_id, shot_number, shot_id").fetchall()]
            image_shots = [dict(r) for r in conn.execute("SELECT * FROM image_shots ORDER BY shot_id, frame_role, take_number, id").fetchall()]
            video_shots = [dict(r) for r in conn.execute("SELECT * FROM video_shots ORDER BY shot_id, take_number, id").fetchall()]
            audio_shots = [dict(r) for r in conn.execute("SELECT * FROM audio_shots ORDER BY shot_id, stem_type, cue_id, take_number, id").fetchall()]
            slot_rows = [dict(r) for r in conn.execute(
                """SELECT s.*, c.row_id IS NOT NULL AS is_canonical
                   FROM media_take_slots s LEFT JOIN canonical_media_takes c
                     ON s.table_name = c.table_name AND s.row_id = c.row_id"""
            )]
            video_refs = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT r.*, img.image_path AS ref_image_path, img.frame_role AS ref_frame_role,
                           ast.asset_tag AS ref_asset_tag, ast.name AS ref_asset_name
                    FROM video_shot_references r
                    LEFT JOIN image_shots img ON r.image_shot_id = img.id
                    LEFT JOIN assets ast ON r.asset_id = ast.asset_id
                    ORDER BY r.video_shot_id, r.id
                    """
                ).fetchall()
            ]
            image_refs = [dict(r) for r in conn.execute(
                """SELECT r.*, img.image_path AS ref_image_path, ast.asset_tag AS ref_asset_tag
                   FROM image_shot_references r
                   LEFT JOIN image_shots img ON r.ref_image_shot_id = img.id
                   LEFT JOIN assets ast ON r.asset_id = ast.asset_id ORDER BY r.image_shot_id, r.id"""
            )]

        refs_by_video: Dict[int, List[Dict[str, Any]]] = {}
        for ref in video_refs:
            refs_by_video.setdefault(ref["video_shot_id"], []).append(ref)
        for v in video_shots:
            v["references"] = refs_by_video.get(v["id"], [])
        refs_by_image: Dict[int, List[Dict[str, Any]]] = {}
        for ref in image_refs:
            refs_by_image.setdefault(ref["image_shot_id"], []).append(ref)
        for image in image_shots:
            image["references"] = refs_by_image.get(image["id"], [])

        shots_by_scene: Dict[str, List[str]] = {}
        for sh in shots:
            shots_by_scene.setdefault(sh["scene_id"], []).append(sh["shot_id"])
            sh.pop("searchable_text", None)
            for jkey in ["character_tags_json", "prop_tags_json", "transition_json"]:
                if jkey in sh and sh[jkey]:
                    try:
                        sh[jkey.replace("_json", "")] = json.loads(sh[jkey])
                    except Exception:
                        pass
        for sc in scenes:
            sc["shot_ids"] = shots_by_scene.get(sc["scene_id"], [])

        for a in assets:
            if not a.get("asset_tag") and a.get("flow_tag"):
                a["asset_tag"] = a["flow_tag"]
            if a.get("rejected_takes_json"):
                try:
                    a["rejected_takes"] = json.loads(a["rejected_takes_json"])
                except Exception:
                    a["rejected_takes"] = []

        slot_lookup = {(r["table_name"], r["row_id"]): r for r in slot_rows}
        for table, rows in (("image_shots", image_shots), ("video_shots", video_shots),
                            ("audio_shots", audio_shots), ("asset_takes", asset_takes)):
            for row in rows:
                slot = slot_lookup[(table, row["id"])]
                row["slot_key"] = slot["slot_key"]
                row["is_canonical"] = bool(slot["is_canonical"])

        if status_filter and status_filter != "all":
            assets = [a for a in assets if (a.get("approval_status") or "pending") == status_filter]
            asset_takes = [at for at in asset_takes if (at.get("approval_status") or "pending") == status_filter]
            shots = [sh for sh in shots if (sh.get("approval_status") or "pending") == status_filter]
            image_shots = [im for im in image_shots if (im.get("approval_status") or "pending") == status_filter]
            video_shots = [vi for vi in video_shots if (vi.get("approval_status") or "pending") == status_filter]
            audio_shots = [au for au in audio_shots if (au.get("approval_status") or "pending") == status_filter]

        search_results = None
        if query.strip():
            search_results = self.rag_search(query=query.strip(), top_k=15)

        signals = self.list_signals()
        all_items = shots + image_shots + video_shots + audio_shots + assets
        stats = {
            "total_assets": len(assets),
            "total_asset_takes": len(asset_takes),
            "total_scenes": len(scenes),
            "total_shots": len(shots),
            "total_image_shots": len(image_shots),
            "total_video_shots": len(video_shots),
            "total_audio_shots": len(audio_shots),
            "total_signals": len(signals),
            "approved": sum(1 for x in all_items if x.get("approval_status") == "approved"),
            "locked": sum(1 for x in all_items if x.get("approval_status") == "locked"),
            "rejected": sum(1 for x in all_items if x.get("approval_status") == "rejected"),
            "pending": sum(1 for x in all_items if (x.get("approval_status") or "pending") == "pending"),
        }

        credits_summary = self._build_credits_summary(image_shots, video_shots, audio_shots, asset_takes)
        consistency = self._audit_take_consistency({
            "image_shots": image_shots, "video_shots": video_shots,
            "audio_shots": audio_shots, "asset_takes": asset_takes,
        })

        return {
            "database_path": str(self.db_path),
            "stats": stats,
            "credits_summary": credits_summary,
            "consistency": consistency,
            "assets": assets,
            "asset_takes": asset_takes,
            "scenes": scenes,
            "shots": shots,
            "image_shots": image_shots,
            "video_shots": video_shots,
            "audio_shots": audio_shots,
            "signals": signals,
            "search_results": search_results,
        }

    def _audit_take_consistency(self, tables: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        issues: List[Dict[str, Any]] = []
        paths = {"image_shots": "image_path", "video_shots": "video_path",
                 "audio_shots": "audio_path", "asset_takes": "media_uri"}
        for table, rows in tables.items():
            seen = set()
            for row in rows:
                slot = row.get("slot_key", "")
                identity = (slot, row["take_number"])
                def issue(code, message, severity="warning"):
                    issues.append({"table": table, "id": row["id"], "slot_key": slot,
                                   "code": code, "severity": severity, "message": message})
                if identity in seen:
                    issue("duplicate_take", "Duplicate take number within a slot.", "error")
                seen.add(identity)
                uri = str(row.get(paths[table]) or "").strip()
                if row["take_number"] < 1:
                    issue("invalid_take", "Take numbers must be positive.", "error")
                if uri and not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", uri):
                    if not (self.db_path.parent / uri).is_file():
                        issue("missing_media", f"Media file is unavailable: {uri}", "error" if row.get("is_canonical") else "warning")
                if row.get("is_canonical") and not str(row.get("prompt") or "").strip():
                    issue("missing_prompt", "The original generation prompt was not recorded.")
                if table == "video_shots" and row.get("is_canonical"):
                    mode = row.get("conditioning_mode")
                    if not mode:
                        issue("unknown_conditioning", "The original conditioning mode was not recorded.")
                    if mode in ("start_end_frames", "start_frame_only"):
                        if not row.get("first_image_shot_id") and not row.get("first_frame_path"):
                            issue("missing_first_frame", "The generated video's original start-frame reference was not recorded.")
                        if mode == "start_end_frames" and not row.get("last_image_shot_id") and not row.get("last_frame_path"):
                            issue("missing_last_frame", "The generated video's original end-frame reference was not recorded.")
        return {"errors": sum(i["severity"] == "error" for i in issues),
                "warnings": sum(i["severity"] == "warning" for i in issues), "issues": issues}

    def repair_db(self, dry_run: bool = False) -> Dict[str, Any]:
        """Repair duplicate paths, colliding take_numbers, missing SFX cue_ids, junk assets, multi-canonical slots, and seed asset_takes."""
        report: Dict[str, Any] = {
            "database": str(self.db_path),
            "dry_run": dry_run,
            "backup_path": None,
            "cue_ids_backfilled": 0,
            "duplicate_paths_cleared": {"image_shots": 0, "video_shots": 0, "audio_shots": 0},
            "take_numbers_renumbered": {"image_shots": 0, "video_shots": 0, "audio_shots": 0},
            "junk_assets_merged": [],
            "categories_normalized": 0,
            "canonical_slots_resolved": {"image_shots": 0, "video_shots": 0, "audio_shots": 0},
            "asset_takes_seeded": 0,
            "paths_normalized": 0,
            "asset_tags_normalized": 0,
            "unresolved_asset_tags": [],
            "indexes_created": False,
        }
        now = datetime.now(timezone.utc)
        if not dry_run and self.db_path.exists():
            backup = self.db_path.with_name(f"{self.db_path.stem}.backup-{now.strftime('%Y%m%d-%H%M%S')}{self.db_path.suffix}")
            with self._connect() as source, sqlite3.connect(backup) as dest:
                source.backup(dest)
            report["backup_path"] = str(backup)

        conn = self._connect()
        try:
            conn.execute("BEGIN")

            # Legacy imports sometimes retained the old project folder prefix.
            for table, path_col in (("image_shots", "image_path"), ("video_shots", "video_path"),
                                    ("audio_shots", "audio_path"), ("asset_takes", "media_uri")):
                for row in conn.execute(f"SELECT id, {path_col} AS path FROM {table}").fetchall():
                    raw = row["path"] or ""
                    parts = Path(raw).parts
                    if "assets" not in parts or raw.startswith("assets/"):
                        continue
                    relative = Path(*parts[parts.index("assets"):]).as_posix()
                    if not (self.db_path.parent / relative).is_file():
                        continue
                    conflict = conn.execute(
                        f"SELECT id FROM {table} WHERE {path_col} = ? AND id != ?", (relative, row["id"])
                    ).fetchone()
                    if conflict:
                        conn.execute(
                            f"UPDATE {table} SET {path_col} = '', review_note = "
                            "COALESCE(review_note, '') || ? WHERE id = ?",
                            (f"\nLegacy path alias {raw}; media retained on row {conflict['id']}.", row["id"]),
                        )
                    else:
                        conn.execute(f"UPDATE {table} SET {path_col} = ? WHERE id = ?", (relative, row["id"]))
                    report["paths_normalized"] += 1

            # 1. Backfill cue_id on non-DX audio_shots
            for au in conn.execute("SELECT id, stem_type, audio_path, provider_handle, cue_id FROM audio_shots").fetchall():
                stem = (au["stem_type"] or "DX").upper()
                if stem != "DX" and not (au["cue_id"] or "").strip():
                    cue = Path(au["audio_path"]).stem if (au["audio_path"] or "").strip() else (au["provider_handle"] or stem.lower())
                    conn.execute("UPDATE audio_shots SET cue_id = ? WHERE id = ?", (cue, au["id"]))
                    report["cue_ids_backfilled"] += 1

            # 2. Clear duplicate file paths on older/lower-ranked takes
            status_rank = {"locked": 3, "approved": 2, "pending": 1, "rejected": 0}
            for tbl, path_col in [("image_shots", "image_path"), ("video_shots", "video_path"), ("audio_shots", "audio_path")]:
                dups = conn.execute(
                    f"SELECT {path_col} AS p FROM {tbl} WHERE TRIM(COALESCE({path_col}, '')) != '' GROUP BY {path_col} HAVING COUNT(*) > 1"
                ).fetchall()
                for d in dups:
                    rows = conn.execute(f"SELECT * FROM {tbl} WHERE {path_col} = ?", (d["p"],)).fetchall()
                    ordered = sorted(
                        rows,
                        key=lambda r: (
                            status_rank.get((r["approval_status"] or "pending").lower(), 0),
                            int(r["take_number"] or 1),
                            int(r["id"]),
                        ),
                    )
                    keeper = ordered[-1]
                    for loser in ordered[:-1]:
                        note_add = f"file overwritten by take {keeper['take_number']}"
                        prev_note = (loser["review_note"] or "").strip()
                        new_note = f"{prev_note}\n{note_add}".strip() if note_add not in prev_note else prev_note
                        if tbl == "audio_shots":
                            conn.execute(
                                "UPDATE audio_shots SET audio_path = '', has_audio = 0, review_note = ? WHERE id = ?",
                                (new_note, loser["id"]),
                            )
                        else:
                            conn.execute(
                                f"UPDATE {tbl} SET {path_col} = '', review_note = ? WHERE id = ?",
                                (new_note, loser["id"]),
                            )
                        report["duplicate_paths_cleared"][tbl] += 1

            # 3. Renumber colliding take_numbers within each slot
            slot_specs = [
                ("image_shots", "shot_id, frame_role", lambda r: (r["shot_id"], r["frame_role"])),
                ("video_shots", "shot_id", lambda r: (r["shot_id"],)),
                ("audio_shots", "shot_id, stem_type, COALESCE(language, ''), COALESCE(cue_id, '')", lambda r: (r["shot_id"], (r["stem_type"] or "DX").upper(), (r["language"] or "").lower(), r["cue_id"] or "")),
            ]
            for tbl, _, key_fn in slot_specs:
                rows = conn.execute(f"SELECT * FROM {tbl} ORDER BY take_number ASC, created_at ASC, id ASC").fetchall()
                groups: Dict[Any, List[sqlite3.Row]] = {}
                for r in rows:
                    groups.setdefault(key_fn(r), []).append(r)
                for grp in groups.values():
                    takes = [int(r["take_number"] or 1) for r in grp]
                    if len(takes) != len(set(takes)):
                        for new_idx, r in enumerate(grp, start=1):
                            if int(r["take_number"] or 1) != new_idx:
                                conn.execute(f"UPDATE {tbl} SET take_number = ? WHERE id = ?", (new_idx, r["id"]))
                                report["take_numbers_renumbered"][tbl] += 1

            # 4. Normalize asset categories & merge junk path-named / duplicate assets
            cat_map = {"characters": "character", "locations": "location", "props": "prop", "voices": "voice"}
            for a in conn.execute("SELECT asset_id, category FROM assets").fetchall():
                norm_cat = cat_map.get((a["category"] or "").strip().lower())
                if norm_cat and norm_cat != a["category"]:
                    conn.execute("UPDATE assets SET category = ? WHERE asset_id = ?", (norm_cat, a["asset_id"]))
                    report["categories_normalized"] += 1

            all_assets = conn.execute("SELECT * FROM assets").fetchall()
            clean_assets = [a for a in all_assets if "/" not in a["asset_id"] and " " not in a["asset_id"] and "(" not in a["asset_id"]]
            junk_assets = [a for a in all_assets if "/" in a["asset_id"] or " " in a["asset_id"] or "(" in a["asset_id"]]
            for junk in junk_assets:
                jid = junk["asset_id"]
                target_id = None
                paren_tag = re.search(r"\((@[a-zA-Z0-9_]+)\)", jid)
                if paren_tag:
                    t = paren_tag.group(1).lower()
                    hit = next((c for c in clean_assets if (c["asset_tag"] or "").lower() == t or (c["flow_tag"] or "").lower() == t), None)
                    if hit:
                        target_id = hit["asset_id"]
                if not target_id:
                    stem = Path(junk["media_uri"] or jid).stem.lower()
                    hit = next(
                        (
                            c for c in clean_assets
                            if c["asset_id"].lower() == stem
                            or (c["asset_tag"] or "").lstrip("@").lower() == stem
                            or (c["media_uri"] and Path(c["media_uri"]).stem.lower() == stem)
                        ),
                        None,
                    )
                    if hit:
                        target_id = hit["asset_id"]
                if target_id and target_id != jid:
                    for sa in conn.execute("SELECT id, shot_id, role FROM shot_assets WHERE asset_id = ?", (jid,)).fetchall():
                        conn.execute("INSERT OR IGNORE INTO shot_assets (shot_id, asset_id, role) VALUES (?, ?, ?)", (sa["shot_id"], target_id, sa["role"]))
                        conn.execute("DELETE FROM shot_assets WHERE id = ?", (sa["id"],))
                    for ir in conn.execute("SELECT id, image_shot_id, input_role FROM image_shot_references WHERE asset_id = ?", (jid,)).fetchall():
                        exists = conn.execute(
                            "SELECT id FROM image_shot_references WHERE image_shot_id = ? AND input_role = ? AND asset_id = ?",
                            (ir["image_shot_id"], ir["input_role"], target_id),
                        ).fetchone()
                        if exists:
                            conn.execute("DELETE FROM image_shot_references WHERE id = ?", (ir["id"],))
                        else:
                            conn.execute("UPDATE image_shot_references SET asset_id = ? WHERE id = ?", (target_id, ir["id"]))
                    for vr in conn.execute("SELECT id, video_shot_id, input_role FROM video_shot_references WHERE asset_id = ?", (jid,)).fetchall():
                        exists = conn.execute(
                            "SELECT id FROM video_shot_references WHERE video_shot_id = ? AND input_role = ? AND asset_id = ?",
                            (vr["video_shot_id"], vr["input_role"], target_id),
                        ).fetchone()
                        if exists:
                            conn.execute("DELETE FROM video_shot_references WHERE id = ?", (vr["id"],))
                        else:
                            conn.execute("UPDATE video_shot_references SET asset_id = ? WHERE id = ?", (target_id, vr["id"]))
                    conn.execute("UPDATE signals SET target_id = ? WHERE target_table = 'asset' AND target_id = ?", (target_id, jid))
                    conn.execute("DELETE FROM assets WHERE asset_id = ?", (jid,))
                    report["junk_assets_merged"].append({"from": jid, "to": target_id})

            assets = {a["asset_id"]: a for a in conn.execute("SELECT * FROM assets")}
            aliases: Dict[str, set] = {}
            for asset_id, asset in assets.items():
                for alias in (asset_id, asset["asset_tag"], asset["flow_tag"], asset["name"]):
                    if alias:
                        aliases.setdefault(alias.strip().lstrip("@").lower(), set()).add(asset_id)

            def normalize_tag(value, shot_id, field):
                matches = aliases.get(value.strip().lstrip("@").lower(), set())
                if len(matches) == 1:
                    asset = assets[next(iter(matches))]
                    tag = asset["asset_tag"] or asset["flow_tag"]
                    if tag:
                        if tag != value:
                            report["asset_tags_normalized"] += 1
                        return tag
                report["unresolved_asset_tags"].append(
                    {"shot_id": shot_id, "field": field, "value": value,
                     "reason": "ambiguous" if len(matches) > 1 else "unregistered"}
                )
                return value

            for shot in conn.execute("SELECT * FROM shots").fetchall():
                updates = {}
                for field in ("location_tag", "character_tags_json", "prop_tags_json"):
                    raw = shot[field]
                    if field == "location_tag":
                        normalized = normalize_tag(raw, shot["shot_id"], field) if raw else raw
                    else:
                        values = json.loads(raw or "[]")
                        normalized = json.dumps(
                            [normalize_tag(value, shot["shot_id"], field) for value in values],
                            ensure_ascii=False,
                        )
                        if json.loads(normalized) == values:
                            continue
                    if normalized != raw:
                        updates[field] = normalized
                if updates:
                    conn.execute(
                        f"UPDATE shots SET {', '.join(f'{field} = ?' for field in updates)} WHERE shot_id = ?",
                        (*updates.values(), shot["shot_id"]),
                    )
                    self.rebuild_shot_searchable_text(conn, shot["shot_id"])

            # 5. Resolve multi-canonical slots (ensure single 'locked' winner when >1 approved/locked)
            for tbl, _, key_fn in slot_specs:
                rows = conn.execute(f"SELECT * FROM {tbl} ORDER BY take_number ASC, id ASC").fetchall()
                groups = {}
                for r in rows:
                    groups.setdefault(key_fn(r), []).append(r)
                for grp in groups.values():
                    canon_pool = [r for r in grp if r["approval_status"] == "locked"]
                    if len(canon_pool) > 1:
                        winner = max(
                            canon_pool,
                            key=lambda r: (1 if r["approval_status"] == "locked" else 0, int(r["take_number"] or 1), int(r["id"])),
                        )
                        if winner["approval_status"] != "locked":
                            conn.execute(f"UPDATE {tbl} SET approval_status = 'locked' WHERE id = ?", (winner["id"],))
                        for r in canon_pool:
                            if r["id"] != winner["id"] and r["approval_status"] == "locked":
                                conn.execute(f"UPDATE {tbl} SET approval_status = 'approved' WHERE id = ?", (r["id"],))
                        report["canonical_slots_resolved"][tbl] += 1

            # 6. Seed asset_takes for any asset without takes
            for a in conn.execute("SELECT * FROM assets ORDER BY asset_id").fetchall():
                existing_cnt = conn.execute("SELECT COUNT(*) AS c FROM asset_takes WHERE asset_id = ?", (a["asset_id"],)).fetchone()["c"]
                if existing_cnt > 0:
                    continue
                takes_to_add: List[Tuple[str, str]] = []
                try:
                    rej = json.loads(a["rejected_takes_json"] or "[]")
                except Exception:
                    rej = []
                for uri in rej:
                    if isinstance(uri, str) and uri.strip() and uri.strip() != (a["media_uri"] or "").strip():
                        takes_to_add.append((uri.strip(), "rejected"))
                if (a["media_uri"] or "").strip() or (a["locking_prompt"] or "").strip():
                    takes_to_add.append(((a["media_uri"] or "").strip(), a["approval_status"] or "pending"))
                for t_idx, (uri, st) in enumerate(takes_to_add, start=1):
                    conn.execute(
                        """
                        INSERT INTO asset_takes (
                            asset_id, take_number, provider, model, prompt, media_uri,
                            provider_handle, approval_status, created_at
                        ) VALUES (?, ?, ?, '', ?, ?, ?, ?, ?)
                        """,
                        (a["asset_id"], t_idx, a["provider"] or "", a["locking_prompt"] or "", uri, a["provider_handle"] or "", st, a["updated_at"] or now.isoformat()),
                    )
                    report["asset_takes_seeded"] += 1

            if not dry_run:
                self._ensure_v2_indexes(conn, strict=True)
                report["indexes_created"] = True
                conn.commit()
            else:
                conn.rollback()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

        return report

    @staticmethod
    def _build_credits_summary(
        image_shots: List[Dict[str, Any]],
        video_shots: List[Dict[str, Any]],
        audio_shots: List[Dict[str, Any]],
        asset_takes: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """Compute exact per-stage and per-item credit and USD cost rollups from actual take rows."""
        generations: Dict[str, int] = {}
        details: Dict[str, Dict[str, Any]] = {}
        stages: Dict[str, int] = {
            "stage1Script": 0,
            "stage2Plates": 0,
            "stage3Keyframes": 0,
            "stage4Video": 0,
            "stage5Audio": 0,
        }
        stages_cost_usd: Dict[str, float] = {
            "stage1Script": 0.0,
            "stage2Plates": 0.0,
            "stage3Keyframes": 0.0,
            "stage4Video": 0.0,
            "stage5Audio": 0.0,
        }
        total_wasted = 0
        total_wasted_usd = 0.0
        total_regens = 0

        def _summarize_group(gen_key: str, stage_key: str, rows: List[Dict[str, Any]]) -> None:
            nonlocal total_wasted, total_wasted_usd, total_regens
            if not rows:
                return
            take_credits = [max(0, int(r.get("credits") or 0)) for r in rows]
            take_usd = [max(0.0, float(r.get("cost_usd") or 0.0)) for r in rows]
            total_gen = sum(take_credits)
            total_gen_usd = sum(take_usd)
            active = next((r for r in rows if r.get("is_canonical")), None)
            display = active or rows[-1]
            active_credits = max(0, int(active.get("credits") or 0)) if active else 0
            active_usd = max(0.0, float(active.get("cost_usd") or 0.0)) if active else 0.0
            wasted = max(0, total_gen - active_credits)
            wasted_usd = max(0.0, total_gen_usd - active_usd)
            regens = sum(1 for r in rows if r.get("_is_regen"))
            model = str(display.get("model") or "").strip()
            provider = _infer_provider(model, str(display.get("provider") or "").strip()) or "unknown"

            generations[gen_key] = total_gen
            stages[stage_key] += total_gen
            stages_cost_usd[stage_key] += total_gen_usd
            total_wasted += wasted
            total_wasted_usd += wasted_usd
            total_regens += regens
            entry: Dict[str, Any] = {
                "unitCost": active_credits,
                "regens": regens,
                "totalCredits": total_gen,
                "wastedCredits": wasted,
                "unitCostUsd": round(active_usd, 6),
                "totalCostUsd": round(total_gen_usd, 6),
                "wastedCostUsd": round(wasted_usd, 6),
                "provider": provider,
            }
            if model:
                entry["model"] = model
            details[gen_key] = entry

        tables = [
            (image_shots, lambda r: f"{r['shot_id']}:{r['frame_role']}", "image_path"),
            (video_shots, lambda r: str(r["shot_id"]), "video_path"),
            (audio_shots, lambda r: f"{r['shot_id']}:{(r.get('stem_type') or 'DX').upper()}:{(r.get('language') or '').lower()}:{r.get('cue_id') or ''}", "audio_path"),
            (asset_takes or [], lambda r: str(r["asset_id"]), "media_uri"),
        ]
        normalized = []
        for rows, key_fn, path_col in tables:
            copied = [dict(r) for r in rows]
            MovieContinuityDB._annotate_canonical_slots(copied, key_fn, path_col)
            for r in copied:
                r["_generated"] = bool(r.get(path_col) or r.get("provider_handle") or r.get("credits") or r.get("cost_usd"))
                if str(r.get("provider") or "").lower() in ("human_mic", "local", "kokoro"):
                    r["credits"] = 0
                    r["cost_usd"] = 0.0
            generated_slots = set()
            for r in sorted(copied, key=lambda r: (r.get("take_number") or 1, r["id"])):
                r["_is_regen"] = r["_generated"] and r["slot_key"] in generated_slots
                if r["_generated"]:
                    generated_slots.add(r["slot_key"])
            normalized.append(copied)
        image_shots, video_shots, audio_shots, asset_rows = normalized
        asset_groups: Dict[str, List[Dict[str, Any]]] = {}
        for a in asset_rows:
            asset_groups.setdefault(f"plate:{a['asset_id']}", []).append(a)
        for gk, rows in asset_groups.items():
            _summarize_group(gk, "stage2Plates", rows)

        kf_groups: Dict[str, List[Dict[str, Any]]] = {}
        for im in image_shots:
            role_suffix = "FN" if (im.get("frame_role") or "").lower() == "frame_n" else "F0"
            kf_groups.setdefault(f"kf:{im['shot_id']}:{role_suffix}", []).append(im)
        for gk, rows in kf_groups.items():
            _summarize_group(gk, "stage3Keyframes", rows)

        vid_groups: Dict[str, List[Dict[str, Any]]] = {}
        for v in video_shots:
            vid_groups.setdefault(f"video:{v['shot_id']}", []).append(v)
        for gk, rows in vid_groups.items():
            _summarize_group(gk, "stage4Video", rows)

        aud_groups: Dict[str, List[Dict[str, Any]]] = {}
        for a in audio_shots:
            # Free local/human_mic takes always have 0 cost; paid APIs (google_flow, google_tts, elevenlabs, fish_audio) keep their recorded credits/USD.
            prov = str(a.get("provider") or "").lower()
            if prov in ("human_mic", "local", "kokoro"):
                a = {**a, "credits": 0, "cost_usd": 0.0}
            stem = str(a.get("stem_type") or "DX").upper()
            aud_groups.setdefault(f"audio:{a['slot_key']}", []).append(a)
        for gk, rows in aud_groups.items():
            _summarize_group(gk, "stage5Audio", rows)

        # Build exact per-provider, per-model & per-shot breakdown directly from take rows
        # Group by (provider, gen_key) so each shot appears once per provider and regens are counted per provider.
        provider_shot_groups: Dict[Tuple[str, str], Dict[str, Any]] = {}

        def _collect_take_rows(media_type: str, rows: List[Dict[str, Any]]) -> None:
            for r in rows:
                if not r["_generated"]:
                    continue
                model = _normalize_model_name(str(r.get("model") or "").strip()) or media_type
                prov = _infer_provider(model, str(r.get("provider") or "").strip()) or "unknown"
                cr = 0 if prov in ("human_mic", "local", "kokoro") else max(0, int(r.get("credits") or 0))
                usd = 0.0 if prov in ("human_mic", "local", "kokoro") else max(0.0, float(r.get("cost_usd") or 0.0))
                if "asset_id" in r:
                    gen_key = f"plate:{r['asset_id']}"
                elif media_type == "Image":
                    role_suffix = "FN" if (r.get("frame_role") or "").lower() == "frame_n" else "F0"
                    gen_key = f"kf:{r['shot_id']}:{role_suffix}"
                elif media_type == "Video":
                    gen_key = f"video:{r['shot_id']}"
                else:
                    stem = str(r.get("stem_type") or "DX").upper()
                    gen_key = f"audio:{r['slot_key']}"

                grp = provider_shot_groups.setdefault(
                    (prov, gen_key),
                    {"provider": prov, "genKey": gen_key, "mediaType": media_type, "takes": []},
                )
                grp["takes"].append({"model": model, "credits": cr, "cost_usd": usd, "is_canonical": r["is_canonical"], "_is_regen": r["_is_regen"]})

        _collect_take_rows("Image", image_shots)
        _collect_take_rows("Video", video_shots)
        _collect_take_rows("Audio", audio_shots)
        _collect_take_rows("Image", asset_rows)

        provider_acc: Dict[str, Dict[str, Any]] = {}
        for (prov, gen_key), grp in provider_shot_groups.items():
            takes = grp["takes"]
            media_type = grp["mediaType"]
            count = len(takes)
            regens = sum(1 for t in takes if t["_is_regen"])
            total_gen = sum(t["credits"] for t in takes)
            total_gen_usd = sum(t["cost_usd"] for t in takes)
            active = next((t for t in takes if t["is_canonical"]), None)
            active_credits = active["credits"] if active else 0
            active_usd = active["cost_usd"] if active else 0.0
            wasted = max(0, total_gen - active_credits)
            wasted_usd = max(0.0, total_gen_usd - active_usd)
            effective = max(0, total_gen - wasted)
            effective_usd = max(0.0, total_gen_usd - wasted_usd)

            p_entry = provider_acc.setdefault(
                prov,
                {
                    "provider": prov, "total": 0, "effective": 0, "wasted": 0,
                    "totalCostUsd": 0.0, "effectiveCostUsd": 0.0, "wastedCostUsd": 0.0,
                    "regens": 0, "count": 0, "models": {}, "shots": [],
                },
            )
            p_entry["total"] += total_gen
            p_entry["effective"] += effective
            p_entry["wasted"] += wasted
            p_entry["totalCostUsd"] += total_gen_usd
            p_entry["effectiveCostUsd"] += effective_usd
            p_entry["wastedCostUsd"] += wasted_usd
            p_entry["regens"] += regens
            p_entry["count"] += count
            p_entry["shots"].append(
                {
                    "genKey": gen_key,
                    "mediaType": media_type,
                    "model": (active or takes[-1])["model"],
                    "count": count,
                    "regens": regens,
                    "effective": effective,
                    "wasted": wasted,
                    "total": total_gen,
                    "effectiveCostUsd": round(effective_usd, 6),
                    "wastedCostUsd": round(wasted_usd, 6),
                    "totalCostUsd": round(total_gen_usd, 6),
                }
            )

            # Attribute per-model takes and regens within this (provider, gen_key)
            by_model_takes: Dict[str, List[Dict[str, Any]]] = {}
            for t in takes:
                by_model_takes.setdefault(t["model"], []).append(t)
            for m_name, m_takes in by_model_takes.items():
                m_key = f"{media_type}::{m_name}"
                m_entry = p_entry["models"].setdefault(
                    m_key,
                    {
                        "model": m_name, "mediaType": media_type, "count": 0, "regens": 0,
                        "effective": 0, "wasted": 0, "total": 0,
                        "effectiveCostUsd": 0.0, "wastedCostUsd": 0.0, "totalCostUsd": 0.0,
                    },
                )
                m_count = len(m_takes)
                m_total = sum(t["credits"] for t in m_takes)
                m_total_usd = sum(t["cost_usd"] for t in m_takes)
                m_active = next((t for t in m_takes if t["is_canonical"]), None)
                m_wasted = max(0, m_total - (m_active["credits"] if m_active else 0))
                m_wasted_usd = max(0.0, m_total_usd - (m_active["cost_usd"] if m_active else 0.0))
                m_effective = max(0, m_total - m_wasted)
                m_effective_usd = max(0.0, m_total_usd - m_wasted_usd)
                m_entry["count"] += m_count
                m_entry["regens"] += sum(1 for t in m_takes if t["_is_regen"])
                m_entry["total"] += m_total
                m_entry["effective"] += m_effective
                m_entry["wasted"] += m_wasted
                m_entry["totalCostUsd"] += m_total_usd
                m_entry["effectiveCostUsd"] += m_effective_usd
                m_entry["wastedCostUsd"] += m_wasted_usd

        by_provider = []
        for p_entry in provider_acc.values():
            models_list = sorted(
                (
                    {
                        **m,
                        "totalCostUsd": round(m["totalCostUsd"], 6),
                        "effectiveCostUsd": round(m["effectiveCostUsd"], 6),
                        "wastedCostUsd": round(m["wastedCostUsd"], 6),
                    }
                    for m in p_entry["models"].values()
                ),
                key=lambda x: (-x["total"], -x["totalCostUsd"], -x["count"], x["model"]),
            )
            shots_list = sorted(
                p_entry["shots"],
                key=lambda x: (-x["total"], -x["totalCostUsd"], x["mediaType"], x["genKey"]),
            )
            by_provider.append(
                {
                    "provider": p_entry["provider"],
                    "total": p_entry["total"],
                    "effective": p_entry["effective"],
                    "wasted": p_entry["wasted"],
                    "totalCostUsd": round(p_entry["totalCostUsd"], 6),
                    "effectiveCostUsd": round(p_entry["effectiveCostUsd"], 6),
                    "wastedCostUsd": round(p_entry["wastedCostUsd"], 6),
                    "regens": p_entry["regens"],
                    "count": p_entry["count"],
                    "models": models_list,
                    "shots": shots_list,
                }
            )
        by_provider.sort(key=lambda x: (-x["total"], -x["totalCostUsd"], -x["count"], x["provider"]))

        total_credits = sum(stages.values())
        total_cost_usd = round(sum(stages_cost_usd.values()), 6)
        return {
            "total": total_credits,
            "wasted": total_wasted,
            "total_cost_usd": total_cost_usd,
            "wasted_cost_usd": round(total_wasted_usd, 6),
            "regens": total_regens,
            "stages": stages,
            "stages_cost_usd": {k: round(v, 6) for k, v in stages_cost_usd.items()},
            "generations": generations,
            "details": details,
            "by_provider": by_provider,
        }

    def validate_db(self) -> Dict[str, Any]:
        """Validate movie_memory.db directly (assets, shots, durations, tags, and media takes)."""
        errors: List[str] = []
        warnings: List[str] = []
        valid_statuses = {"pending", "approved", "locked", "rejected"}

        registry_path = Path(__file__).resolve().parents[2] / "model_registry.json"
        model_ceilings: Dict[str, float] = {}
        if registry_path.exists():
            try:
                reg = json.loads(registry_path.read_text(encoding="utf-8"))
                for k, v in reg.get("models", {}).items():
                    if "max_duration_sec" in v:
                        model_ceilings[k.lower()] = float(v["max_duration_sec"])
                        disp = str(v.get("display_name") or "").lower()
                        if disp:
                            model_ceilings[disp] = float(v["max_duration_sec"])
            except Exception:
                pass

        with self._connect() as conn:
            assets = [dict(r) for r in conn.execute("SELECT * FROM assets").fetchall()]
            asset_take_counts = {
                r["asset_id"]: r["cnt"]
                for r in conn.execute("SELECT asset_id, COUNT(*) AS cnt FROM asset_takes GROUP BY asset_id").fetchall()
            }
            scenes = [dict(r) for r in conn.execute("SELECT * FROM scenes").fetchall()]
            shots = [dict(r) for r in conn.execute("SELECT * FROM shots ORDER BY scene_id, shot_number").fetchall()]
            imgs = [dict(r) for r in conn.execute("SELECT * FROM image_shots").fetchall()]
            vids = [dict(r) for r in conn.execute("SELECT * FROM video_shots").fetchall()]
            canonical_video_ids = {r["row_id"] for r in conn.execute(
                "SELECT row_id FROM canonical_media_takes WHERE table_name = 'video_shots'"
            )}
            for row in conn.execute("PRAGMA foreign_key_check"):
                errors.append(f"[{row[0]}] Broken foreign key on row {row[1]} referencing {row[2]}.")
            for row in conn.execute("PRAGMA integrity_check"):
                if row[0] != "ok":
                    errors.append(f"[sqlite] {row[0]}")

        seen_tags: Dict[str, str] = {}
        for a in assets:
            aid = a.get("asset_id") or ""
            tag = a.get("asset_tag") or a.get("flow_tag") or ""
            if not tag or not tag.startswith("@"):
                errors.append(f"[assets] '{aid}' missing '@'-prefixed asset_tag ('{tag}').")
            else:
                low = tag.lower()
                if low in seen_tags:
                    errors.append(f"[assets] Duplicate asset_tag '{tag}' on '{aid}' and '{seen_tags[low]}'.")
                else:
                    seen_tags[low] = aid
            st = (a.get("approval_status") or "pending").lower()
            if st not in valid_statuses:
                errors.append(f"[assets] '{aid}' has invalid approval_status '{st}'.")
            if (a.get("media_uri") or "").strip() and asset_take_counts.get(aid, 0) == 0:
                errors.append(f"[asset_takes] Asset '{aid}' has media_uri but 0 rows in asset_takes (run db-link-media).")

        vids_by_shot: Dict[str, List[Dict[str, Any]]] = {}
        for v in vids:
            vids_by_shot.setdefault(v["shot_id"], []).append(v)
        imgs_by_shot: Dict[str, List[Dict[str, Any]]] = {}
        for im in imgs:
            imgs_by_shot.setdefault(im["shot_id"], []).append(im)

        for sh in shots:
            sid = sh["shot_id"]
            if re.search(r"(_frame_[0Nn]|__take\d+)", sid):
                errors.append(f"[shots] '{sid}' looks like a keyframe/take filename rather than a base shot_id.")
            st = (sh.get("approval_status") or "pending").lower()
            if st not in valid_statuses:
                errors.append(f"[shots] '{sid}' has invalid approval_status '{st}'.")
            loc = sh.get("location_tag") or ""
            if loc and not loc.startswith("@"):
                errors.append(f"[shots] '{sid}' location_tag '{loc}' must start with '@'.")
            dur = sh.get("duration_seconds")
            shot_vids = vids_by_shot.get(sid, [])
            active_vid = next((v for v in shot_vids if v["id"] in canonical_video_ids), None)
            ceiling = 10.0
            if active_vid and active_vid.get("model"):
                m_low = str(active_vid["model"]).lower()
                ceiling = model_ceilings.get(m_low, 15.0 if "omni 1.2" in m_low or "omni-1.2" in m_low else 10.0)
            if dur is not None and dur > ceiling:
                errors.append(f"[shots] '{sid}' duration {dur}s exceeds active model ceiling ({ceiling}s).")
            if sh.get("character_tags_json") in (None, "", "[]") and sh.get("prop_tags_json") in (None, "", "[]"):
                warnings.append(f"[shots] '{sid}' has empty character_tags_json and prop_tags_json (reduces rag-search tag recall).")
            for im in imgs_by_shot.get(sid, []):
                if im.get("approval_status") in ("approved", "locked") and not (im.get("prompt") or "").strip():
                    warnings.append(f"[image_shots] '{sid}' ({im.get('frame_role')} take {im.get('take_number')}) is {im.get('approval_status')} with empty prompt.")
            for v in shot_vids:
                if v.get("approval_status") in ("approved", "locked") and not (v.get("prompt") or "").strip():
                    warnings.append(f"[video_shots] '{sid}' (take {v.get('take_number')}) is {v.get('approval_status')} with empty prompt.")

        audit = self.query_dashboard()["consistency"]
        for issue in audit["issues"]:
            text = f"[{issue['table']}] #{issue['id']} ({issue['slot_key']}): {issue['message']}"
            (errors if issue["severity"] == "error" else warnings).append(text)
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "summary": {
                "assets": len(assets),
                "scenes": len(scenes),
                "shots": len(shots),
                "image_shots": len(imgs),
                "video_shots": len(vids),
            },
        }

    def export_manifest_dict(self) -> Dict[str, Any]:
        """Build an exporter-compatible project manifest dictionary directly from movie_memory.db."""
        with self._connect() as conn:
            assets = [dict(r) for r in conn.execute("SELECT * FROM assets ORDER BY category, asset_id").fetchall()]
            scenes = [dict(r) for r in conn.execute("SELECT * FROM scenes ORDER BY scene_id").fetchall()]
            shots = [dict(r) for r in conn.execute("SELECT * FROM shots ORDER BY scene_id, shot_number").fetchall()]
            imgs = [dict(r) for r in conn.execute("SELECT * FROM image_shots ORDER BY shot_id, frame_role, take_number").fetchall()]
            vids = [dict(r) for r in conn.execute("SELECT * FROM video_shots ORDER BY shot_id, take_number").fetchall()]
            auds = [dict(r) for r in conn.execute("SELECT * FROM audio_shots ORDER BY shot_id, stem_type, take_number").fetchall()]
            canonical_ids = {}
            for r in conn.execute("SELECT table_name, row_id FROM canonical_media_takes"):
                canonical_ids.setdefault(r["table_name"], set()).add(r["row_id"])

        cat_map = {
            "character": "characters",
            "characters": "characters",
            "location": "locations",
            "locations": "locations",
            "prop": "props",
            "props": "props",
            "voice": "voices",
            "voices": "voices",
        }
        asset_registry: Dict[str, List[Dict[str, Any]]] = {
            "characters": [],
            "locations": [],
            "props": [],
            "voices": [],
        }
        for a in assets:
            bucket = cat_map.get((a.get("category") or "").lower(), "props")
            tag = a.get("asset_tag") or a.get("flow_tag") or ""
            entry = {
                "asset_id": a["asset_id"],
                "asset_tag": tag,
                "name": a.get("name") or a["asset_id"],
                "description": a.get("description") or "",
                "locking_prompt": a.get("locking_prompt") or "",
                "provider": a.get("provider") or "",
                "provider_handle": a.get("provider_handle") or "",
                "media_uri": a.get("media_uri") or "",
            }
            if bucket == "voices":
                entry["voice_prompt"] = entry["locking_prompt"]
            asset_registry[bucket].append(entry)

        imgs_by_shot: Dict[str, Dict[str, Dict[str, Any]]] = {}
        for im in imgs:
            if im["id"] not in canonical_ids.get("image_shots", set()):
                continue
            role = im.get("frame_role") or "frame_0"
            prev = imgs_by_shot.setdefault(im["shot_id"], {}).get(role)
            if prev is None or im.get("approval_status") in ("locked", "approved"):
                imgs_by_shot[im["shot_id"]][role] = im

        vids_by_shot: Dict[str, Dict[str, Any]] = {}
        for v in vids:
            if v["id"] not in canonical_ids.get("video_shots", set()):
                continue
            prev = vids_by_shot.get(v["shot_id"])
            if prev is None or v.get("approval_status") in ("locked", "approved"):
                vids_by_shot[v["shot_id"]] = v

        shots_by_scene: Dict[str, List[Dict[str, Any]]] = {}
        for sh in shots:
            sid = sh["shot_id"]
            f0 = imgs_by_shot.get(sid, {}).get("frame_0", {})
            fn = imgs_by_shot.get(sid, {}).get("frame_N", {})
            v = vids_by_shot.get(sid, {})
            trans = {}
            try:
                trans = json.loads(sh.get("transition_json") or "{}")
            except Exception:
                pass
            shots_by_scene.setdefault(sh["scene_id"], []).append({
                "shot_id": sid,
                "shot_number": sh.get("shot_number", 1),
                "shot_type": sh.get("shot_type") or "video",
                "duration_seconds": sh.get("duration_seconds") or 8.0,
                "camera_specs": {
                    "shot_size": sh.get("shot_type") or "",
                    "focal_length": sh.get("focal_length") or "",
                    "camera_angle": sh.get("camera_angle") or "",
                    "camera_movement": sh.get("camera_motion") or "",
                },
                "lighting_stage": sh.get("lighting_vector") or "",
                "keyframe_prompts": {
                    "start_frame_prompt": f0.get("prompt") or "",
                    "end_frame_prompt": fn.get("prompt") or "",
                    "start_frame_uri": f0.get("image_path") or "",
                    "end_frame_uri": fn.get("image_path") or "",
                },
                "generation_prompt": v.get("prompt") or "",
                "rendered_video_uri": v.get("video_path") or "",
                "transition_to_next": trans,
            })

        scene_list = []
        for sc in scenes:
            sc_id = sc["scene_id"]
            sc_shots = shots_by_scene.get(sc_id, [])
            loc_tag = sc_shots[0].get("location_tag", "") if sc_shots else ""
            scene_list.append({
                "scene_manifest": {
                    "scene_id": sc_id,
                    "narrative_title": sc.get("narrative_title") or sc_id,
                    "master_environment": {"location_id": loc_tag},
                    "shot_sequence": sc_shots,
                }
            })

        dialogue_lines = []
        for au in auds:
            if au["id"] not in canonical_ids.get("audio_shots", set()):
                continue
            if (au.get("stem_type") or "DX").upper() == "DX":
                dialogue_lines.append({
                    "line_id": f"{au['shot_id']}_t{au.get('take_number', 1)}",
                    "shot_id": au["shot_id"],
                    "language": au.get("language") or "en",
                    "text": au.get("prompt") or "",
                    "audio_uri": au.get("audio_path") or "",
                    "provider": au.get("provider") or "",
                    "model": au.get("model") or "",
                })

        return {
            "asset_registry": asset_registry,
            "scenes": scene_list,
            "audio_package": {"dialogue_lines": dialogue_lines},
        }
