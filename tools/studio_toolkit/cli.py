"""
Command Line Interface for Studio Toolkit & Movie Continuity RAG Database.
Usage:
  python3 .agents/tools/studio_toolkit/cli.py validate <project_or_scene_json>
  python3 .agents/tools/studio_toolkit/cli.py export <project_or_scene_json> <output_dir>
  python3 .agents/tools/studio_toolkit/cli.py db-ingest <project_or_scene_json> [--db ./movie_memory.db]
  python3 .agents/tools/studio_toolkit/cli.py rag-search [--db ./movie_memory.db] [--query "..."] [--tags "@char_a,@char_b"] [--location "@loc_x"]
  python3 .agents/tools/studio_toolkit/cli.py rag-context-pack [--db ./movie_memory.db] [--location "@loc_x"] [--characters "@char_a,@char_b"]
  python3 .agents/tools/studio_toolkit/cli.py db-link-media [--db ./movie_memory.db] [--shot-id SHOT_ID] [--start-frame URI] [--end-frame URI] [--video URI]
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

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
            f"  [✓] Asset Registry checked. Found {len(flow_tags)} Google Flow tags: {', '.join(flow_tags)}"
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
    filepath = Path(args.project_file)
    output_dir = Path(args.output_dir)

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
    res = db.build_context_pack(
        location=args.location, characters=chars, props=props
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_db_link_media(args):
    db = MovieContinuityDB(Path(args.db))
    res = db.link_media(
        shot_id=args.shot_id,
        asset_id=args.asset_id,
        start_frame_uri=args.start_frame,
        end_frame_uri=args.end_frame,
        video_uri=args.video,
        veo_video_uri=args.veo_video,
        omni_video_uri=args.omni_video,
        media_uri=args.media_uri,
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
    # If in plugin root: tools/studio_toolkit/cli.py -> parent.parent is plugin root
    # If in .agents: .agents/tools/studio_toolkit/cli.py -> parent.parent.parent is project root
    plugin_templates = current_file.parent.parent / "templates"
    if not plugin_templates.exists():
        plugin_templates = current_file.parent.parent.parent / "templates"

    if plugin_templates.exists():
        for tpl in plugin_templates.glob("**/*.template.md"):
            rel = tpl.relative_to(plugin_templates)
            dest = target / "templates" / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(tpl, dest)
        print(f"  [✓] Standard prompt templates copied to {target / 'templates'}.")

    # 3. Create project_master.json
    project_master_path = target / "project_master.json"
    if not project_master_path.exists():
        master_data = {
            "project_title": title,
            "logline": logline,
            "visual_archetype": "Cinematic 3D Animation / High Aesthetic Realism",
            "color_space": "Rec.709",
            "aspect_ratio": "16:9",
            "frame_rate_fps": 24,
            "asset_registry": {
                "characters": [],
                "locations": [],
                "props": []
            },
            "world_state_timeline": [],
            "scenes": []
        }
        project_master_path.write_text(json.dumps(master_data, indent=2), encoding="utf-8")
        print(f"  [✓] Scaffolded master project manifest: {project_master_path.name}")
    else:
        print(f"  [!] {project_master_path.name} already exists. Skipping overwrite.")

    # 4. Initialize Movie Continuity RAG DB
    db_path = target / "movie_memory.db"
    db = MovieContinuityDB(str(db_path))
    print(f"  [✓] Movie Continuity RAG DB initialized at {db_path.name}")

    print("\n🎉 Studio Project initialized successfully!")
    print(f"Next steps:")
    print(f"  1. Register your characters, locations, and props in 'project_master.json'")
    print(f"  2. Generate your initial asset turnaround sheets via Art Director")
    print(f"  3. Ingest assets into RAG: python3 {current_file.name} db-ingest project_master.json")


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
        "validate", help="Validate project/scene JSON manifest against schemas and rules"
    )
    val_p.add_argument("project_file", help="Path to project or scene master JSON file")

    # 2. export
    exp_p = subparsers.add_parser(
        "export", help="Export project/scene data to full production folder hierarchy"
    )
    exp_p.add_argument("project_file", help="Path to project or scene master JSON file")
    exp_p.add_argument("output_dir", help="Target output folder path")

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


if __name__ == "__main__":
    main()
