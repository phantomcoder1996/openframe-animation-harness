"""
Studio Toolkit - Deterministic Schema Validation, Flow Tag Checking, Keyframe (Frame 0 / Frame N) Validation,
and Dual-Engine (Omni + Veo) Production Packaging.
Zero external dependencies (uses standard library only).
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Schemas and Validation Rules
MAX_SHOT_DURATION_SECONDS = 10.0
ALLOWED_ENGINES = [
    "Veo 3.1",
    "Gemini Omni Flash",
    "Hybrid (Veo 3.1 + Gemini Omni Flash)",
]


def _load_model_durations() -> Dict[str, float]:
    """Load per-model max_duration_sec from model_registry.json when present."""
    registry_path = Path(__file__).resolve().parents[2] / "model_registry.json"
    if not registry_path.exists():
        return {}
    try:
        data = json.loads(registry_path.read_text(encoding="utf-8"))
        return {
            k: float(v["max_duration_sec"])
            for k, v in data.get("models", {}).items()
            if "max_duration_sec" in v
        }
    except Exception:
        return {}


def _resolve_shot_max_duration(shot: Dict[str, Any], registry_durations: Dict[str, float]) -> float:
    """Resolve the active model's duration ceiling for a shot (never hardcoded to Flow)."""
    video_model = str(shot.get("video_model") or "").strip().lower()
    if video_model and video_model in registry_durations:
        return registry_durations[video_model]
    engine = str(shot.get("primary_engine") or "").lower()
    if "omni 1.2" in engine or "omni-1.2" in engine:
        return registry_durations.get("omni-1.2", 15.0)
    return MAX_SHOT_DURATION_SECONDS


def validate_scene_manifest(
    manifest_data: Dict[str, Any], known_asset_tags: List[str] = None
) -> List[str]:
    """
    Validates a scene manifest dictionary (supporting single-engine or dual-engine + Start/End Keyframe mode).
    Returns a list of error strings (empty if valid).
    """
    errors = []

    if "scene_manifest" not in manifest_data:
        return ["Missing top-level 'scene_manifest' key."]

    sm = manifest_data["scene_manifest"]
    scene_id = sm.get("scene_id", "UNKNOWN_SCENE")

    if not sm.get("narrative_title"):
        errors.append(f"[{scene_id}] Missing 'narrative_title'.")

    master_env = sm.get("master_environment", {})
    if not master_env.get("location_id"):
        errors.append(f"[{scene_id}] Missing 'master_environment.location_id'.")
    if not master_env.get("spatial_anchors"):
        errors.append(f"[{scene_id}] Missing 'master_environment.spatial_anchors'.")
    if not master_env.get("lighting_vector"):
        errors.append(f"[{scene_id}] Missing 'master_environment.lighting_vector'.")

    shot_seq = sm.get("shot_sequence", [])
    if not shot_seq or not isinstance(shot_seq, list):
        errors.append(f"[{scene_id}] 'shot_sequence' must be a non-empty list.")
        return errors

    registry_durations = _load_model_durations()
    for idx, shot in enumerate(shot_seq):
        shot_id = shot.get("shot_id", f"SHOT_{idx+1}")
        duration = shot.get("duration_seconds", 0)
        shot_ceiling = _resolve_shot_max_duration(shot, registry_durations)

        # Model-bound generation limit rule
        if duration <= 0:
            errors.append(f"[{scene_id} -> {shot_id}] Duration must be greater than 0.")
        elif duration > shot_ceiling:
            errors.append(
                f"[{scene_id} -> {shot_id}] Duration {duration}s exceeds active model ceiling ({shot_ceiling}s)!"
            )

        engine = shot.get("primary_engine")
        if engine not in ALLOWED_ENGINES:
            errors.append(
                f"[{scene_id} -> {shot_id}] Invalid primary_engine '{engine}'. Must be one of {ALLOWED_ENGINES}."
            )

        gen_prompt = shot.get("generation_prompt", "")
        veo_interp = shot.get("veo_interpolation_prompt", "")
        omni_prompt = shot.get("omni_structured_prompt", {})

        # Validate Veo prompts when primary_engine is Veo 3.1 or Hybrid (or if provided in dual mode)
        if engine in ["Veo 3.1", "Hybrid (Veo 3.1 + Gemini Omni Flash)"] or gen_prompt or veo_interp:
            if not gen_prompt and not veo_interp:
                errors.append(
                    f"[{scene_id} -> {shot_id}] Veo 3.1 shot missing 'generation_prompt' or 'veo_interpolation_prompt'."
                )
            if gen_prompt and not any(
                bracket in gen_prompt
                for bracket in ["[Cinematography", "[Subject", "[Action"]
            ):
                errors.append(
                    f"[{scene_id} -> {shot_id}] Veo 'generation_prompt' should follow the ordered formula [Subject & Action] + [Shot & Camera] + [Location] + [Style] + [Lighting] + [Timed Sound & Dialogue]..."
                )

        # Validate Omni prompts when primary_engine is Gemini Omni Flash or Hybrid (or if provided in dual mode)
        if engine in ["Gemini Omni Flash", "Hybrid (Veo 3.1 + Gemini Omni Flash)"] or omni_prompt:
            if not isinstance(omni_prompt, dict) or not omni_prompt:
                errors.append(
                    f"[{scene_id} -> {shot_id}] Gemini Omni Flash shot missing 'omni_structured_prompt' dictionary."
                )
            else:
                for req_key in ["goal", "input_roles", "scene", "motion", "constraints"]:
                    if not omni_prompt.get(req_key):
                        errors.append(
                            f"[{scene_id} -> {shot_id}] Omni prompt missing '{req_key}'."
                        )

        # Validate optional Start/End Keyframe Prompts (Frame 0 / Frame N)
        keyframes = shot.get("keyframe_prompts", {})
        if keyframes:
            sf_prompt = keyframes.get("start_frame_prompt", "")
            ef_prompt = keyframes.get("end_frame_prompt", "")
            if not sf_prompt:
                errors.append(
                    f"[{scene_id} -> {shot_id}] 'keyframe_prompts' provided but missing 'start_frame_prompt' (Frame 0)."
                )
            if not ef_prompt:
                errors.append(
                    f"[{scene_id} -> {shot_id}] 'keyframe_prompts' provided but missing 'end_frame_prompt' (Frame N)."
                )
            elif "frame 0" not in ef_prompt.lower() and "frame_0" not in ef_prompt.lower():
                errors.append(
                    f"[{scene_id} -> {shot_id}] 'end_frame_prompt' (Frame N) must anchor on Frame 0 using the Delta-Edit Method."
                )

        # Check transition specs
        transition = shot.get("transition_to_next")
        if idx < len(shot_seq) - 1 and not transition:
            errors.append(
                f"[{scene_id} -> {shot_id}] Non-final shot missing 'transition_to_next' specification."
            )

    return errors


def validate_world_state(world_state_data: Dict[str, Any]) -> List[str]:
    """
    Validates world_state_timeline.json structure.
    """
    errors = []
    if "world_state_timeline" not in world_state_data:
        return ["Missing top-level 'world_state_timeline' key."]

    timeline = world_state_data["world_state_timeline"]
    if not isinstance(timeline, list):
        return ["'world_state_timeline' must be a list of scene state records."]

    for entry in timeline:
        s_id = entry.get("scene_id", "UNKNOWN")
        if not entry.get("characters_present") and not entry.get("environment_state"):
            errors.append(
                f"[{s_id}] State entry missing characters_present or environment_state."
            )

    return errors


def validate_asset_registry(
    registry_data: Dict[str, Any],
) -> Tuple[List[str], List[str]]:
    """
    Validates asset_registry.json. Returns (errors, list_of_flow_tags).
    """
    errors = []
    flow_tags = []

    if "asset_registry" not in registry_data:
        return (["Missing top-level 'asset_registry' key."], [])

    reg = registry_data["asset_registry"]
    for category in ["characters", "locations", "props", "voices"]:
        items = reg.get(category, [])
        for item in items:
            item_id = item.get("asset_id")
            asset_tag = item.get("asset_tag") or item.get("flow_tag")
            if not item_id:
                errors.append(f"[{category}] Asset missing 'asset_id'.")
            if not asset_tag:
                errors.append(f"[{category}] Asset '{item_id}' missing 'asset_tag' (@handle).")
            elif not asset_tag.startswith("@"):
                errors.append(
                    f"[{category}] Asset '{item_id}' asset_tag '{asset_tag}' must start with '@'."
                )
            else:
                flow_tags.append(asset_tag)

            prompt = item.get("locking_prompt") or item.get("voice_prompt")
            if not prompt:
                errors.append(
                    f"[{category}] Asset '{item_id}' missing 'locking_prompt' or 'voice_prompt'."
                )

    return (errors, flow_tags)


def validate_dialogue_performances(audio_package: Dict[str, Any]) -> List[str]:
    """
    Validates sentence-level dialogue performances for Gemini TTS Flash.
    """
    errors = []
    dialogue_lines = audio_package.get("dialogue_lines", [])
    for idx, d in enumerate(dialogue_lines):
        line_id = d.get("line_id", f"LINE_{idx+1}")
        if not d.get("character"):
            errors.append(f"[{line_id}] Missing 'character'.")
        if not d.get("line"):
            errors.append(f"[{line_id}] Missing spoken 'line' text.")

        # Check Gemini TTS Flash performance directives
        perf = d.get("gemini_tts_flash_directive", {})
        if perf:
            stab = perf.get("stability")
            if stab is not None and not (0.0 <= stab <= 1.0):
                errors.append(
                    f"[{line_id}] Gemini TTS stability {stab} must be between 0.0 and 1.0."
                )
            if not perf.get("intonation"):
                errors.append(
                    f"[{line_id}] Missing 'intonation' in gemini_tts_flash_directive."
                )
            if not perf.get("tone"):
                errors.append(
                    f"[{line_id}] Missing 'tone' in gemini_tts_flash_directive."
                )

    return errors
