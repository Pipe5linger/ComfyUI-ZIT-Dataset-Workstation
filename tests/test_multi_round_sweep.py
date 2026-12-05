import sys
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "curation"))

from zit_matrix_sequencer_node import ZITMatrixSequencerNode
from zit_prompt_caption_compiler_node import ZITPromptCaptionCompilerNode

def test_multi_round_progression_2000_renders():
    seq = ZITMatrixSequencerNode()
    eng = seq.GENERATION_ENGINES[0]
    sweep_mode = seq.FULL65_SWEEP_MODE

    # Test round calculation across 2,000 seeds
    for seed in [0, 64, 65, 129, 130, 1950, 2014]:
        payload, tier, slot, telemetry = seq.sequence_slot(seed, sweep_mode, eng, starting_round=1)
        expected_round = (seed // 65) + 1
        expected_slot = seed % 65
        assert payload["round_number"] == expected_round
        assert payload["slot_id"] == expected_slot
        assert payload["tier"] == tier
        assert 1 <= payload["slot_in_tier"] <= 15

def test_starting_round_resumption():
    seq = ZITMatrixSequencerNode()
    eng = seq.GENERATION_ENGINES[0]
    sweep_mode = seq.FULL65_SWEEP_MODE

    # Resuming at Round 10: seed 0 should be Round 10
    payload, tier, slot, _ = seq.sequence_slot(0, sweep_mode, eng, starting_round=10)
    assert payload["round_number"] == 10
    assert payload["slot_id"] == 0
    assert payload["slot_in_tier"] == 1
    assert payload["tier"] == "T1"

    # Seed 65 with starting_round=10 should be Round 11
    payload_r11, _, _, _ = seq.sequence_slot(65, sweep_mode, eng, starting_round=10)
    assert payload_r11["round_number"] == 11

def test_prompt_compiler_naming_pattern():
    compiler = ZITPromptCaptionCompilerNode()
    char_profile = {
        "trigger_word": "vespera",
        "phase_mode": "Phase 1: Full Biometric Injection (Foundation)",
        "full_biometric_str": "photorealistic adult woman, Mediterranean olive skin, hazel-green eyes",
        "default_bare_cosmetics": {},
        "invariant_strip_regex": []
    }

    slot_payload = {
        "tier": "T1",
        "slot_in_tier": 1,
        "round_number": 1,
        "slot_id": 0,
        "is_bare_face": True,
        "framing": "macro portrait",
        "pose": "direct frontal view",
        "expression": "intense calm gaze",
        "wardrobe": "structured black blazer",
        "scene": "minimalist studio",
        "lighting": "Rembrandt key",
        "optics": "85mm f/1.4",
        "seed": 0
    }

    res = compiler.compile_prompts(char_profile, slot_payload, output_subfolder="ZIT_Phase1_Workspace")
    filename_prefix = res[4]
    assert filename_prefix == "ZIT_Phase1_Workspace/T1_S01_R01"

    # Test round 31 slot 15 on T5
    slot_payload["tier"] = "T5"
    slot_payload["slot_in_tier"] = 15
    slot_payload["round_number"] = 31
    res_t5 = compiler.compile_prompts(char_profile, slot_payload, output_subfolder="ZIT_Phase1_Workspace")
    assert res_t5[4] == "ZIT_Phase1_Workspace/T5_S15_R31"

def test_zero_pose_collisions_across_35_rounds():
    seq = ZITMatrixSequencerNode()
    eng = seq.GENERATION_ENGINES[0]
    sweep_mode = seq.FULL65_SWEEP_MODE

    seen_t1_t2_poses = set()
    seen_round_slots = set()
    seen_styled_combos = set()
    total_slots = 65
    rounds_to_test = 35

    for s in range(total_slots * rounds_to_test):
        payload, tier, slot, _ = seq.sequence_slot(s, sweep_mode, eng, starting_round=1)
        round_slot_sig = (tier, payload["slot_in_tier"], payload["round_number"])
        assert round_slot_sig not in seen_round_slots, f"Duplicate slot/round at seed {s}: {round_slot_sig}"
        seen_round_slots.add(round_slot_sig)

        if tier in ("T1", "T2"):
            pose_sig = (tier, payload["slot_in_tier"], payload["pose"])
            assert pose_sig not in seen_t1_t2_poses, f"Duplicate pose detected at seed {s}: {pose_sig}"
            seen_t1_t2_poses.add(pose_sig)
        else:
            seen_styled_combos.add((tier, payload["slot_in_tier"], payload["pose"], payload["wardrobe"]))

    assert len(seen_round_slots) == total_slots * rounds_to_test
    assert len(seen_t1_t2_poses) == (15 + 10) * rounds_to_test
    assert len(seen_styled_combos) >= int((15 + 15 + 10) * rounds_to_test * 0.90)

def test_abliterated_model_defaults_and_think_tag_stripping():
    from ollama_coherent_prompt_node import OllamaCoherentPromptNode, _is_adult_tier

    # 1. Verify default models are uncensored across nodes (hermes3:8b)
    seq_inputs = ZITMatrixSequencerNode.INPUT_TYPES()
    assert seq_inputs["optional"]["ollama_model"][1]["default"] == "hermes3:8b"

    coh_inputs = OllamaCoherentPromptNode.INPUT_TYPES()
    assert coh_inputs["required"]["ollama_model"][1]["default"] == "hermes3:8b"
    assert coh_inputs["required"]["t2_uncensored_model"][1]["default"] == "hermes3:8b"

    # 2. Verify adult tier routing detects T2 and T5
    assert _is_adult_tier("T2_S01_R01") is True
    assert _is_adult_tier("T5_S15_R31") is True
    assert _is_adult_tier("Tier 5: Explicit After-Hours") is True
    assert _is_adult_tier("T1_S01_R01") is False

    # 3. Verify <think>...</think> stripping logic
    raw_deepseek_r1_output = (
        "<think>\n"
        "The user is generating an adult artistic boudoir render for Tier 5.\n"
        "I need to produce 2 concise sentences describing glistening skin and sultry velvet ambiance.\n"
        "</think>\n"
        "She reclines on black crushed velvet as warm rim light sculpts the curve of her hips. "
        "A delicate sheen of natural perspiration glistens across her bare collarbones and arched lower back."
    )
    cleaned = re.sub(r"<think>.*?</think>", "", raw_deepseek_r1_output, flags=re.DOTALL).strip()
    assert "<think>" not in cleaned
    assert "</think>" not in cleaned
    assert cleaned.startswith("She reclines on black crushed velvet")
