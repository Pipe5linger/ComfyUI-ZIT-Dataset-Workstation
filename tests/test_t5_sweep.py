import sys, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "curation"))
sys.path.insert(0, str(ROOT / "tools" / "curation" / "archive"))
from zit_matrix_sequencer_node import ZITMatrixSequencerNode as Seq
import curation_studio_webui as web

ENG = Seq.GENERATION_ENGINES[0]
T5, FULL = Seq.T5_SWEEP_MODE, Seq.FULL65_SWEEP_MODE
LEGACY = [m for m in Seq.SWEEP_MODES if "50-Pose" in m][0]
SINGLE = [m for m in Seq.SWEEP_MODES if "Single Slot" in m][0]

def seq(seed, mode, slot=0):
    return Seq().sequence_slot(seed, mode, ENG, direct_slot_index=slot)

def test_modes_registered_and_legacy_kept():
    assert T5 in Seq.SWEEP_MODES and FULL in Seq.SWEEP_MODES and LEGACY

def test_t5_sweep_covers_all_150_poses():
    idx = set()
    for s in range(150):
        payload, tier, slot, _ = seq(s, T5)
        assert tier == "T5" and 50 <= slot <= 64
        assert payload["is_bare_face"] is False and payload["wardrobe"] and payload["scene"]
        idx.add(payload["pose_index"])
    assert idx == set(range(150))

def test_full65_covers_every_slot_and_tier_sizes():
    sizes = {}
    for s in range(65):
        _, tier, slot, _ = seq(s, FULL)
        assert slot == s
        sizes[tier] = sizes.get(tier, 0) + 1
    assert sizes == {"T1": 15, "T2": 10, "T3": 15, "T4": 10, "T5": 15}

def test_full65_rotates_archetype_each_round():
    a = seq(50, FULL)[0]["pose_index"]
    b = seq(50 + 65, FULL)[0]["pose_index"]
    assert b == (a + 15) % 150

def test_legacy_50_mode_never_emits_t5():
    assert all(seq(s, LEGACY)[1] != "T5" for s in range(120))

def test_single_slot_can_target_t5():
    _, tier, slot, _ = seq(7, SINGLE, slot=57)
    assert tier == "T5" and slot == 57

def test_norm_tier():
    for raw, want in [("T5", "T5"), ("T5_03_R1_x", "T5"), ("Tier 3: Couture", "T3"), ("T1", "T1"), ("4", "T4"), ("", "T1")]:
        assert web.norm_tier(raw) == want

def test_webui_blueprints_and_sweep_modes_match_node():
    assert web.TIER_SLOT_BLUEPRINTS["T5"]["slots"] == list(range(50, 65))
    assert web.TIER_SWEEP_MODES["T5"] == Seq.T5_SWEEP_MODE
    for mode in web.TIER_SWEEP_MODES.values():
        assert mode in Seq.SWEEP_MODES

def test_recipes_have_t5():
    for f in ("tier_lora_recipes_phase1.json", "tier_lora_recipes_phase1_template.json"):
        d = json.loads((ROOT / "data" / f).read_text(encoding="utf-8"))
        assert "T5" in d["tiers"] and d["tiers"]["T5"]["sets"]

