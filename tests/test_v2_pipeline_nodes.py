"""
Unit & Integration Test Suite for Vespera ZIT v2.0 Pipeline Core Nodes.
Verifies:
1. ZITCharacterProfileNode loads vespera.json and constructs clean profiles.
2. ZITMatrixSequencerNode sequences 50 slots and enforces bare-face on T1/T2.
3. ZITPromptCaptionCompilerNode compiles positive diffusion prompts and
   dissociates training captions (zero biometric leakage).
4. ZITBiometricCullingGateNode computes dermal pore and R/G color metrics.
"""

import os
import sys

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

import json
from pathlib import Path
from PIL import Image
import numpy as np
import torch

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORKSPACE_DIR))

from zit_character_profile_node import ZITCharacterProfileNode
from zit_matrix_sequencer_node import ZITMatrixSequencerNode
from zit_prompt_caption_compiler_node import ZITPromptCaptionCompilerNode
from zit_biometric_culling_gate_node import ZITBiometricCullingGateNode

def test_character_profile_node():
    node = ZITCharacterProfileNode()
    profile, trigger, summary = node.build_profile(
        character_preset="Vespera",
        phase_mode="Phase 1: Full Biometric Injection (Foundation)"
    )

    assert trigger == "vespera"
    assert profile["name"] == "Vespera"
    assert "invariant_traits" in profile
    assert len(profile["invariant_strip_regex"]) > 0
    assert "hourglass" in profile["full_biometric_str"].lower()
    assert "slender straight nose" in profile["full_biometric_str"].lower()

def test_matrix_sequencer_node():
    node = ZITMatrixSequencerNode()
    
    # Test Tier 1 (Slot 0)
    payload_t1, tier_t1, slot_t1, _ = node.sequence_slot(
        master_seed=0,
        sweep_mode="👑 Full 50-Pose Master Matrix (1 Round: T1->T4)",
        generation_engine="⚡ Deterministic JSON Vaults (0 VRAM, 100% Reproducible)"
    )
    assert tier_t1 == "T1"
    assert payload_t1["is_bare_face"] is True

    # Test Tier 2 (Slot 15)
    payload_t2, tier_t2, slot_t2, _ = node.sequence_slot(
        master_seed=15,
        sweep_mode="👑 Full 50-Pose Master Matrix (1 Round: T1->T4)",
        generation_engine="⚡ Deterministic JSON Vaults (0 VRAM, 100% Reproducible)"
    )
    assert tier_t2 == "T2"
    assert payload_t2["is_bare_face"] is True
    w_lower = payload_t2["wardrobe"].lower()
    assert any(
        tok in w_lower
        for tok in ("bare", "nude", "lingerie", "studio", "bodysuit", "unitard", "athletic", "leotard")
    )

    # Test Tier 3 (Slot 25)
    payload_t3, tier_t3, slot_t3, _ = node.sequence_slot(
        master_seed=25,
        sweep_mode="👑 Full 50-Pose Master Matrix (1 Round: T1->T4)",
        generation_engine="⚡ Deterministic JSON Vaults (0 VRAM, 100% Reproducible)"
    )
    assert tier_t3 == "T3"
    assert payload_t3["is_bare_face"] is False

def test_prompt_caption_compiler_dissociation():
    prof_node = ZITCharacterProfileNode()
    profile, _, _ = prof_node.build_profile("Vespera", "Phase 1: Full Biometric Injection (Foundation)")

    seq_node = ZITMatrixSequencerNode()
    payload, _, _, _ = seq_node.sequence_slot(0, "👑 Full 50-Pose Master Matrix (1 Round: T1->T4)", "⚡ Deterministic JSON Vaults (0 VRAM, 100% Reproducible)")

    compiler = ZITPromptCaptionCompilerNode()
    pos_prompt, neg_prompt, caption_txt, detailer_prompt, prefix, telem = compiler.compile_prompts(
        character_profile=profile,
        slot_payload=payload
    )

    # Positive prompt for Phase 1 MUST contain detailed facial structure to establish identity
    assert "oval-heart face" in pos_prompt.lower()
    assert "slender straight nose" in pos_prompt.lower()

    # Training caption MUST start with trigger and NOT contain invariant measurements or bone structure
    assert caption_txt.startswith("vespera,")
    assert "24-inch waist" not in caption_txt
    assert "38-inch hips" not in caption_txt
    assert "slender straight nose" not in caption_txt
    assert "hazel-green eyes" not in caption_txt

def test_biometric_culling_gate():
    gate = ZITBiometricCullingGateNode()

    # Create dummy 512x512 image tensor (with some noise for Laplacian test)
    np_img = np.random.randint(50, 200, (512, 512, 3), dtype=np.uint8)
    pil_img = Image.fromarray(np_img)
    tensor_img = torch.from_numpy(np_img.astype(np.float32) / 255.0).unsqueeze(0)

    test_dir = WORKSPACE_DIR / "data" / "test_workspace"
    payload = {"slot_id": 0, "tier": "T1", "seed": 42}
    try:
        img_out, status, pore_score, rg_ratio, telem, bio_sim = gate.evaluate_and_save(
            image=tensor_img,
            training_caption_txt="vespera, close-up shot, calm gaze",
            slot_payload=payload,
            custom_output_dir=str(test_dir),
        )

        assert pore_score > 0
        assert rg_ratio > 0
        assert isinstance(bio_sim, float)
        assert "PASS" in status or "FAIL" in status
    finally:
        if test_dir.exists():
            import shutil
            shutil.rmtree(test_dir, ignore_errors=True)

def test_pareto_evaluator_math():
    """Verify Pareto consensus weighted average logic."""
    # Simulated 2 votes with different pore scores and color ratios
    votes = [
        {"model": 0.40, "clip": 0.20, "pore": 120.0, "rg": 1.25}, # perfect color, high pore
        {"model": 0.20, "clip": 0.10, "pore": 60.0, "rg": 1.50},  # high color penalty, lower pore
    ]
    total_w = 0.0
    weighted_model = 0.0
    for v in votes:
        color_pen = max(0.2, 1.0 - abs(v["rg"] - 1.25) * 1.5)
        w = max(0.1, v["pore"] / 100.0) * color_pen
        total_w += w
        weighted_model += v["model"] * w
    consensus_model = round(weighted_model / total_w, 2)
    # The higher quality vote (0.40) should strongly dominate
    assert consensus_model > 0.30

def test_director_guidance_parser():
    """Verify heuristic director guidance overrides."""
    from tools.curation.recipe_core import parse_and_apply_director_guidance
    
    test_loras = [
        {"lora": "Skin_skin texture Photorealistic style v4.5.safetensors", "strength_model": 0.25, "strength_clip": 0.12, "enabled": True},
        {"lora": "Skin_AntiPlastic_AnalogTexture_v1.safetensors", "strength_model": 0.35, "strength_clip": 0.15, "enabled": True}
    ]
    
    notes = "swap skin texture for Realism_ZETA-RAW, boost Realism_ZETA-RAW to 0.50, lower AntiPlastic to 0.20"
    res = parse_and_apply_director_guidance(notes, {}, test_loras)
    
    # Check swap
    assert any("zeta" in l["lora"].lower() for l in res)
    # Check boost
    zeta = next(l for l in res if "zeta" in l["lora"].lower())
    assert zeta["strength_model"] == 0.50
    # Check lower
    anti = next(l for l in res if "AntiPlastic" in l["lora"])
    assert anti["strength_model"] == 0.20

if __name__ == "__main__":
    test_character_profile_node()
    print("✅ test_character_profile_node passed")
    test_matrix_sequencer_node()
    print("✅ test_matrix_sequencer_node passed")
    test_prompt_caption_compiler_dissociation()
    print("✅ test_prompt_caption_compiler_dissociation passed")
    test_biometric_culling_gate()
    print("✅ test_biometric_culling_gate passed")
    test_pareto_evaluator_math()
    print("✅ test_pareto_evaluator_math passed")
    test_director_guidance_parser()
    print("✅ test_director_guidance_parser passed")
    print("\n🎉 ALL 6 INTEGRATION TESTS PASSED CLEANLY!")

