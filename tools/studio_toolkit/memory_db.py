"""
Movie Continuity RAG Database (SQLite + Hybrid TF-IDF Cosine / Keyword / Entity Graph + JSON Mirror).
Tracks all character/location/prop/voice assets, scene & shot prompts (Start Frame 0, End Frame N,
Omni Reference-Materials Video Prompts, Veo Interpolation & 5-Part Video Prompts), and links directly
to the actual rendered images and videos for cross-scene retrieval.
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
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS assets (
                    asset_id TEXT PRIMARY KEY,
                    flow_tag TEXT NOT NULL,
                    category TEXT NOT NULL,
                    name TEXT,
                    appearance_state TEXT DEFAULT 'default',
                    description TEXT,
                    locking_prompt TEXT,
                    media_uri TEXT,
                    extra_json TEXT,
                    updated_at TEXT
                );

                CREATE TABLE IF NOT EXISTS scenes (
                    scene_id TEXT PRIMARY KEY,
                    narrative_title TEXT,
                    location_id TEXT,
                    location_flow_tag TEXT,
                    spatial_anchors_json TEXT,
                    lighting_vector TEXT,
                    world_state_json TEXT,
                    compound_timestamp_prompt TEXT,
                    compound_omni_prompt TEXT,
                    updated_at TEXT
                );

                CREATE TABLE IF NOT EXISTS shots (
                    shot_id TEXT PRIMARY KEY,
                    scene_id TEXT NOT NULL,
                    shot_index INTEGER NOT NULL,
                    shot_type TEXT,
                    camera_angle TEXT,
                    focal_length TEXT,
                    camera_motion TEXT,
                    lighting_stage TEXT,
                    lighting_vector TEXT,
                    duration_seconds REAL,
                    primary_engine TEXT,
                    hybrid_recommendation TEXT,
                    chained_from_shot_id TEXT,
                    character_tags_json TEXT,
                    location_tag TEXT,
                    prop_tags_json TEXT,
                    conditioning_assets_json TEXT,
                    start_frame_prompt TEXT,
                    start_frame_uri TEXT,
                    end_frame_prompt TEXT,
                    end_frame_uri TEXT,
                    veo_interpolation_prompt TEXT,
                    veo_cinematographic_prompt TEXT,
                    omni_structured_prompt_json TEXT,
                    omni_formatted_prompt TEXT,
                    rendered_video_uri TEXT,
                    veo_video_uri TEXT,
                    omni_video_uri TEXT,
                    audio_stems_json TEXT,
                    transition_json TEXT,
                    searchable_text TEXT,
                    updated_at TEXT
                );

                CREATE INDEX IF NOT EXISTS idx_assets_flow_tag ON assets(flow_tag);
                CREATE INDEX IF NOT EXISTS idx_shots_scene_id ON shots(scene_id);
                CREATE INDEX IF NOT EXISTS idx_shots_location_tag ON shots(location_tag);
                """
            )

    def ingest_manifest(self, data: Dict[str, Any]) -> Dict[str, int]:
        """
        Ingests a project master JSON or standalone scene reference JSON into the database.
        Preserves existing linked media URIs if the incoming manifest leaves them blank.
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
                    flow_tag = item.get("flow_tag", "")
                    name = item.get("name", asset_id)
                    app_state = item.get("appearance_state", "default")
                    desc = item.get("description", "")
                    prompt = item.get("locking_prompt") or item.get("voice_prompt", "")
                    incoming_uri = item.get("media_uri") or item.get("uri") or ""

                    existing = conn.execute(
                        "SELECT media_uri FROM assets WHERE asset_id = ?", (asset_id,)
                    ).fetchone()
                    media_uri = incoming_uri or (existing["media_uri"] if existing else "")

                    extra = {
                        k: v
                        for k, v in item.items()
                        if k
                        not in {
                            "asset_id",
                            "flow_tag",
                            "name",
                            "appearance_state",
                            "description",
                            "locking_prompt",
                            "voice_prompt",
                            "media_uri",
                            "uri",
                        }
                    }

                    conn.execute(
                        """
                        INSERT INTO assets (
                            asset_id, flow_tag, category, name, appearance_state,
                            description, locking_prompt, media_uri, extra_json, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(asset_id) DO UPDATE SET
                            flow_tag=excluded.flow_tag,
                            category=excluded.category,
                            name=excluded.name,
                            appearance_state=excluded.appearance_state,
                            description=excluded.description,
                            locking_prompt=excluded.locking_prompt,
                            media_uri=excluded.media_uri,
                            extra_json=excluded.extra_json,
                            updated_at=excluded.updated_at
                        """,
                        (
                            asset_id,
                            flow_tag,
                            category,
                            name,
                            app_state,
                            desc,
                            prompt,
                            media_uri,
                            json.dumps(extra, ensure_ascii=False),
                            now,
                        ),
                    )
                    stats["assets_upserted"] += 1

            # Map world state by scene_id
            world_state_map = {}
            for ws in data.get("world_state_timeline", []):
                sid = ws.get("scene_id")
                if sid:
                    world_state_map[sid] = ws

            # 2. Ingest Scenes & Shots
            scenes_list = data.get("scenes", [])
            if not scenes_list and "scene_manifest" in data:
                scenes_list = [data]

            for sc in scenes_list:
                sm = sc.get("scene_manifest", {})
                scene_id = sm.get("scene_id")
                if not scene_id:
                    continue
                title = sm.get("narrative_title", "")
                master_env = sm.get("master_environment", {})
                loc_id = master_env.get("location_id", "")
                loc_tag = master_env.get("flow_tag") or (
                    loc_id if str(loc_id).startswith("@") else ""
                )
                spatial_anchors = master_env.get("spatial_anchors", {})
                lighting_vec = master_env.get("lighting_vector", "")
                ws_entry = world_state_map.get(scene_id, {})

                conn.execute(
                    """
                    INSERT INTO scenes (
                        scene_id, narrative_title, location_id, location_flow_tag,
                        spatial_anchors_json, lighting_vector, world_state_json,
                        compound_timestamp_prompt, compound_omni_prompt, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(scene_id) DO UPDATE SET
                        narrative_title=excluded.narrative_title,
                        location_id=excluded.location_id,
                        location_flow_tag=excluded.location_flow_tag,
                        spatial_anchors_json=excluded.spatial_anchors_json,
                        lighting_vector=excluded.lighting_vector,
                        world_state_json=excluded.world_state_json,
                        compound_timestamp_prompt=excluded.compound_timestamp_prompt,
                        compound_omni_prompt=excluded.compound_omni_prompt,
                        updated_at=excluded.updated_at
                    """,
                    (
                        scene_id,
                        title,
                        loc_id,
                        loc_tag,
                        json.dumps(spatial_anchors, ensure_ascii=False),
                        lighting_vec,
                        json.dumps(ws_entry, ensure_ascii=False),
                        sc.get("compound_timestamp_prompt", ""),
                        sc.get("compound_omni_prompt", ""),
                        now,
                    ),
                )
                stats["scenes_upserted"] += 1

                for idx, shot in enumerate(sm.get("shot_sequence", []), start=1):
                    shot_id = shot.get("shot_id", f"{scene_id}_SHOT_{idx:02d}")
                    shot_type = shot.get("shot_type", "")
                    camera_angle = shot.get("camera_angle", "")
                    focal_length = shot.get("focal_length", "")
                    camera_motion = shot.get("camera_motion", "")
                    lighting_stage = shot.get("lighting_stage", "")
                    shot_lighting = shot.get("lighting_vector", lighting_vec)
                    duration = float(shot.get("duration_seconds", 4.0))
                    primary_engine = shot.get("primary_engine", "Veo 3.1")
                    hybrid_rec = shot.get("hybrid_routing_recommendation", "")
                    chained_from = shot.get("chained_from_shot_id", "")

                    cond_assets = shot.get("conditioning_assets", [])
                    char_tags = []
                    prop_tags = []
                    shot_loc_tag = loc_tag

                    # Extract @tags from conditioning_assets and prompts
                    for c in cond_assets:
                        ft = c.get("flow_tag", "")
                        role = (c.get("role") or "").lower()
                        if ft.startswith("@char") or "char" in role:
                            if ft and ft not in char_tags:
                                char_tags.append(ft)
                        elif ft.startswith("@loc") or "env" in role or "loc" in role:
                            if ft:
                                shot_loc_tag = ft
                        elif ft.startswith("@prop") or "prop" in role:
                            if ft and ft not in prop_tags:
                                prop_tags.append(ft)

                    keyframes = shot.get("keyframe_prompts", {})
                    start_frame_prompt = keyframes.get(
                        "start_frame_prompt", shot.get("start_frame_prompt", "")
                    )
                    end_frame_prompt = keyframes.get(
                        "end_frame_prompt", shot.get("end_frame_prompt", "")
                    )

                    media_links = shot.get("media_links", {})
                    in_start_uri = (
                        keyframes.get("start_frame_uri")
                        or media_links.get("start_frame_image_uri")
                        or shot.get("start_frame_uri", "")
                    )
                    in_end_uri = (
                        keyframes.get("end_frame_uri")
                        or media_links.get("end_frame_image_uri")
                        or shot.get("end_frame_uri", "")
                    )
                    in_video_uri = media_links.get("rendered_video_uri") or shot.get(
                        "rendered_video_uri", ""
                    )
                    in_veo_uri = media_links.get("veo_video_uri", "")
                    in_omni_uri = media_links.get("omni_video_uri", "")

                    existing_shot = conn.execute(
                        """
                        SELECT start_frame_uri, end_frame_uri, rendered_video_uri, veo_video_uri, omni_video_uri
                        FROM shots WHERE shot_id = ?
                        """,
                        (shot_id,),
                    ).fetchone()

                    start_uri = in_start_uri or (
                        existing_shot["start_frame_uri"] if existing_shot else ""
                    )
                    end_uri = in_end_uri or (
                        existing_shot["end_frame_uri"] if existing_shot else ""
                    )
                    video_uri = in_video_uri or (
                        existing_shot["rendered_video_uri"] if existing_shot else ""
                    )
                    veo_uri = in_veo_uri or (
                        existing_shot["veo_video_uri"] if existing_shot else ""
                    )
                    omni_uri = in_omni_uri or (
                        existing_shot["omni_video_uri"] if existing_shot else ""
                    )

                    veo_interp = shot.get("veo_interpolation_prompt", "")
                    veo_cinema = shot.get("generation_prompt", "")
                    omni_struct = shot.get("omni_structured_prompt", {})
                    omni_formatted = _format_omni_prompt_text(omni_struct)

                    # Extract inline @tags if conditioning_assets wasn't exhaustive
                    combined_prompts = " ".join(
                        [
                            start_frame_prompt,
                            end_frame_prompt,
                            veo_interp,
                            veo_cinema,
                            omni_formatted,
                        ]
                    )
                    for tag in re.findall(r"@[a-zA-Z0-9_]+", combined_prompts):
                        if tag.startswith("@char") and tag not in char_tags:
                            char_tags.append(tag)
                        elif tag.startswith("@prop") and tag not in prop_tags:
                            prop_tags.append(tag)
                        elif tag.startswith("@loc") and not shot_loc_tag:
                            shot_loc_tag = tag

                    searchable_text = " ".join(
                        [
                            shot_id,
                            scene_id,
                            title,
                            shot_type,
                            camera_angle,
                            focal_length,
                            camera_motion,
                            lighting_stage,
                            shot_lighting,
                            " ".join(char_tags),
                            shot_loc_tag,
                            " ".join(prop_tags),
                            start_frame_prompt,
                            end_frame_prompt,
                            veo_interp,
                            veo_cinema,
                            omni_formatted,
                        ]
                    )

                    conn.execute(
                        """
                        INSERT INTO shots (
                            shot_id, scene_id, shot_index, shot_type, camera_angle,
                            focal_length, camera_motion, lighting_stage, lighting_vector,
                            duration_seconds, primary_engine, hybrid_recommendation,
                            chained_from_shot_id, character_tags_json, location_tag,
                            prop_tags_json, conditioning_assets_json, start_frame_prompt,
                            start_frame_uri, end_frame_prompt, end_frame_uri,
                            veo_interpolation_prompt, veo_cinematographic_prompt,
                            omni_structured_prompt_json, omni_formatted_prompt,
                            rendered_video_uri, veo_video_uri, omni_video_uri,
                            audio_stems_json, transition_json, searchable_text, updated_at
                        ) VALUES (
                            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                        )
                        ON CONFLICT(shot_id) DO UPDATE SET
                            scene_id=excluded.scene_id,
                            shot_index=excluded.shot_index,
                            shot_type=excluded.shot_type,
                            camera_angle=excluded.camera_angle,
                            focal_length=excluded.focal_length,
                            camera_motion=excluded.camera_motion,
                            lighting_stage=excluded.lighting_stage,
                            lighting_vector=excluded.lighting_vector,
                            duration_seconds=excluded.duration_seconds,
                            primary_engine=excluded.primary_engine,
                            hybrid_recommendation=excluded.hybrid_recommendation,
                            chained_from_shot_id=excluded.chained_from_shot_id,
                            character_tags_json=excluded.character_tags_json,
                            location_tag=excluded.location_tag,
                            prop_tags_json=excluded.prop_tags_json,
                            conditioning_assets_json=excluded.conditioning_assets_json,
                            start_frame_prompt=excluded.start_frame_prompt,
                            start_frame_uri=excluded.start_frame_uri,
                            end_frame_prompt=excluded.end_frame_prompt,
                            end_frame_uri=excluded.end_frame_uri,
                            veo_interpolation_prompt=excluded.veo_interpolation_prompt,
                            veo_cinematographic_prompt=excluded.veo_cinematographic_prompt,
                            omni_structured_prompt_json=excluded.omni_structured_prompt_json,
                            omni_formatted_prompt=excluded.omni_formatted_prompt,
                            rendered_video_uri=excluded.rendered_video_uri,
                            veo_video_uri=excluded.veo_video_uri,
                            omni_video_uri=excluded.omni_video_uri,
                            audio_stems_json=excluded.audio_stems_json,
                            transition_json=excluded.transition_json,
                            searchable_text=excluded.searchable_text,
                            updated_at=excluded.updated_at
                        """,
                        (
                            shot_id,
                            scene_id,
                            idx,
                            shot_type,
                            camera_angle,
                            focal_length,
                            camera_motion,
                            lighting_stage,
                            shot_lighting,
                            duration,
                            primary_engine,
                            hybrid_rec,
                            chained_from,
                            json.dumps(char_tags, ensure_ascii=False),
                            shot_loc_tag,
                            json.dumps(prop_tags, ensure_ascii=False),
                            json.dumps(cond_assets, ensure_ascii=False),
                            start_frame_prompt,
                            start_uri,
                            end_frame_prompt,
                            end_uri,
                            veo_interp,
                            veo_cinema,
                            json.dumps(omni_struct, ensure_ascii=False),
                            omni_formatted,
                            video_uri,
                            veo_uri,
                            omni_uri,
                            json.dumps(
                                shot.get("audio_post_stems", {}), ensure_ascii=False
                            ),
                            json.dumps(
                                shot.get("transition_to_next", {}), ensure_ascii=False
                            ),
                            searchable_text,
                            now,
                        ),
                    )
                    stats["shots_upserted"] += 1

        self.export_json_mirror()
        return stats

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
    ) -> Dict[str, Any]:
        """
        Links actual generated image or video file paths to a shot or asset record.
        """
        now = datetime.now(timezone.utc).isoformat()
        result: Dict[str, Any] = {"updated": False}

        with self._connect() as conn:
            if shot_id:
                row = conn.execute(
                    "SELECT * FROM shots WHERE shot_id = ?", (shot_id,)
                ).fetchone()
                if not row:
                    raise ValueError(f"Shot '{shot_id}' not found in Continuity RAG DB.")
                new_start = (
                    start_frame_uri
                    if start_frame_uri is not None
                    else row["start_frame_uri"]
                )
                new_end = (
                    end_frame_uri if end_frame_uri is not None else row["end_frame_uri"]
                )
                new_vid = (
                    video_uri if video_uri is not None else row["rendered_video_uri"]
                )
                new_veo = (
                    veo_video_uri if veo_video_uri is not None else row["veo_video_uri"]
                )
                new_omni = (
                    omni_video_uri
                    if omni_video_uri is not None
                    else row["omni_video_uri"]
                )
                conn.execute(
                    """
                    UPDATE shots
                    SET start_frame_uri = ?, end_frame_uri = ?, rendered_video_uri = ?,
                        veo_video_uri = ?, omni_video_uri = ?, updated_at = ?
                    WHERE shot_id = ?
                    """,
                    (new_start, new_end, new_vid, new_veo, new_omni, now, shot_id),
                )
                result = {
                    "updated": True,
                    "type": "shot",
                    "shot_id": shot_id,
                    "start_frame_uri": new_start,
                    "end_frame_uri": new_end,
                    "rendered_video_uri": new_vid,
                    "veo_video_uri": new_veo,
                    "omni_video_uri": new_omni,
                }
            elif asset_id:
                row = conn.execute(
                    "SELECT * FROM assets WHERE asset_id = ? OR flow_tag = ?",
                    (asset_id, asset_id),
                ).fetchone()
                if not row:
                    raise ValueError(
                        f"Asset '{asset_id}' not found in Continuity RAG DB."
                    )
                new_media = media_uri if media_uri is not None else row["media_uri"]
                conn.execute(
                    "UPDATE assets SET media_uri = ?, updated_at = ? WHERE asset_id = ?",
                    (new_media, now, row["asset_id"]),
                )
                result = {
                    "updated": True,
                    "type": "asset",
                    "asset_id": row["asset_id"],
                    "flow_tag": row["flow_tag"],
                    "media_uri": new_media,
                }

        self.export_json_mirror()
        return result

    def rag_search(
        self,
        query: str = "",
        tags: Optional[List[str]] = None,
        location: Optional[str] = None,
        angle: Optional[str] = None,
        lighting: Optional[str] = None,
        top_k: int = 5,
    ) -> Dict[str, Any]:
        """
        Hybrid RAG Search over the Movie Continuity DB using:
        1. TF-IDF Cosine Similarity over prompt & shot metadata tokens
        2. Entity @tag overlap (characters, props, locations)
        3. Camera angle & lighting stage match boost
        """
        tags_norm = [t.strip().lower() for t in (tags or []) if t.strip()]
        loc_norm = (location or "").strip().lower()
        angle_norm = (angle or "").strip().lower()
        light_norm = (lighting or "").strip().lower()

        with self._connect() as conn:
            shot_rows = conn.execute("SELECT * FROM shots").fetchall()
            asset_rows = conn.execute("SELECT * FROM assets").fetchall()

        if not shot_rows:
            return {"matched_shots": [], "matched_assets": []}

        # Compute IDF across all shots
        docs_tokens: List[List[str]] = []
        df_counter: Counter = Counter()
        for r in shot_rows:
            toks = _tokenize(r["searchable_text"] or "")
            docs_tokens.append(toks)
            for ut in set(toks):
                df_counter[ut] += 1

        num_docs = len(shot_rows)
        query_tokens = _tokenize(
            " ".join(
                filter(None, [query, " ".join(tags_norm), loc_norm, angle_norm, light_norm])
            )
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
                tok: count
                * (math.log((1 + num_docs) / (1 + df_counter.get(tok, 0))) + 1.0)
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
            if loc_norm:
                filter_checks += 1
                if loc_norm in shot_loc or loc_norm in (r["searchable_text"] or "").lower():
                    filter_score += 1.0
            if angle_norm:
                filter_checks += 1
                hay = f"{r['shot_type']} {r['camera_angle']} {r['Start_frame_prompt'] if 'Start_frame_prompt' in r.keys() else r['start_frame_prompt']} {r['veo_cinematographic_prompt']}".lower()
                if angle_norm in hay:
                    filter_score += 1.0
            if light_norm:
                filter_checks += 1
                hay = f"{r['lighting_stage']} {r['lighting_vector']} {r['start_frame_prompt']}".lower()
                if light_norm in hay:
                    filter_score += 1.0

            norm_filter_score = (
                (filter_score / filter_checks) if filter_checks > 0 else 0.5
            )

            hybrid_score = (
                0.50 * tfidf_sim + 0.30 * tag_score + 0.20 * norm_filter_score
            )
            # If user explicitly filtered by location and it did not match at all, penalize
            if loc_norm and loc_norm not in shot_loc and loc_norm not in (r["searchable_text"] or "").lower():
                hybrid_score *= 0.25

            shot_record = {
                "shot_id": r["shot_id"],
                "scene_id": r["scene_id"],
                "relevance_score": round(hybrid_score, 4),
                "shot_type": r["shot_type"],
                "camera_angle": r["camera_angle"],
                "focal_length": r["focal_length"],
                "camera_motion": r["camera_motion"],
                "lighting_stage": r["lighting_stage"],
                "lighting_vector": r["lighting_vector"],
                "duration_seconds": r["duration_seconds"],
                "primary_engine": r["primary_engine"],
                "hybrid_recommendation": r["hybrid_recommendation"],
                "chained_from_shot_id": r["chained_from_shot_id"],
                "entities": {
                    "characters": json.loads(r["character_tags_json"] or "[]"),
                    "location": r["location_tag"],
                    "props": json.loads(r["prop_tags_json"] or "[]"),
                },
                "media_links": {
                    "start_frame_image_uri": r["start_frame_uri"],
                    "end_frame_image_uri": r["end_frame_uri"],
                    "rendered_video_uri": r["rendered_video_uri"],
                    "veo_video_uri": r["veo_video_uri"],
                    "omni_video_uri": r["omni_video_uri"],
                },
                "image_prompts": {
                    "start_frame_prompt": r["start_frame_prompt"],
                    "end_frame_prompt": r["end_frame_prompt"],
                },
                "video_prompts": {
                    "veo_interpolation_prompt": r["veo_interpolation_prompt"],
                    "veo_cinematographic_prompt": r["veo_cinematographic_prompt"],
                    "omni_structured_prompt": json.loads(
                        r["omni_structured_prompt_json"] or "{}"
                    ),
                },
            }
            scored_shots.append((hybrid_score, shot_record))

        scored_shots.sort(key=lambda x: x[0], reverse=True)
        top_shots = [item[1] for item in scored_shots[:top_k]]

        # Also match relevant assets
        matched_assets = []
        wanted_tags = set(tags_norm)
        if loc_norm:
            wanted_tags.add(loc_norm)
        for ar in asset_rows:
            ft = (ar["flow_tag"] or "").lower()
            if ft in wanted_tags or any(
                wt in (ar["name"] or "").lower() for wt in wanted_tags
            ):
                matched_assets.append(
                    {
                        "asset_id": ar["asset_id"],
                        "flow_tag": ar["flow_tag"],
                        "category": ar["category"],
                        "name": ar["name"],
                        "appearance_state": ar["appearance_state"],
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
        location: Optional[str] = None,
        characters: Optional[List[str]] = None,
        props: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Builds a pre-scene Continuity Context Pack containing all locked assets + media URIs
        and all prior shots filmed in the target location or featuring the target characters/props.
        """
        tags = list(filter(None, (characters or []) + (props or [])))
        search_res = self.rag_search(
            query=" ".join(tags + ([location] if location else [])),
            tags=tags,
            location=location,
            top_k=10,
        )
        return {
            "continuity_context_pack": {
                "target_location": location,
                "target_characters": characters or [],
                "target_props": props or [],
                "locked_assets_and_media_uris": search_res["matched_assets"],
                "historical_reference_shots": search_res["matched_shots"],
            }
        }

    def export_json_mirror(self) -> Path:
        """
        Writes a human-readable JSON mirror of the entire SQLite Continuity Database.
        """
        with self._connect() as conn:
            assets = [dict(r) for r in conn.execute("SELECT * FROM assets ORDER BY category, asset_id").fetchall()]
            scenes = [dict(r) for r in conn.execute("SELECT * FROM scenes ORDER BY scene_id").fetchall()]
            shots = [dict(r) for r in conn.execute("SELECT * FROM shots ORDER BY scene_id, shot_index").fetchall()]

        for s in shots:
            s.pop("searchable_text", None)
            for jkey in [
                "character_tags_json",
                "prop_tags_json",
                "conditioning_assets_json",
                "omni_structured_prompt_json",
                "audio_stems_json",
                "transition_json",
            ]:
                if jkey in s and s[jkey]:
                    try:
                        s[jkey.replace("_json", "")] = json.loads(s.pop(jkey))
                    except Exception:
                        pass

        mirror_payload = {
            "database_path": str(self.db_path),
            "total_assets": len(assets),
            "total_scenes": len(scenes),
            "total_shots": len(shots),
            "assets": assets,
            "scenes": scenes,
            "shots": shots,
        }
        self.json_mirror_path.write_text(
            json.dumps(mirror_payload, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return self.json_mirror_path
