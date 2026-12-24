"""
Command Line Interface for Studio Toolkit & Movie Continuity RAG Database.
Usage:
  python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py validate <project_or_scene_json>
  python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py export <project_or_scene_json> <output_dir>
  python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py db-ingest <project_or_scene_json> [--db ./movie_memory.db]
  python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py rag-search [--db ./movie_memory.db] [--query "..."] [--tags "@char_a,@char_b"] [--location "@loc_x"]
  python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py rag-context-pack [--db ./movie_memory.db] [--location "@loc_x"] [--characters "@char_a,@char_b"]
  python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py db-link-media [--db ./movie_memory.db] [--shot-id SHOT_ID] [--start-frame URI] [--end-frame URI] [--video URI]
  python3 .agents/plugins/openframe-animation-harness/tools/studio_toolkit/cli.py db-record-audio [--db ./movie_memory.db] [--shot-id SHOT_ID] [--audio-path URI]
"""

import argparse
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

try:
    from .exporter import export_production_package
    from .memory_db import MovieContinuityDB
    from .validator import (
        MAX_SHOT_DURATION_SECONDS,
        validate_asset_registry,
        validate_dialogue_performances,
        validate_scene_manifest,
        validate_world_state,
    )
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
    from tools.studio_toolkit.exporter import export_production_package
    from tools.studio_toolkit.memory_db import MovieContinuityDB
    from tools.studio_toolkit.validator import (
        MAX_SHOT_DURATION_SECONDS,
        validate_asset_registry,
        validate_dialogue_performances,
        validate_scene_manifest,
        validate_world_state,
    )


def cmd_validate(args):
    db_path = Path(args.db) if getattr(args, "db", None) else None
    if not db_path and args.project_file and args.project_file.endswith(".db"):
        db_path = Path(args.project_file)
    if not db_path and not args.project_file:
        default_db = Path("./movie_memory.db")
        if default_db.exists():
            db_path = default_db

    if db_path is not None:
        if not db_path.exists():
            print(f"Error: Database '{db_path}' does not exist.", file=sys.stderr)
            sys.exit(1)
        db = MovieContinuityDB(db_path)
        res = db.validate_db()
        s = res["summary"]
        print(
            f"==> Validating SQLite DB: {db_path}\n"
            f"  [✓] Checked {s['assets']} assets, {s['scenes']} scenes, {s['shots']} shots, "
            f"{s['image_shots']} image_shots, {s['video_shots']} video_shots."
        )
        for w in res["warnings"]:
            print(f"  [WARN] {w}")
        if not res["valid"]:
            print("\n[!] DB VALIDATION FAILED with errors:")
            for err in res["errors"]:
                print(f"  - {err}")
            sys.exit(1)
        print("\n[SUCCESS] movie_memory.db passed all deterministic checks.")
        return

    if not args.project_file:
        print("Error: Provide --db <movie_memory.db> or a <project_or_scene.json> path.", file=sys.stderr)
        sys.exit(1)

    filepath = Path(args.project_file)
    if not filepath.exists():
        print(f"Error: File '{filepath}' does not exist.", file=sys.stderr)
        sys.exit(1)

    try:
        data = json.loads(filepath.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"Error parsing JSON: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"==> Validating manifest: {filepath.name}")
    all_errors = []

    # 1. Asset Registry
    if "asset_registry" in data:
        errs, flow_tags = validate_asset_registry(
            {"asset_registry": data["asset_registry"]}
        )
        all_errors.extend(errs)
        print(
            f"  [✓] Asset Registry checked. Found {len(flow_tags)} asset tags: {', '.join(flow_tags)}"
        )
    else:
        all_errors.append("Missing 'asset_registry' block.")

    # 2. World State
    if "world_state_timeline" in data:
        errs = validate_world_state(
            {"world_state_timeline": data["world_state_timeline"]}
        )
        all_errors.extend(errs)
        print(
            f"  [✓] World State Timeline checked ({len(data['world_state_timeline'])} scenes)."
        )
    else:
        all_errors.append("Missing 'world_state_timeline' block.")

    # 3. Scenes
    scenes = data.get("scenes", [])
    if not scenes and "scene_manifest" in data:
        scenes = [data]

    if not scenes:
        all_errors.append("Manifest contains no scenes.")
    else:
        for sc in scenes:
            errs = validate_scene_manifest(sc)
            all_errors.extend(errs)
            sc_id = sc.get("scene_manifest", {}).get("scene_id", "UNKNOWN")
            shots = sc.get("scene_manifest", {}).get("shot_sequence", [])
            total_dur = sum(s.get("duration_seconds", 0) for s in shots)
            kf_count = sum(1 for s in shots if s.get("keyframe_prompts"))
            dual_count = sum(
                1
                for s in shots
                if (s.get("generation_prompt") or s.get("veo_interpolation_prompt"))
                and s.get("omni_structured_prompt")
            )
            print(
                f"  [✓] Validated {sc_id}: {len(shots)} shots, total duration {total_dur:.1f}s "
                f"(Keyframe pairs: {kf_count}, Dual Omni+Veo shots: {dual_count})."
            )

    # 4. Audio Package & Dialogue Performance Directives
    if "audio_package" in data:
        errs = validate_dialogue_performances(data["audio_package"])
        all_errors.extend(errs)
        dl = data["audio_package"].get("dialogue_lines", [])
        print(
            f"  [✓] Dialogue Performance checked ({len(dl)} lines directed with Gemini TTS directives)."
        )

    if all_errors:
        print("\n[!] VALIDATION FAILED with errors:")
        for err in all_errors:
            print(f"  - {err}")
        sys.exit(1)
    else:
        print(
            "\n[SUCCESS] Manifest passed all deterministic checks (10s limit, Flow tags, Keyframe Delta-Edit, Omni/Veo schemas valid)."
        )


def cmd_export(args):
    # Support both `export <project.json> <output_dir>` and `export --db <db> <output_dir>`
    if args.arg1 and args.arg2:
        project_file, output_dir_str = args.arg1, args.arg2
    elif args.arg1 and not args.arg2:
        project_file, output_dir_str = None, args.arg1
    else:
        project_file, output_dir_str = None, args.out

    if not output_dir_str:
        print("Error: Provide an output directory (e.g. `cli.py export --db movie_memory.db ./exported`).", file=sys.stderr)
        sys.exit(1)

    output_dir = Path(output_dir_str)
    db_path = Path(args.db) if getattr(args, "db", None) else None
    if not db_path and project_file and project_file.endswith(".db"):
        db_path = Path(project_file)
    if not db_path and not project_file:
        default_db = Path("./movie_memory.db")
        if default_db.exists():
            db_path = default_db

    if db_path is not None:
        if not db_path.exists():
            print(f"Error: Database '{db_path}' does not exist.", file=sys.stderr)
            sys.exit(1)
        db = MovieContinuityDB(db_path)
        res = db.validate_db()
        if not res["valid"]:
            print(
                f"[!] DB validation failed with {len(res['errors'])} error(s). Cannot export invalid DB.",
                file=sys.stderr,
            )
            for e in res["errors"]:
                print(f"  - {e}", file=sys.stderr)
            sys.exit(1)
        data = db.export_manifest_dict()
        print(f"==> Exporting production package from '{db_path}' to '{output_dir}'...")
        stats = export_production_package(data, output_dir)
        print(
            f"\n[SUCCESS] Export complete! Generated {stats['files_created']} files across "
            f"{stats['scenes_exported']} scenes, {stats['assets_locked']} locked assets, "
            f"and {stats['keyframes_exported']} Start/End keyframe prompts."
        )
        return

    if not project_file:
        print("Error: Provide --db <movie_memory.db> or a <project_or_scene.json> path.", file=sys.stderr)
        sys.exit(1)

    filepath = Path(project_file)

    if not filepath.exists():
        print(f"Error: File '{filepath}' does not exist.", file=sys.stderr)
        sys.exit(1)

    data = json.loads(filepath.read_text(encoding="utf-8"))

    # Run validation first
    print("==> Pre-export validation...")
    errs = []
    if "asset_registry" in data:
        a_errs, _ = validate_asset_registry({"asset_registry": data["asset_registry"]})
        errs.extend(a_errs)
    if "audio_package" in data:
        errs.extend(validate_dialogue_performances(data["audio_package"]))
    scenes = data.get("scenes", [])
    if not scenes and "scene_manifest" in data:
        scenes = [data]
    for sc in scenes:
        errs.extend(validate_scene_manifest(sc))
    if errs:
        print(
            f"[!] Validation failed with {len(errs)} error(s). Cannot export invalid package.",
            file=sys.stderr,
        )
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    print(f"==> Exporting production package to '{output_dir}'...")
    stats = export_production_package(data, output_dir)
    print(
        f"\n[SUCCESS] Export complete! Generated {stats['files_created']} files across "
        f"{stats['scenes_exported']} scenes, {stats['assets_locked']} locked assets, "
        f"and {stats['keyframes_exported']} Veo Start/End keyframe prompts."
    )


def cmd_db_ingest(args):
    filepath = Path(args.project_file)
    if not filepath.exists():
        print(f"Error: File '{filepath}' does not exist.", file=sys.stderr)
        sys.exit(1)

    data = json.loads(filepath.read_text(encoding="utf-8"))
    db = MovieContinuityDB(Path(args.db))
    stats = db.ingest_manifest(data)
    print(
        f"[SUCCESS] Ingested '{filepath.name}' into Movie Continuity RAG DB ('{db.db_path}' & '{db.json_mirror_path}'):\n"
        f"  - Assets upserted: {stats['assets_upserted']}\n"
        f"  - Scenes upserted: {stats['scenes_upserted']}\n"
        f"  - Shots & prompt pairs upserted: {stats['shots_upserted']}"
    )


def cmd_rag_search(args):
    db = MovieContinuityDB(Path(args.db))
    tags = [t.strip() for t in args.tags.split(",") if t.strip()] if args.tags else []
    res = db.rag_search(
        query=args.query or "",
        tags=tags,
        location=args.location,
        angle=args.angle,
        lighting=args.lighting,
        top_k=args.top_k,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_rag_context_pack(args):
    db = MovieContinuityDB(Path(args.db))
    chars = (
        [t.strip() for t in args.characters.split(",") if t.strip()]
        if args.characters
        else []
    )
    props = (
        [t.strip() for t in args.props.split(",") if t.strip()] if args.props else []
    )
    res = db.build_context_pack(tags=chars + props, location=args.location)
    print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_db_link_media(args):
    db = MovieContinuityDB(Path(args.db))
    meta = json.loads(args.metadata_json) if args.metadata_json else None
    refs = [r.strip() for r in args.refs.split(",") if r.strip()] if getattr(args, "refs", None) else None
    res = db.link_media(
        shot_id=args.shot_id,
        asset_id=args.asset_id,
        start_frame_uri=args.start_frame,
        end_frame_uri=args.end_frame,
        video_uri=args.video,
        veo_video_uri=args.veo_video,
        omni_video_uri=args.omni_video,
        media_uri=args.media_uri,
        credits=args.credits,
        cost_usd=args.cost_usd,
        provider=args.provider,
        model=args.model,
        provider_handle=args.provider_handle,
        metadata=meta,
        prompt=args.prompt,
        start_prompt=args.start_prompt,
        end_prompt=args.end_prompt,
        provider_prompt=args.provider_prompt,
        conditioning_mode=args.conditioning_mode,
        refs=refs,
        anchor_frame_id=args.anchor_frame_id,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))



def cmd_init(args):
    """Scaffold a fresh movie project workspace with templates, directories, and database."""
    target = Path(args.target_dir).resolve()
    title = args.title or target.name.replace("-", " ").replace("_", " ").title()
    logline = args.logline or "A high-stakes animated production created with Antigravity Studio."

    print(f"==> Initializing fresh Animation Studio project in: {target}")
    
    # 1. Create directory structure
    dirs = [
        target / "assets" / "characters",
        target / "assets" / "locations",
        target / "assets" / "props",
        target / "assets" / "keyframes",
        target / "assets" / "audio",
        target / "assets" / "renders",
        target / "scenes",
        target / "templates" / "image",
        target / "templates" / "video",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
    print("  [✓] Production directory structure created.")

    # 2. Copy templates if plugin/source templates exist
    # Look for templates relative to this cli.py
    current_file = Path(__file__).resolve()
    # In plugin layout: tools/studio_toolkit/cli.py -> parent.parent.parent is plugin root
    plugin_templates = current_file.parent.parent.parent / "templates"
    if not plugin_templates.exists():
        plugin_templates = current_file.parent.parent / "templates"

    if plugin_templates.exists():
        for tpl in plugin_templates.glob("**/*.template.md"):
            rel = tpl.relative_to(plugin_templates)
            dest = target / "templates" / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(tpl, dest)
        print(f"  [✓] Standard prompt templates copied to {target / 'templates'}.")

    # 3. Initialize Movie Continuity RAG DB (sole source of truth; no redundant project_master.json)
    db_path = target / "movie_memory.db"
    db = MovieContinuityDB(str(db_path))
    print(f"  [✓] Movie Continuity RAG DB initialized at {db_path.name}")

    print("\n🎉 Studio Project initialized successfully!")
    print(f"Next steps:")
    print(f"  1. Lock Creative Direction & Model Allowlist in 'SERIES_BIBLE.md'")
    print(f"  2. Generate your initial asset turnaround sheets via Art Director")
    print(f"  3. Register assets & shots directly in '{db_path.name}' via db-update / db-link-media")
    print(f"  4. Validate anytime with: python3 {current_file.name} validate --db {db_path}")


def cmd_db_export_json(args):
    """Export movie_memory.db to human-readable movie_memory_db.json (for human inspection only)."""
    db = MovieContinuityDB(args.db)
    out_path = db.export_json_mirror()
    if args.out:
        dest = Path(args.out).resolve()
        dest.write_text(out_path.read_text(encoding="utf-8"), encoding="utf-8")
        out_path = dest
    print(f"[✓] Exported human-readable JSON snapshot to: {out_path}")


def cmd_db_query(args):
    """Query SQLite movie_memory.db for the Studio DB Visualizer & Query Dashboard."""
    db = MovieContinuityDB(args.db)
    payload = db.query_dashboard(query=args.q or "", status_filter=args.status or "all")
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def cmd_db_update(args):
    """Update approval status, review note, or media URIs directly in SQLite movie_memory.db."""
    db = MovieContinuityDB(args.db)
    rej = json.loads(args.rejected_takes) if args.rejected_takes else None
    updated = db.update_record(
        record_type=args.type,
        record_id=args.id,
        approval_status=args.status,
        review_note=args.note,
        rejected_takes=rej,
        start_frame_uri=args.start_frame,
        end_frame_uri=args.end_frame,
        video_uri=args.video,
        media_uri=args.media_uri,
        title=args.title,
    )
    print(json.dumps({"updated": True, "record": updated}, indent=2, ensure_ascii=False))


def cmd_db_signals(args):
    """List pending human signals from signals table along with DB-discovered dependents."""
    db = MovieContinuityDB(args.db)
    sigs = db.list_signals(shot_id=args.shot_id)
    print(json.dumps({"signals": sigs, "count": len(sigs)}, indent=2, ensure_ascii=False))


def cmd_db_signal_add(args):
    """Add a human signal (e.g. regenerate, modify, custom) into SQLite signals table."""
    db = MovieContinuityDB(args.db)
    sig = db.add_signal(
        target_table=args.table,
        target_id=args.target_id,
        scene_id=args.scene_id or "",
        shot_id=args.shot_id,
        signal_type=args.type,
        instruction=args.instruction or "",
    )
    print(json.dumps({"added": True, "signal": sig}, indent=2, ensure_ascii=False))


def cmd_db_signal_done(args):
    """Delete an executed signal from SQLite signals table."""
    db = MovieContinuityDB(args.db)
    res = db.delete_signal(args.id)
    print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_db_dependents(args):
    """Query movie_memory.db for all downstream dependents of an asset, image_shot, video_shot, or shot."""
    db = MovieContinuityDB(args.db)
    deps = db.find_dependents(args.table, args.id)
    print(json.dumps({"table": args.table, "id": args.id, "dependents": deps}, indent=2, ensure_ascii=False))


def cmd_db_record_audio(args):
    """Register a recorded audio take in audio_shots and lock it per (shot_id, stem_type, language, cue_id)."""
    db = MovieContinuityDB(args.db)
    handle = (getattr(args, "voice_id", None) or args.provider_handle or "").strip()
    meta = json.loads(args.metadata_json) if getattr(args, "metadata_json", None) else None
    row = db.add_audio_take(
        shot_id=args.shot_id,
        audio_path=args.audio_path,
        language=args.language,
        stem_type=args.stem_type,
        cue_id=getattr(args, "cue_id", "") or "",
        provider=args.provider,
        model=args.model,
        prompt=args.prompt or "",
        approval_status=args.status,
        provider_handle=handle,
        credits=args.credits,
        cost_usd=args.cost_usd,
        metadata=meta,
    )
    print(json.dumps({"recorded": True, "audio_shot": row}, indent=2, ensure_ascii=False))


def cmd_preflight(args):
    """Run model-specific prompt pre-flight validation (currently kling-4.5-preview)."""
    import subprocess

    plugin_root = Path(__file__).resolve().parent.parent.parent
    script = plugin_root / "skills" / "video-prompting_kling" / "scripts" / "preflight.py"
    if not script.exists():
        print(f"ERROR: preflight script not found at {script}", file=sys.stderr)
        sys.exit(2)

    cmd = [sys.executable, str(script), str(Path(args.prompt).resolve())]
    if args.seconds is not None:
        cmd += ["--duration", str(args.seconds)]
    if args.mode:
        cmd += ["--mode", args.mode]
    if args.refs is not None:
        cmd += ["--refs", str(args.refs)]
    if args.limit is not None:
        cmd += ["--limit", str(args.limit)]
    if args.strict:
        cmd.append("--strict")

    result = subprocess.run(cmd)
    sys.exit(result.returncode)


def cmd_db_repair(args):
    """Repair duplicate paths, colliding takes, missing SFX cue_ids, junk assets, and seed asset_takes."""
    db = MovieContinuityDB(args.db)
    report = db.repair_db(dry_run=bool(args.dry_run))
    print(json.dumps(report, indent=2, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(
        description="Studio Toolkit: Deterministic Animation Packaging & Movie Continuity RAG DB"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 0. init
    init_p = subparsers.add_parser(
        "init", help="Initialize a fresh movie project repository with studio structure and RAG DB"
    )
    init_p.add_argument("target_dir", nargs="?", default=".", help="Target project directory (default: current dir)")
    init_p.add_argument("--title", default=None, help="Movie project title")
    init_p.add_argument("--logline", default=None, help="Short movie logline or premise")

    # 1. validate
    val_p = subparsers.add_parser(
        "validate", help="Validate movie_memory.db (preferred) or a project/scene JSON manifest"
    )
    val_p.add_argument("project_file", nargs="?", default=None, help="Optional path to project/scene JSON or .db file")
    val_p.add_argument("--db", default=None, help="Path to SQLite Continuity DB (e.g. ./movie_memory.db)")

    # 2. export
    exp_p = subparsers.add_parser(
        "export", help="Export movie_memory.db (preferred) or a project/scene JSON to production folder hierarchy"
    )
    exp_p.add_argument("arg1", nargs="?", default=None, help="Output dir (with --db) or project/scene JSON file")
    exp_p.add_argument("arg2", nargs="?", default=None, help="Output dir when project/scene JSON is passed first")
    exp_p.add_argument("--db", default=None, help="Path to SQLite Continuity DB (e.g. ./movie_memory.db)")
    exp_p.add_argument("--out", default=None, help="Optional output folder path")

    # 3. db-ingest
    ing_p = subparsers.add_parser(
        "db-ingest",
        help="Ingest a project or scene JSON manifest into the Movie Continuity RAG DB",
    )
    ing_p.add_argument("project_file", help="Path to project or scene JSON file")
    ing_p.add_argument(
        "--db", default="./movie_memory.db", help="Path to SQLite Continuity DB"
    )

    # 4. rag-search
    search_p = subparsers.add_parser(
        "rag-search",
        help="Run Hybrid RAG Search over shots, prompts, and media links in the Movie Continuity DB",
    )
    search_p.add_argument(
        "--db", default="./movie_memory.db", help="Path to SQLite Continuity DB"
    )
    search_p.add_argument("--query", default="", help="Free-text semantic/keyword query")
    search_p.add_argument(
        "--tags", default="", help="Comma-separated @tags (e.g. @char_layan,@char_zayd)"
    )
    search_p.add_argument(
        "--location", default=None, help="Location @tag filter (e.g. @loc_reference_archives)"
    )
    search_p.add_argument("--angle", default=None, help="Camera angle or shot type filter")
    search_p.add_argument("--lighting", default=None, help="Lighting stage or vector filter")
    search_p.add_argument("--top-k", type=int, default=5, help="Max shots to return")

    # 5. rag-context-pack
    ctx_p = subparsers.add_parser(
        "rag-context-pack",
        help="Build a pre-scene Continuity Context Pack for upcoming scene generation",
    )
    ctx_p.add_argument(
        "--db", default="./movie_memory.db", help="Path to SQLite Continuity DB"
    )
    ctx_p.add_argument("--location", default=None, help="Target location @tag")
    ctx_p.add_argument(
        "--characters", default="", help="Comma-separated character @tags"
    )
    ctx_p.add_argument("--props", default="", help="Comma-separated prop @tags")

    # 6. db-link-media
    link_p = subparsers.add_parser(
        "db-link-media",
        help="Link actual generated image (Frame 0, Frame N, Asset Sheet) or video files to a shot or asset",
    )
    link_p.add_argument(
        "--db", default="./movie_memory.db", help="Path to SQLite Continuity DB"
    )
    link_p.add_argument("--shot-id", default=None, help="Target Shot ID (e.g. SCENE_08_SHOT_01)")
    link_p.add_argument("--asset-id", default=None, help="Target Asset ID or @tag (e.g. CHAR_LAYAN)")
    link_p.add_argument("--start-frame", default=None, help="Path/URI to rendered Frame 0 image")
    link_p.add_argument("--end-frame", default=None, help="Path/URI to rendered Frame N image")
    link_p.add_argument("--video", default=None, help="Path/URI to primary rendered video clip")
    link_p.add_argument("--veo-video", default=None, help="Path/URI to rendered Veo 3.1 video clip")
    link_p.add_argument("--omni-video", default=None, help="Path/URI to rendered Gemini Omni video clip")
    link_p.add_argument("--media-uri", default=None, help="Path/URI to rendered asset sheet or voice file")
    link_p.add_argument("--credits", type=int, default=0, help="Actual provider credits deducted for this take")
    link_p.add_argument("--cost-usd", type=float, default=0.0, help="Actual cost in USD billed for this take (for dollar-billed providers such as google_tts)")
    link_p.add_argument("--provider", default=None, help="Provider name (e.g. google_flow, google_tts, elevenlabs, fish_audio)")
    link_p.add_argument("--model", default=None, help="Model name used for this take")
    link_p.add_argument("--provider-handle", default=None, help="Provider asset/gallery handle")
    link_p.add_argument("--metadata-json", default=None, help="Optional JSON metadata (e.g. chars, duration_sec)")
    link_p.add_argument("--prompt", default=None, help="Exact prompt sent for this take (video prompt when --video is given, else the frame prompt)")
    link_p.add_argument("--start-prompt", default=None, help="Exact prompt used for the Frame 0 take (overrides --prompt)")
    link_p.add_argument("--end-prompt", default=None, help="Exact prompt used for the Frame N take (overrides --prompt)")
    link_p.add_argument("--provider-prompt", default=None, help="Provider-formatted video prompt, if different from --prompt")
    link_p.add_argument("--conditioning-mode", default=None, help="How the video take was conditioned (a conditioning_modes value from model_registry.json, e.g. start_end_frames, reference_images)")
    link_p.add_argument("--refs", default=None, help="Comma-separated referenced asset_ids/@tags or image_shot IDs to link via FK junction tables")
    link_p.add_argument("--anchor-frame-id", type=int, default=None, help="Explicit Frame 0 image_shots.id that Frame N is anchored on")

    # 7. db-export-json (human-only export)
    exj_p = subparsers.add_parser(
        "db-export-json",
        help="Export SQLite movie_memory.db to human-readable JSON (for human inspection; agents query SQLite directly)",
    )
    exj_p.add_argument("--db", default="./movie_memory.db", help="Path to SQLite Continuity DB")
    exj_p.add_argument("--out", default=None, help="Optional custom output JSON path")

    # 12. db-query
    dq_p = subparsers.add_parser("db-query", help="Return JSON dashboard payload from SQLite movie_memory.db")
    dq_p.add_argument("--db", required=True, help="Path to SQLite Continuity DB")
    dq_p.add_argument("--q", default="", help="Optional RAG search query")
    dq_p.add_argument("--status", default="all", choices=["all", "approved", "locked", "rejected", "pending"], help="Approval status filter")

    # 13. db-update
    du_p = subparsers.add_parser("db-update", help="Update a scene, shot, or asset directly in SQLite movie_memory.db")
    du_p.add_argument("--db", required=True, help="Path to SQLite Continuity DB")
    du_p.add_argument("--type", required=True, choices=["scene", "shot", "image_shot", "video_shot", "audio_shot", "asset", "asset_take"], help="Record table")
    du_p.add_argument("--id", required=True, help="scene_id, shot_id, or asset_id/@tag")
    du_p.add_argument("--status", default=None, choices=["approved", "locked", "rejected", "pending"], help="Approval status")
    du_p.add_argument("--note", default=None, help="Review note")
    du_p.add_argument("--rejected-takes", default=None, help="JSON array of rejected take URIs")
    du_p.add_argument("--start-frame", default=None, help="Start frame URI")
    du_p.add_argument("--end-frame", default=None, help="End frame URI")
    du_p.add_argument("--video", default=None, help="Rendered video URI")
    du_p.add_argument("--media-uri", default=None, help="Asset media URI")
    du_p.add_argument("--title", default=None, help="Optional title if creating record")

    # 14. db-signals
    ds_p = subparsers.add_parser("db-signals", help="List pending human signals in SQLite signals queue")
    ds_p.add_argument("--db", required=True, help="Path to SQLite Continuity DB")
    ds_p.add_argument("--shot-id", default=None, help="Optional shot_id filter")

    # 15. db-signal-add
    dsa_p = subparsers.add_parser("db-signal-add", help="Add a human signal to SQLite signals queue")
    dsa_p.add_argument("--db", required=True, help="Path to SQLite Continuity DB")
    dsa_p.add_argument("--table", required=True, choices=["scene", "shot", "image_shot", "video_shot", "audio_shot", "asset"], help="Target table")
    dsa_p.add_argument("--target-id", required=True, help="Target record ID")
    dsa_p.add_argument("--scene-id", default="", help="Optional scene_id")
    dsa_p.add_argument("--shot-id", default=None, help="Optional shot_id")
    dsa_p.add_argument("--type", default="regenerate", choices=["regenerate", "modify", "reject", "lock", "custom"], help="Signal type")
    dsa_p.add_argument("--instruction", default="", help="Optional instruction or reason for the agent")

    # 16. db-signal-done
    dsd_p = subparsers.add_parser("db-signal-done", help="Delete an executed signal from SQLite signals queue")
    dsd_p.add_argument("--db", required=True, help="Path to SQLite Continuity DB")
    dsd_p.add_argument("--id", required=True, type=int, help="Signal ID to delete")

    # 17. db-dependents
    dd_p = subparsers.add_parser("db-dependents", help="Discover all downstream dependents for a target record")
    dd_p.add_argument("--db", required=True, help="Path to SQLite Continuity DB")
    dd_p.add_argument("--table", required=True, choices=["shot", "image_shot", "video_shot", "asset"], help="Target table")
    dd_p.add_argument("--id", required=True, help="Target record ID")

    # 18. db-record-audio
    dra_p = subparsers.add_parser("db-record-audio", help="Register a recorded audio take in audio_shots")
    dra_p.add_argument("--db", required=True, help="Path to SQLite Continuity DB")
    dra_p.add_argument("--shot-id", required=True, help="Target shot_id")
    dra_p.add_argument("--audio-path", required=True, help="Relative path to audio file")
    dra_p.add_argument("--language", default="en", help="Language code (e.g. en, ar, fr)")
    dra_p.add_argument("--stem-type", default="DX", help="Stem type (DX, AMB, SFX, MX)")
    dra_p.add_argument("--cue-id", default="", help="Cue identifier for SFX/MX/AMB stems (defaults to filename stem)")
    dra_p.add_argument("--provider", default="human_mic", help="Provider name")
    dra_p.add_argument("--model", default="human_mic", help="Model or mic source")
    dra_p.add_argument("--prompt", default="", help="Script/prompt text")
    dra_p.add_argument("--provider-handle", default="", help="Provider voice/generation handle (e.g. voice_id)")
    dra_p.add_argument("--voice-id", default="", help="Alias for --provider-handle (TTS voice ID)")
    dra_p.add_argument("--credits", type=int, default=0, help="Actual provider credits deducted for this take")
    dra_p.add_argument("--cost-usd", type=float, default=0.0, help="Actual cost in USD billed for this take (e.g. 0.00135 for google_tts)")
    dra_p.add_argument("--metadata-json", default=None, help="Optional JSON metadata (e.g. prompt_tokens, output_audio_tokens, duration_sec)")
    dra_p.add_argument("--status", default="locked", choices=["approved", "locked", "pending", "rejected"], help="Initial status")

    # 19. db-repair
    rep_p = subparsers.add_parser("db-repair", help="Repair duplicate paths/takes, backfill cue_id, merge junk assets, and enforce unique indexes")
    rep_p.add_argument("--db", required=True, help="Path to SQLite Continuity DB")
    rep_p.add_argument("--dry-run", action="store_true", help="Preview changes without modifying the database")

    # 20. preflight
    pf_p = subparsers.add_parser("preflight", help="Run zero-cost prompt pre-flight validation (e.g. Kling 4.5)")
    pf_p.add_argument("prompt", help="Path to the prompt text file")
    pf_p.add_argument("--model", default="kling-4.5-preview", help="Target model id (default: kling-4.5-preview)")
    pf_p.add_argument("--seconds", "--duration", dest="seconds", type=float, default=None, help="Target clip duration in seconds")
    pf_p.add_argument("--mode", choices=["auto", "t2v", "refs"], default="auto", help="auto (default): refs when --refs > 0, else t2v")
    pf_p.add_argument("--refs", type=int, default=0, help="Number of attached reference images (0 = text-to-video)")
    pf_p.add_argument("--limit", type=int, default=None, help="Prompt character limit override")
    pf_p.add_argument("--strict", action="store_true", help="Exit non-zero if any FAIL is reported")

    args = parser.parse_args()
    if args.command == "init":
        cmd_init(args)
    elif args.command == "validate":
        cmd_validate(args)
    elif args.command == "export":
        cmd_export(args)
    elif args.command == "db-ingest":
        cmd_db_ingest(args)
    elif args.command == "rag-search":
        cmd_rag_search(args)
    elif args.command == "rag-context-pack":
        cmd_rag_context_pack(args)
    elif args.command == "db-link-media":
        cmd_db_link_media(args)
    elif args.command == "db-export-json":
        cmd_db_export_json(args)
    elif args.command == "db-query":
        cmd_db_query(args)
    elif args.command == "db-update":
        cmd_db_update(args)
    elif args.command == "db-signals":
        cmd_db_signals(args)
    elif args.command == "db-signal-add":
        cmd_db_signal_add(args)
    elif args.command == "db-signal-done":
        cmd_db_signal_done(args)
    elif args.command == "db-dependents":
        cmd_db_dependents(args)
    elif args.command == "db-record-audio":
        cmd_db_record_audio(args)
    elif args.command == "db-repair":
        cmd_db_repair(args)
    elif args.command == "preflight":
        cmd_preflight(args)


if __name__ == "__main__":
    main()
