"""Unit & integration tests for grounded Stage 1/2/3 vision synthesis and curation wiring."""

import copy
import json
import sys
from pathlib import Path

from PIL import Image
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "tools" / "curation"))
sys.path.insert(0, str(REPO_ROOT / "tools" / "curation" / "archive"))

import vision_synthesis as vs  # noqa: E402
import curation_studio_webui as webui  # noqa: E402


def _make_crop(path: Path, border_rgb=(15, 15, 15), center_rgb=(140, 115, 100)):
    im = Image.new("RGB", (128, 128), border_rgb)
    for x in range(32, 96):
        for y in range(24, 104):
            im.putpixel((x, y), center_rgb)
    im.save(path)


def test_measured_brightness_ignores_dark_hair_border(tmp_path):
    portrait = tmp_path / "dark_hair_medium_face.png"
    _make_crop(portrait, border_rgb=(15, 15, 15), center_rgb=(145, 125, 115))
    assert vs._measured_brightness(portrait) == "medium"

    night_scene = tmp_path / "night_crop.png"
    _make_crop(night_scene, border_rgb=(10, 10, 10), center_rgb=(60, 50, 45))
    assert vs._measured_brightness(night_scene) == "dark"

    bright_scene = tmp_path / "bright_crop.png"
    _make_crop(bright_scene, border_rgb=(190, 190, 190), center_rgb=(225, 220, 215))
    assert vs._measured_brightness(bright_scene) == "bright"


def test_extract_json_object_repairs_minor_truncation():
    clean = vs._extract_json_object('{"a": 1, "b": "ok"}')
    assert clean == {"a": 1, "b": "ok"}

    prefixed = vs._extract_json_object('Here is the JSON:\n{"a": 2, "items": ["x"]}')
    assert prefixed == {"a": 2, "items": ["x"]}

    truncated = vs._extract_json_object('{"brightness": "medium", "defects": ["waxy forehead", "heavy eye')
    assert truncated["brightness"] == "medium"
    assert truncated["defects"][0] == "waxy forehead"


def test_clean_char_preferences_separates_misfiled_dislikes():
    likes, dislikes = vs._clean_char_preferences({
        "director_likes": [
            "Visible micro-pore dermal roll-off",
            "Dislike: SMOKY EYES",
            "Slot #15 (B): colors are too saturated. Dislike: Makeup",
        ],
        "director_dislikes": [
            "Heavy smoky eyes",
            "Plastic CGI airbrushing",
        ],
    })
    assert likes == ["Visible micro-pore dermal roll-off"]
    assert "SMOKY EYES" in dislikes
    assert "Makeup" in dislikes
    assert all("dislike:" not in x.lower() for x in likes)


def test_filter_synthesis_catalog_excludes_stylized_and_master():
    raw_cat = {
        "Master": ["Master-Vespera_Phase1_Trained.safetensors"],
        "Experimental": [
            "Experimental-Cyborg.safetensors",
            "Experimental-Ink_Sketch.safetensors",
            "Experimental-Famegrid_Spice.safetensors",
        ],
        "Detailer": ["Detailer-Fine_Details.safetensors", "Detailer-Smoky_Eyeliner.safetensors"],
        "Realism": ["Realism-Kodak_Portra.safetensors", "Realism-Jibs_Natural.safetensors"],
    }
    filtered = vs._filter_synthesis_catalog(raw_cat, director_guidance="", phase1_mode=True)
    assert "Master" not in filtered
    assert filtered["Experimental"] == ["Experimental-Famegrid_Spice.safetensors"]
    assert filtered["Detailer"] == ["Detailer-Fine_Details.safetensors"]

    # Explicit user request allows requested stylized item
    explicit = vs._filter_synthesis_catalog(raw_cat, director_guidance="try cyborg", phase1_mode=True)
    assert "Experimental-Cyborg.safetensors" in explicit["Experimental"]


def test_negative_tag_validator_blocks_positive_wishes_and_prose():
    assert vs._is_valid_negative_tag("waxy skin sheen") is True
    assert vs._is_valid_negative_tag("heavy smoky eyeliner") is True
    assert vs._is_valid_negative_tag("orange skin tone") is True

    assert vs._is_valid_negative_tag("soft lighting") is False
    assert vs._is_valid_negative_tag("thicker thighs") is False
    assert vs._is_valid_negative_tag("more natural hair texture") is False
    assert vs._is_valid_negative_tag("Avoid harsh lighting sliders.") is False
    assert vs._is_valid_negative_tag("Maintain a natural, healthy appearance in the face.") is False


def test_stage3_drops_self_swaps_noops_duplicates_and_evolves_losing_sets(tmp_path, monkeypatch):
    crops_dir = tmp_path / "crops"
    ws_dir = tmp_path / "ws"
    vault_dir = tmp_path / "vault"
    crops_dir.mkdir()
    ws_dir.mkdir()
    vault_dir.mkdir()
    monkeypatch.setattr(vs, "LOG_PATH", tmp_path / "synthesis.log")

    # Create sample crops & full frames
    for fname in ["T5_S01_R1.png", "T5_S02_R2.png", "T5_S03_R3.png"]:
        _make_crop(crops_dir / f"crop_{fname}")
        _make_crop(ws_dir / fname)

    # Mock Ollama calls: Canary -> Stage 1 (3 images) -> Stage 2 (bad self-swaps + no-op duplicates!)
    stage1_iter = iter([
        {
            "brightness": "medium", "skin_description": "natural pores", "hair_description": "defined curls",
            "eye_description": "hazel green", "lighting_description": "soft window",
            "makeup_intensity": "light_natural", "apparent_age": "late 30s", "plastic_or_waxy_skin": False,
            "parity_assessment": "EXCELLENT", "realism_assessment": "EXCELLENT", "rpg_tier": "A",
            "verdict_rationale": "Strong realism", "director_verification": "N/A", "defects": [],
            "eye_geometry": 92, "dermal_pore_acutance": 90, "lip_and_expression": 91,
            "bone_structure": 92, "hair_fidelity": 90, "skin_undertones": 93,
            "body_description": "hourglass", "clothing_description": "shirt", "pose_description": "standing",
            "hourglass_silhouette": 92,
        },
        {
            "brightness": "medium", "skin_description": "waxy smooth forehead", "hair_description": "slightly flat",
            "eye_description": "heavy smoky liner", "lighting_description": "flat flash",
            "makeup_intensity": "heavy_smoky_or_bold", "apparent_age": "mid 20s", "plastic_or_waxy_skin": True,
            "parity_assessment": "GOOD", "realism_assessment": "DRIFTING", "rpg_tier": "C",
            "verdict_rationale": "Waxy skin and heavy eyeliner", "director_verification": "N/A",
            "defects": ["waxy skin sheen", "heavy smoky eyeliner"],
            "eye_geometry": 82, "dermal_pore_acutance": 62, "lip_and_expression": 78,
            "bone_structure": 80, "hair_fidelity": 79, "skin_undertones": 74,
            "body_description": "hourglass", "clothing_description": "cardigan", "pose_description": "seated",
            "hourglass_silhouette": 88,
        },
        {
            "brightness": "medium", "skin_description": "plastic sheen", "hair_description": "mushy curls",
            "eye_description": "heavy smoky liner", "lighting_description": "harsh overhead",
            "makeup_intensity": "heavy_smoky_or_bold", "apparent_age": "early 20s", "plastic_or_waxy_skin": True,
            "parity_assessment": "DRIFTING", "realism_assessment": "FAILED", "rpg_tier": "F",
            "verdict_rationale": "Failed realism and age", "director_verification": "N/A",
            "defects": ["plastic sheen", "too young"],
            "eye_geometry": 75, "dermal_pore_acutance": 58, "lip_and_expression": 74,
            "bone_structure": 70, "hair_fidelity": 72, "skin_undertones": 71,
            "body_description": "hourglass", "clothing_description": "jacket", "pose_description": "standing",
            "hourglass_silhouette": 82,
        },
    ])

    def fake_ollama(model, prompt, schema, images=None, **kwargs):
        if "dominant_colour" in schema.get("properties", {}):
            return {"dominant_colour": "red" if "red" in prompt or len(images) == 1 else "blue"}
        if "slider_adjustments" in schema.get("properties", {}):
            # Intentionally emit self-swaps, no-op sliders, duplicate sliders, and polluted negative tags!
            return {
                "thinking_scratchpad": "testing validation",
                "director_compliance_score": 80,
                "contrastive_critique": {
                    "chosen_strengths": "set_b pores", "rejected_defects": "set_a/set_c waxy", "differential_summary": "set_b wins"
                },
                "prompt_mutations": {
                    "positive_additions": ["natural epidermal micro-pores"],
                    "negative_additions": ["soft lighting", "Avoid harsh shadows.", "waxy skin sheen", "heavy smoky eyeliner"]
                },
                "slider_adjustments": [
                    {"set": "set_b", "lora": "Realism-Kodak_Portra.safetensors", "new_strength": 0.35, "rationale": "no-op"},
                    {"set": "set_b", "lora": "Realism-Kodak_Portra.safetensors", "new_strength": 0.35, "rationale": "dup no-op"},
                    {"set": "set_b", "lora": "Body-Bust_Slider.safetensors", "new_strength": 0.28, "rationale": "protected body"},
                ],
                "lora_swaps": [
                    {"set": "set_b", "old_lora": "Realism-Kodak_Portra.safetensors", "new_lora": "Realism-Kodak_Portra.safetensors", "strength_model": 0.35, "role": "self-swap", "rationale": "self-swap"},
                ],
                "winning_set_recommendation": "set_b",
                "causal_reasoning": "test",
            }
        return next(stage1_iter)

    # Fix canary check to match red/blue sequence cleanly
    canary_calls = iter([{"dominant_colour": "red"}, {"dominant_colour": "blue"}])

    def smart_fake_ollama(model, prompt, schema, images=None, **kwargs):
        if "dominant_colour" in schema.get("properties", {}):
            return next(canary_calls)
        return fake_ollama(model, prompt, schema, images=images, **kwargs)

    monkeypatch.setattr(vs, "_ollama", smart_fake_ollama)

    tier_def = {
        "active_set": "set_b",
        "sets": {
            "set_a": {"name": "Set A", "loras": [
                {"lora": "Realism-Kodak_Portra.safetensors", "strength_model": 0.35, "strength_clip": 0.17, "enabled": True},
                {"lora": "Body-Bust_Slider.safetensors", "strength_model": 0.28, "strength_clip": 0.14, "enabled": True},
                {"lora": "Skin-AntiPlastic_Analog.safetensors", "strength_model": 0.35, "strength_clip": 0.17, "enabled": True},
            ]},
            "set_b": {"name": "Set B", "loras": [
                {"lora": "Realism-Kodak_Portra.safetensors", "strength_model": 0.35, "strength_clip": 0.17, "enabled": True},
                {"lora": "Body-Bust_Slider.safetensors", "strength_model": 0.28, "strength_clip": 0.14, "enabled": True},
                {"lora": "Skin-AntiPlastic_Analog.safetensors", "strength_model": 0.25, "strength_clip": 0.12, "enabled": True},
                {"lora": "Lighting-Afterdark_Mood.safetensors", "strength_model": 0.30, "strength_clip": 0.15, "enabled": True},
            ]},
            "set_c": {"name": "Set C (Identical to A)", "loras": [
                {"lora": "Realism-Kodak_Portra.safetensors", "strength_model": 0.35, "strength_clip": 0.17, "enabled": True},
                {"lora": "Body-Bust_Slider.safetensors", "strength_model": 0.28, "strength_clip": 0.14, "enabled": True},
                {"lora": "Skin-AntiPlastic_Analog.safetensors", "strength_model": 0.35, "strength_clip": 0.17, "enabled": True},
            ]},
        }
    }
    catalog = {
        "Realism": ["Realism-Kodak_Portra.safetensors", "Realism-Jibs_Natural.safetensors", "Realism-Zeta_Raw_Sensor.safetensors"],
        "Skin": ["Skin-AntiPlastic_Analog.safetensors", "Skin-ACS_Natural_Dermis.safetensors"],
        "Photo": ["Photo-Raw_Realism.safetensors"],
        "Lighting": ["Lighting-Afterdark_Mood.safetensors"],
        "Body": ["Body-Bust_Slider.safetensors", "Body-Age_Slider.safetensors"],
    }

    dossier = vs.run_synthesis(
        items_top=[{"slot_id": 56, "rpg_tier": "S", "set_id": "set_b", "filename": "T5_S01_R1.png", "crop_filename": "crop_T5_S01_R1.png"}],
        items_middle=[],
        items_bottom=[
            {"slot_id": 53, "rpg_tier": "C", "set_id": "set_a", "filename": "T5_S02_R2.png", "crop_filename": "crop_T5_S02_R2.png"},
            {"slot_id": 55, "rpg_tier": "F", "set_id": "set_c", "filename": "T5_S03_R3.png", "crop_filename": "crop_T5_S03_R3.png"},
        ],
        director_guidance="",
        tier_def=tier_def,
        active_tier="T5",
        leaderboard_text="set_b 4.0, set_a 1.0, set_c 0.0",
        char_sheet={},
        catalog=catalog,
        vision_model="qwen2.5vl:3b",
        text_model="hermes3:8b",
        crops_dir=crops_dir,
        vault_crops_dir=vault_dir,
        workspace_dir=ws_dir,
        mutation_mode="balanced",
    )

    assert dossier["grounding"]["grounded"] is True
    assert dossier["vision_model"] == "qwen2.5vl:3b"
    assert dossier["text_model"] == "hermes3:8b"
    assert dossier["winning_set_recommendation"] == "set_b"

    # Negative tag filter blocked "soft lighting" and "Avoid harsh shadows."
    assert dossier["prompt_mutations"]["negative_additions"] == ["waxy skin sheen", "heavy smoky eyeliner"]

    # Self-swap & no-op sliders on set_b were dropped; losing/duplicate sets (set_a & set_c) were auto-evolved!
    for sw in dossier["lora_swaps"]:
        assert sw["old_lora"] != sw["new_lora"]
    for sl in dossier["slider_adjustments"]:
        assert sl["old_strength"] != sl["new_strength"]

    evolved_sets = {x["set"] for x in dossier["lora_swaps"]} | {x["set"] for x in dossier["slider_adjustments"]}
    assert "set_a" in evolved_sets
    assert "set_c" in evolved_sets
    assert "set_b" not in evolved_sets  # Winner with 0 C/F left protected!

    # Visual observations include set attribution
    assert any("[set=set_b]" in obs for obs in dossier["visual_observations"])
    assert any("[set=set_a]" in obs for obs in dossier["visual_observations"])


def test_prunes_contradictory_slider_and_duplicate_cross_set_swaps(tmp_path, monkeypatch):
    crops_dir = tmp_path / "crops"
    ws_dir = tmp_path / "ws"
    vault_dir = tmp_path / "vault"
    crops_dir.mkdir()
    ws_dir.mkdir()
    vault_dir.mkdir()
    monkeypatch.setattr(vs, "LOG_PATH", tmp_path / "synthesis.log")

    _make_crop(crops_dir / "crop_T5_S01_R1.png")
    _make_crop(ws_dir / "T5_S01_R1.png")

    canary = iter([{"dominant_colour": "red"}, {"dominant_colour": "blue"}])

    def fake_ollama(model, prompt, schema, images=None, **kwargs):
        if "dominant_colour" in schema.get("properties", {}):
            return next(canary)
        if "slider_adjustments" in schema.get("properties", {}):
            return {
                "thinking_scratchpad": "testing cross-set dedup",
                "director_compliance_score": 85,
                "contrastive_critique": {"chosen_strengths": "b", "rejected_defects": "a/c", "differential_summary": "diff"},
                "prompt_mutations": {"positive_additions": [], "negative_additions": []},
                "slider_adjustments": [
                    {"set": "set_a", "lora": "Skin-AntiPlastic_Analog.safetensors", "new_strength": 0.40, "rationale": "boost"},
                ],
                "lora_swaps": [
                    {"set": "set_a", "old_lora": "Skin-AntiPlastic_Analog.safetensors", "new_lora": "Skin-ACS_Natural_Dermis.safetensors", "strength_model": 0.30, "role": "skin", "rationale": "swap a"},
                    {"set": "set_c", "old_lora": "Skin-AntiPlastic_Analog.safetensors", "new_lora": "Skin-ACS_Natural_Dermis.safetensors", "strength_model": 0.30, "role": "skin", "rationale": "dup swap c"},
                ],
                "winning_set_recommendation": "set_b",
                "causal_reasoning": "diff",
            }
        return {
            "brightness": "medium", "skin_description": "natural", "hair_description": "curly",
            "eye_description": "hazel", "lighting_description": "soft",
            "makeup_intensity": "light_natural", "apparent_age": "late 30s", "plastic_or_waxy_skin": False,
            "parity_assessment": "GOOD", "realism_assessment": "DRIFTING", "rpg_tier": "C",
            "verdict_rationale": "waxy", "director_verification": "N/A", "defects": ["waxy sheen"],
            "eye_geometry": 85, "dermal_pore_acutance": 70, "lip_and_expression": 85,
            "bone_structure": 85, "hair_fidelity": 85, "skin_undertones": 80,
            "body_description": "hourglass", "clothing_description": "shirt", "pose_description": "standing",
            "hourglass_silhouette": 90,
        }

    monkeypatch.setattr(vs, "_ollama", fake_ollama)

    tier_def = {
        "active_set": "set_b",
        "sets": {
            "set_a": {"name": "A", "loras": [
                {"lora": "Realism-Kodak_Portra.safetensors", "strength_model": 0.35, "strength_clip": 0.17, "enabled": True},
                {"lora": "Skin-AntiPlastic_Analog.safetensors", "strength_model": 0.35, "strength_clip": 0.17, "enabled": True},
            ]},
            "set_b": {"name": "B", "loras": [
                {"lora": "Realism-Kodak_Portra.safetensors", "strength_model": 0.35, "strength_clip": 0.17, "enabled": True},
                {"lora": "Skin-AntiPlastic_Analog.safetensors", "strength_model": 0.25, "strength_clip": 0.12, "enabled": True},
            ]},
            "set_c": {"name": "C", "loras": [
                {"lora": "Realism-Kodak_Portra.safetensors", "strength_model": 0.35, "strength_clip": 0.17, "enabled": True},
                {"lora": "Skin-AntiPlastic_Analog.safetensors", "strength_model": 0.35, "strength_clip": 0.17, "enabled": True},
            ]},
        }
    }
    catalog = {
        "Skin": ["Skin-AntiPlastic_Analog.safetensors", "Skin-ACS_Natural_Dermis.safetensors", "Skin-Pore_Texture_Photoreal.safetensors"],
        "Realism": ["Realism-Kodak_Portra.safetensors", "Realism-Jibs_Natural.safetensors"],
    }

    dossier = vs.run_synthesis(
        items_top=[],
        items_middle=[],
        items_bottom=[{"slot_id": 53, "rpg_tier": "C", "set_id": "set_a", "filename": "T5_S01_R1.png", "crop_filename": "crop_T5_S01_R1.png"}],
        director_guidance="",
        tier_def=tier_def,
        active_tier="T5",
        leaderboard_text="",
        char_sheet={},
        catalog=catalog,
        vision_model="qwen2.5vl:3b",
        text_model="hermes3:8b",
        crops_dir=crops_dir,
        vault_crops_dir=vault_dir,
        workspace_dir=ws_dir,
    )

    # Contradictory boost on Skin-AntiPlastic_Analog in set_a was pruned because set_a swapped it out!
    assert not any(sl["set"] == "set_a" and sl["lora"] == "Skin-AntiPlastic_Analog.safetensors" for sl in dossier["slider_adjustments"])
    # set_a and set_c must NOT receive the same new_lora swap
    swaps_by_set = {sw["set"]: sw["new_lora"] for sw in dossier["lora_swaps"]}
    assert swaps_by_set.get("set_a") == "Skin-ACS_Natural_Dermis.safetensors"
    assert swaps_by_set.get("set_c") != "Skin-ACS_Natural_Dermis.safetensors"
    assert "set_c" in swaps_by_set

