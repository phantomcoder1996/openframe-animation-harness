"""
Studio Exporter - Converts structured production data into human copy-pasteable files
(including Veo Frame 0 / Frame N Keyframe Image Prompts, Veo First/Last Frame & 5-Part Video Prompts,
and Gemini Omni <=10s Reference-Materials Video Prompts) and validated machine JSON manifests.
"""

import json
from pathlib import Path
from typing import Any, Dict


def export_production_package(
    project_data: Dict[str, Any], output_root: Path
) -> Dict[str, int]:
    """
    Exports the complete multi-folder production package.
    Returns stats dictionary of generated files.
    """
    output_root.mkdir(parents=True, exist_ok=True)
    stats = {
        "files_created": 0,
        "scenes_exported": 0,
        "assets_locked": 0,
        "keyframes_exported": 0,
    }

    # 00_story_and_screenplay
    story_dir = output_root / "00_story_and_screenplay"
    story_dir.mkdir(exist_ok=True)

    if "narrative_treatment" in project_data:
        (story_dir / "narrative_treatment.md").write_text(
            project_data["narrative_treatment"], encoding="utf-8"
        )
        stats["files_created"] += 1

    if "screenplay" in project_data:
        (story_dir / "full_screenplay.txt").write_text(
            project_data["screenplay"], encoding="utf-8"
        )
        stats["files_created"] += 1

    if "co_director_directive" in project_data:
        cdd = project_data["co_director_directive"]
        (story_dir / "co_director_directive.json").write_text(
            json.dumps(cdd, indent=2), encoding="utf-8"
        )
        stats["files_created"] += 1

        cfg = cdd.get("creative_configuration", {})
        dirs = cdd.get("agent_specific_directives", {})
        strat_doc = "# Co-Director Directorial Strategy & Point-of-View (POV)\n\n"
        strat_doc += "## Directorial Axes\n"
        strat_doc += f"- **Narrative Mode & POV**: `{cfg.get('narrative_mode')}`\n"
        strat_doc += f"- **Creative Strategy**: `{cfg.get('creative_strategy')}`\n"
        strat_doc += f"- **Aesthetic Archetype**: `{cfg.get('aesthetic_archetype')}`\n\n"
        strat_doc += "## Downstream Agent Directives\n"
        for ag, spec in dirs.items():
            strat_doc += f"### {ag.replace('_', ' ').title()}\n"
            for k, v in spec.items():
                strat_doc += f"- **{k.replace('_', ' ').title()}**: {v}\n"
            strat_doc += "\n"
        (story_dir / "directorial_strategy.md").write_text(strat_doc, encoding="utf-8")
        stats["files_created"] += 1

    # 01_asset_locking
    asset_dir = output_root / "01_asset_locking"
    asset_dir.mkdir(exist_ok=True)

    registry = project_data.get("asset_registry", {})
    (asset_dir / "asset_registry.json").write_text(
        json.dumps({"asset_registry": registry}, indent=2), encoding="utf-8"
    )
    stats["files_created"] += 1

    if "world_state_timeline" in project_data:
        (asset_dir / "world_state_timeline.json").write_text(
            json.dumps(
                {"world_state_timeline": project_data["world_state_timeline"]}, indent=2
            ),
            encoding="utf-8",
        )
        stats["files_created"] += 1

    # Export individual asset prompt text files
    for category in ["characters", "locations", "props", "voices"]:
        cat_dir = asset_dir / category
        cat_dir.mkdir(exist_ok=True)
        items = registry.get(category, [])
        for item in items:
            aid = item.get("asset_id", "asset")
            asset_tag = item.get("asset_tag") or item.get("flow_tag", "")
            prompt = item.get("locking_prompt") or item.get("voice_prompt", "")
            notes = item.get("description", "")
            media_uri = item.get("media_uri") or item.get("uri", "")

            if category == "voices":
                content = f"CHARACTER VOICE ID: {aid}\nASSET AUDIO TAG: {asset_tag}\n"
                if media_uri:
                    content += f"LINKED AUDIO FILE URI: {media_uri}\n"
                content += f"\nVOCAL BLUEPRINT & DESCRIPTION:\n{notes}\n\n"
                if "acoustic_profile" in item:
                    ap = item["acoustic_profile"]
                    content += (
                        "ACOUSTIC PROFILE:\n"
                        f"- Timbre: {ap.get('timbre')}\n"
                        f"- Resonance: {ap.get('resonance')}\n"
                        f"- Pitch: {ap.get('pitch')}\n"
                        f"- Pacing: {ap.get('pacing')}\n"
                        f"- Accent: {ap.get('accent')}\n\n"
                    )
                content += (
                    "=" * 60
                    + "\nAI VOICE DESIGN PROMPT (Gemini TTS / ElevenLabs Voice Design):\n"
                    + "=" * 60
                    + "\n\n"
                )
                content += prompt.strip() + "\n"
                if "baseline_line" in item:
                    content += f"\nBASELINE CALIBRATION LINE:\n\"{item['baseline_line']}\"\n"
                (cat_dir / f"{aid}_voice_design_prompt.txt").write_text(
                    content, encoding="utf-8"
                )
            else:
                content = f"ASSET ID: {aid}\nASSET TAG: {asset_tag}\n"
                if media_uri:
                    content += f"LINKED REFERENCE IMAGE URI: {media_uri}\n"
                content += f"\nDESCRIPTION:\n{notes}\n\n"
                content += (
                    "=" * 60
                    + "\nIMAGE GENERATION LOCKING PROMPT (Gemini 2.5 Flash Image / Nano Banana Pro / Imagen 3):\n"
                    + "=" * 60
                    + "\n\n"
                )
                content += prompt.strip() + "\n"
                (cat_dir / f"{aid}_locking_prompt.txt").write_text(
                    content, encoding="utf-8"
                )

            stats["files_created"] += 1
            stats["assets_locked"] += 1

    # 02_storyboard_previs
    if "storyboard" in project_data:
        sb_dir = output_root / "02_storyboard_previs"
        sb_dir.mkdir(exist_ok=True)
        sb_prompt = project_data["storyboard"].get("grid_prompt", "")
        sb_notes = project_data["storyboard"].get("breakdown", "")
        content = (
            f"STORYBOARD PREVIS PROMPT\n\n{sb_prompt}\n\n"
            + "-" * 40
            + f"\n\nPANEL BREAKDOWN:\n{sb_notes}"
        )
        (sb_dir / "storyboard_sheet_prompt.txt").write_text(content, encoding="utf-8")
        stats["files_created"] += 1

    # 03_production_prompts
    prod_dir = output_root / "03_production_prompts"
    prod_dir.mkdir(exist_ok=True)

    scenes = project_data.get("scenes", [])
    if not scenes and "scene_manifest" in project_data:
        scenes = [project_data]

    for sc in scenes:
        sm = sc.get("scene_manifest", {})
        sc_id = sm.get("scene_id", "SCENE_01")
        sc_dir = prod_dir / sc_id
        sc_dir.mkdir(exist_ok=True)

        # Save JSON manifest
        (sc_dir / "scene_manifest.json").write_text(
            json.dumps(sc, indent=2), encoding="utf-8"
        )
        stats["files_created"] += 1
        stats["scenes_exported"] += 1

        # Save human-ready prompt text files for each shot
        shot_seq = sm.get("shot_sequence", [])
        for idx, shot in enumerate(shot_seq):
            shot_id = shot.get("shot_id", f"SHOT_{idx+1}")
            engine = shot.get("primary_engine", "Veo 3.1")
            hybrid_rec = shot.get("hybrid_routing_recommendation", "")
            duration = shot.get("duration_seconds", 4)
            trans = shot.get("transition_to_next", {})
            stems = shot.get("audio_post_stems", {})
            cond = shot.get("conditioning_assets", [])
            keyframes = shot.get("keyframe_prompts", {})
            media_links = shot.get("media_links", {})

            # Export Keyframe Image Prompts (Frame 0 & Frame N) if present
            if keyframes:
                kf_dir = sc_dir / "keyframes"
                kf_dir.mkdir(exist_ok=True)
                sf_prompt = keyframes.get("start_frame_prompt", "")
                ef_prompt = keyframes.get("end_frame_prompt", "")
                sf_uri = keyframes.get("start_frame_uri") or media_links.get("start_frame_image_uri", "")
                ef_uri = keyframes.get("end_frame_uri") or media_links.get("end_frame_image_uri", "")

                if sf_prompt:
                    kf0_header = (
                        f"SCENE: {sc_id} | SHOT: {shot_id} | KEYFRAME: START FRAME (Frame 0 at t=0.0s)\n"
                        f"TARGET IMAGE MODEL: Gemini 2.5 Flash Image (Nano Banana Pro) / Imagen 3\n"
                        f"LINKED OUTPUT IMAGE URI: {sf_uri}\n"
                        + "=" * 70
                        + "\n\n"
                        + sf_prompt.strip()
                        + "\n"
                    )
                    (kf_dir / f"{shot_id}_frame_0_start.txt").write_text(
                        kf0_header, encoding="utf-8"
                    )
                    stats["files_created"] += 1
                    stats["keyframes_exported"] += 1

                if ef_prompt:
                    kfn_header = (
                        f"SCENE: {sc_id} | SHOT: {shot_id} | KEYFRAME: END FRAME (Frame N at t={duration}s)\n"
                        f"TARGET IMAGE MODEL: Gemini 2.5 Flash Image (Nano Banana Pro) — DELTA-EDIT FROM FRAME 0\n"
                        f"BASELINE ANCHOR IMAGE URI: {sf_uri}\n"
                        f"LINKED OUTPUT IMAGE URI: {ef_uri}\n"
                        + "=" * 70
                        + "\n\n"
                        + ef_prompt.strip()
                        + "\n"
                    )
                    (kf_dir / f"{shot_id}_frame_N_end.txt").write_text(
                        kfn_header, encoding="utf-8"
                    )
                    stats["files_created"] += 1
                    stats["keyframes_exported"] += 1

            # Common Header Helper
            def _build_shot_header(target_label: str) -> str:
                hdr = f"SCENE: {sc_id} | SHOT: {shot_id}\n"
                hdr += f"TARGET ENGINE: {target_label} | DURATION: {duration}s (<= 10.0s Ceiling)\n"
                if shot.get("shot_type") or shot.get("camera_angle") or shot.get("focal_length"):
                    hdr += (
                        f"CAMERA SETUP: {shot.get('shot_type', '')} | "
                        f"Angle: {shot.get('camera_angle', '')} | "
                        f"Lens: {shot.get('focal_length', '')} | "
                        f"Motion: {shot.get('camera_motion', '')}\n"
                    )
                if shot.get("lighting_stage") or shot.get("lighting_vector"):
                    hdr += f"LIGHTING: {shot.get('lighting_stage', '')} — {shot.get('lighting_vector', '')}\n"
                if hybrid_rec:
                    hdr += f"HYBRID ROUTING RECOMMENDATION: {hybrid_rec}\n"
                if shot.get("chained_from_shot_id"):
                    hdr += f"RAG CONTINUITY CHAINED FROM: {shot.get('chained_from_shot_id')}\n"
                if trans:
                    hdr += f"TRANSITION TO NEXT: {trans.get('cut_type')} ({trans.get('notes', '')})\n"
                    if trans.get("j_l_cut_offset"):
                        hdr += f"AUDIO SPLIT OFFSET: {trans.get('j_l_cut_offset')}\n"
                hdr += "-" * 70 + "\n\n"
                return hdr

            def _build_footer() -> str:
                ftr = ""
                if cond:
                    ftr += "CONDITIONING ASSETS / GOOGLE FLOW @TAGS & MEDIA URIS:\n"
                    for c in cond:
                        ftr += f"- Role: {c.get('role')} -> Tag: {c.get('flow_tag', '')} (URI: {c.get('uri', '')})\n"
                    ftr += "\n"
                if media_links:
                    ftr += "RAG DATABASE LINKED MEDIA FILES:\n"
                    for mk, mv in media_links.items():
                        ftr += f"- {mk}: {mv}\n"
                    ftr += "\n"
                ftr += (
                    "AUDIO STEMS (4-STEM SOUNDSTAGE):\n"
                    f"- Ambience (AMB): {stems.get('ambience')}\n"
                    f"- Foley/SFX (SFX): {stems.get('foley')}\n"
                    f"- Dialogue (DX): {stems.get('dialogue')}\n"
                )
                if stems.get("music"):
                    ftr += f"- Score (MX): {stems.get('music')}\n"
                return ftr

            has_veo = bool(shot.get("generation_prompt") or shot.get("veo_interpolation_prompt"))
            has_omni = bool(shot.get("omni_structured_prompt"))

            # Export Veo 3.1 Card if present
            if has_veo or engine == "Veo 3.1":
                veo_card = _build_shot_header("Google Veo 3.1")
                if keyframes:
                    sf_uri = keyframes.get("start_frame_uri") or media_links.get("start_frame_image_uri", "")
                    ef_uri = keyframes.get("end_frame_uri") or media_links.get("end_frame_image_uri", "")
                    veo_card += (
                        "VEO 3.1 START & END KEYFRAME ANCHORS:\n"
                        f"- first_frame (Frame 0 at 00:00): {sf_uri} (Prompt: keyframes/{shot_id}_frame_0_start.txt)\n"
                        f"- last_frame (Frame N at 00:0{duration}): {ef_uri} (Prompt: keyframes/{shot_id}_frame_N_end.txt)\n\n"
                    )
                if shot.get("veo_interpolation_prompt"):
                    veo_card += (
                        "MODE A — VEO 3.1 FIRST & LAST FRAME INTERPOLATION PROMPT (PRIMARY):\n\n"
                        + shot["veo_interpolation_prompt"].strip()
                        + "\n\n"
                    )
                if shot.get("generation_prompt"):
                    veo_card += (
                        "MODE B — VEO 3.1 5-PART CINEMATOGRAPHIC PROMPT:\n\n"
                        + shot["generation_prompt"].strip()
                        + "\n\n"
                    )
                veo_card += _build_footer()
                (sc_dir / f"{shot_id}_veo_3.1.txt").write_text(veo_card, encoding="utf-8")
                stats["files_created"] += 1

            # Export Gemini Omni Flash Card if present
            if has_omni or engine == "Gemini Omni Flash":
                omni_card = _build_shot_header("Gemini Omni Flash (<= 10.0s Reference Materials)")
                omni_card += "GEMINI OMNI FLASH STRUCTURED PROMPT:\n\n"
                omni = shot.get("omni_structured_prompt", {})
                for k, v in omni.items():
                    if isinstance(v, list):
                        omni_card += f"[{k.upper()}]:\n" + "\n".join(f"  - {item}" for item in v) + "\n\n"
                    elif isinstance(v, dict):
                        omni_card += f"[{k.upper()}]:\n" + "\n".join(f"  - {dk}: {dv}" for dk, dv in v.items()) + "\n\n"
                    else:
                        omni_card += f"[{k.upper()}]: {v}\n\n"
                omni_card += _build_footer()
                (sc_dir / f"{shot_id}_gemini_omni_flash.txt").write_text(
                    omni_card, encoding="utf-8"
                )
                stats["files_created"] += 1

        # If scene has a compound timestamp prompt, export it
        if "compound_timestamp_prompt" in sc:
            c_content = f"VEO 3.1 MULTI-SHOT COMPOUND TIMESTAMP PROMPT (Total: {sc.get('total_duration', 10)}s)\n\n"
            c_content += sc["compound_timestamp_prompt"] + "\n"
            (sc_dir / "compound_timestamp_veo.txt").write_text(c_content, encoding="utf-8")
            stats["files_created"] += 1

        # If scene has a compound Omni multi-beat prompt, export it
        if "compound_omni_prompt" in sc:
            o_content = "GEMINI OMNI 10-SECOND MULTI-BEAT REFERENCE-CONDITIONED PROMPT\n\n"
            o_content += sc["compound_omni_prompt"] + "\n"
            (sc_dir / "compound_multibeat_omni.txt").write_text(o_content, encoding="utf-8")
            stats["files_created"] += 1

    # 04_audio_and_post
    post_dir = output_root / "04_audio_and_post"
    post_dir.mkdir(exist_ok=True)
    if "audio_package" in project_data:
        ap = project_data["audio_package"]
        (post_dir / "audio_stems_manifest.json").write_text(
            json.dumps(ap, indent=2), encoding="utf-8"
        )
        stats["files_created"] += 1

        dialogue_lines = ap.get("dialogue_lines", [])
        if dialogue_lines:
            diag_dir = post_dir / "dialogue"
            diag_dir.mkdir(exist_ok=True)
            cue_sheet = "# Dialogue Performance & AI Speech Cue Sheet (Gemini TTS Flash)\n\n"
            cue_sheet += "This cue sheet specifies sentence-level intonation, emphasis, stability, and emotional tone for each character line.\n\n"

            for d in dialogue_lines:
                lid = d.get("line_id", "LINE")
                char = d.get("character", "CHARACTER")
                vtag = d.get("voice_anchor", "")
                text = d.get("line", "")
                perf = d.get("gemini_tts_flash_directive", {})
                dur = d.get("duration_seconds", "")

                cue_sheet += f"## {lid} — {char} (Anchor: `{vtag}`)\n"
                cue_sheet += f"- **Spoken Line**: \"{text}\"\n"
                if "phonetic_markup" in d:
                    cue_sheet += f"- **Phonetic Delivery**: {d['phonetic_markup']}\n"
                cue_sheet += f"- **Target Duration**: {dur}s\n"
                if perf:
                    cue_sheet += f"- **Intonation Contour**: {perf.get('intonation')}\n"
                    cue_sheet += f"- **Primary Emphasis**: **{perf.get('primary_emphasis')}**\n"
                    cue_sheet += f"- **Stability**: {perf.get('stability')} (0.0=unstable/shuddering to 1.0=steady)\n"
                    cue_sheet += f"- **Emotional Tone**: {perf.get('tone')}\n"
                    cue_sheet += f"- **Speaking Rate**: {perf.get('speaking_rate', 1.0)}x\n"
                    cue_sheet += f"- **Gemini TTS Flash Style Prompt**:\n  > \"{perf.get('style_prompt')}\"\n\n"
                else:
                    cue_sheet += f"- **Delivery Note**: {d.get('delivery', '')}\n\n"

                tts_file_content = (
                    f"LINE ID: {lid} | CHARACTER: {char} | VOICE TAG: {vtag}\n"
                )
                tts_file_content += f"SPOKEN TEXT: \"{text}\"\n"
                if "phonetic_markup" in d:
                    tts_file_content += f"PHONETIC NOTATION: {d['phonetic_markup']}\n"
                tts_file_content += f"TARGET DURATION: {dur}s\n"
                tts_file_content += "-" * 50 + "\n"
                if perf:
                    tts_file_content += f"INTONATION: {perf.get('intonation')}\n"
                    tts_file_content += f"EMPHASIS: {perf.get('primary_emphasis')}\n"
                    tts_file_content += f"STABILITY: {perf.get('stability')}\n"
                    tts_file_content += f"TONE: {perf.get('tone')}\n"
                    tts_file_content += f"RATE: {perf.get('speaking_rate', 1.0)}x\n\n"
                    tts_file_content += "GEMINI TTS FLASH STYLE DIRECTIVE:\n"
                    tts_file_content += f"\"{perf.get('style_prompt')}\"\n"
                (diag_dir / f"{lid}_{char.lower().replace(' ', '_')}_gemini_tts.txt").write_text(
                    tts_file_content, encoding="utf-8"
                )
                stats["files_created"] += 1

            (diag_dir / "dialogue_performance_cue_sheet.md").write_text(
                cue_sheet, encoding="utf-8"
            )
            stats["files_created"] += 1

    if "post_conform_guide" in project_data:
        (post_dir / "post_conform_guide.md").write_text(
            project_data["post_conform_guide"], encoding="utf-8"
        )
        stats["files_created"] += 1

    # Master Production Bible
    if "production_bible" in project_data:
        (output_root / "PRODUCTION_BIBLE.md").write_text(
            project_data["production_bible"], encoding="utf-8"
        )
        stats["files_created"] += 1

    return stats
