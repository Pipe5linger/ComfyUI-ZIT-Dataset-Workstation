"""
Unit & Integration Tests for Optional Adult Content Pack (`zit_content_packs`).
Verifies SFW-by-default core behavior and drop-in Adult Pack activation without
breaking ComfyUI node schemas or saved workflows.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import zit_content_packs as cp  # noqa: E402
import zit_data  # noqa: E402
from zit_matrix_sequencer_node import ZITMatrixSequencerNode  # noqa: E402
from zit_nodes import ZITDynamicWardrobeEngine, ZITMasterPromptWorkstation  # noqa: E402

EXPLICIT_PAT = re.compile(
    r"\b(nude|naked|bondage|spreader|nipple|cupless|fetish|slutty|thong|erotic|crotch|genital|sexually|boudoir|lingerie|bralette|panties|topless)\b",
    re.IGNORECASE,
)


def test_sfw_default_mode(monkeypatch):
    monkeypatch.setenv("ZIT_ENABLE_ADULT_PACK", "0")
    cp.reload_pack_cache()
    zit_data.refresh_adult_content()

    assert cp.is_adult_pack_enabled() is False
    assert zit_data.POSES_POOL_NSFW == []
    assert zit_data.EXPRESSIONS_POOL_NSFW == []
    assert zit_data.PHYSICS_POOL_NSFW == []
    assert zit_data.LORA_TIER5_EXPLICIT == []
    assert "nudity" not in zit_data.WARDROBE_DATA
    assert "lingerie" not in zit_data.WARDROBE_DATA

    defaults = ZITMasterPromptWorkstation.INPUT_TYPES()["required"]
    assert defaults["rating_mode"][1]["default"] == "🍷 SFW Editorial & Haute Couture"
    assert "Glamorous" in defaults["wardrobe_level"][1]["default"]

    # Selecting an NSFW tier while disabled must fall back cleanly with zero KeyError
    wardrobe_node = ZITDynamicWardrobeEngine()
    clothing, _, tier = wardrobe_node.generate_wardrobe(
        wardrobe_level="🔞 Full Nudity (Anatomical Precision, Bare Realskin)",
        fabric_physics_detail="Natural Ambient Lighting & Raytracing",
        include_accessories_footwear=True,
        seed=42,
    )
    assert clothing
    assert tier == "GLAMOROUS"

    ws = ZITMasterPromptWorkstation()
    ws_out = ws.synthesize_master_prompt(
        rating_mode="🔥 NSFW Explicit & Boudoir",
        cohesion_equalizer="🧠 Smart Context Equalizer (Matched Venue, Attire & Poses)",
        character_anchor="👑 Vespera (Photographic Baseline)",
        hair_state_mode="🎲 Dynamic Stochastic Hair (Bedhead, Wet, Tousled, Styled)",
        wardrobe_level="🔞 Full Nudity (Anatomical Precision, Bare Realskin)",
        pose_action_mode="🎲 Dynamic Random Pose",
        material_skin_physics="🎲 Dynamic / Matched Physics",
        scene_environment="🎲 Dynamic Cinematics Matrix",
        director_camera_rig="Roger Deakins (Arri LF 32mm Tungsten)",
        prompt_engine_format="🎬 Natural Cinematic Prose (Flux / ZIT)",
        chaos_entropy=50,
        seed=7,
        inline_custom_subject="",
        auto_save_caption=False,
        caption_subfolder="dataset_captions",
        image_subfolder="dataset_images",
        upscale_subfolder="dataset_upscaled",
        mask_subfolder="dataset_masks",
    )
    assert ws_out[2]
    assert not EXPLICIT_PAT.search(ws_out[2])

    # Sequencer slots T1..T5 remain clean SFW when adult pack is off
    seq = ZITMatrixSequencerNode()
    eng = seq.GENERATION_ENGINES[0]
    for slot in (0, 15, 25, 40, 50):
        payload, _, _, _ = seq.sequence_slot(
            master_seed=0,
            sweep_mode="🎲 Single Slot Direct Index",
            generation_engine=eng,
            direct_slot_index=slot,
        )
        combined = f"{payload.get('pose', '')} {payload.get('wardrobe', '')} {payload.get('scene', '')}"
        assert not EXPLICIT_PAT.search(combined), f"Explicit token leaked in SFW slot {slot}: {combined}"


def test_adult_pack_enabled_mode(monkeypatch):
    monkeypatch.setenv("ZIT_ENABLE_ADULT_PACK", "1")
    cp.reload_pack_cache()
    zit_data.refresh_adult_content()

    assert cp.is_adult_pack_enabled() is True
    assert len(zit_data.POSES_POOL_NSFW) > 0
    assert len(zit_data.EXPRESSIONS_POOL_NSFW) > 0
    assert len(zit_data.PHYSICS_POOL_NSFW) > 0
    assert "nudity" in zit_data.WARDROBE_DATA
    assert "lingerie" in zit_data.WARDROBE_DATA
    assert len(zit_data.LORA_TIER5_EXPLICIT) > 0

    seq = ZITMatrixSequencerNode()
    payload, tier, _, _ = seq.sequence_slot(
        master_seed=0,
        sweep_mode="🎲 Single Slot Direct Index",
        generation_engine=seq.GENERATION_ENGINES[0],
        direct_slot_index=15,
    )
    assert tier == "T2"
    assert "nude" in payload["wardrobe"].lower() or "bare" in payload["wardrobe"].lower()
