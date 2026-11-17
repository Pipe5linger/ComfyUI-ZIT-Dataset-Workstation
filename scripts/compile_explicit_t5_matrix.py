"""
Matrix Compiler: Tier 5 Explicit Poses
Purpose: Compiles the 15 DeepSeek-authored explicit archetypes and round variations
         into the master matrix (525 Tier 5 poses), linking with the 318 Illicit Wardrobe Ensembles.
"""

import json
from pathlib import Path

BASE_DIR = Path(r"d:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation")
COMFY_NODE_DATA = Path(r"D:\AI\Projects\ComfyUI\custom_nodes\ComfyUI-Vespera-ZIT\data")

ARCHETYPES_PATH = BASE_DIR / "data" / "t5_explicit_archetypes_15.json"
WARDROBE_PATH = BASE_DIR / "data" / "t5_wardrobe_vault_500.json"
MATRIX_PATH = BASE_DIR / "data" / "zit_matrix_poses_2275.json"

NUM_ROUNDS = 35

T5_SLOT_NAMES = [
    "Kneeling Bondage Arch",
    "Arched Torso Leather Cincher",
    "Reclining Thigh Spread Boudoir",
    "Prone Lumbar Arch Presentation",
    "Standing Wall Arch Restraint",
    "Lotus Floor Splay Harness",
    "Side-Lying Seductive Hip Flare",
    "Bedpost Seductive Rear Arch",
    "Tall Kneeling Chest Thrust",
    "Arched All-Fours Cat Arch",
    "Straddling Chair Reverse Arch",
    "Pelvic Elevation Velvet Bolster",
    "Standing Rear Arch Glance",
    "Kneeling Diamond Harness Present",
    "Floor Splay Supine Stretch"
]

T5_ENVS = [
    "inside private candlelit Parisian loft with exposed stone walls and deep chiaroscuro shadows",
    "inside minimalist luxury penthouse master suite with floor-to-ceiling glass overlooking twilight city lights",
    "inside secluded French countryside chateau bedroom with antique mahogany canopy bed and silk sheets",
    "inside contemporary brutalist concrete villa with low platform bed and crackling granite fireplace",
    "inside private mirrored boudoir salon with velvet floor pillows and deep crimson velvet drapery",
    "inside sunlit Mediterranean villa bedroom with white stucco walls, terracotta tiles, and billowing sheers",
    "inside moody vintage Parisian atelier with antique chaise lounge, ornate gilded mirrors, and soft amber lamps",
    "inside industrial loft with polished dark concrete floors, leather chesterfield sofa, and tall steel-framed windows",
    "inside private luxury spa sanctuary with dark slate walls, steaming cedar soaking tub, and candlelit alcoves",
    "inside opulent baroque suite with polished parquet de Versailles, gold leaf moldings, and dark damask walls"
]

LIGHTING_RIGS = [
    ("Helmut Newton (Hasselblad 80mm B&W High-Fashion)", "hard directional direct flash with crisp defined drop shadows, high-contrast specular sheen on skin and leather, theatrical rim lighting"),
    ("Stanley Kubrick (Zeiss 50mm f/0.7 Candlelit)", "illuminated purely by natural beeswax candlelight, multi-tiered candelabras casting soft golden glow with authentic amber falloff"),
    ("Guy Bourdin (Kodachrome 64 Saturated Editorial)", "hyper-saturated Kodachrome color palette, bold pop-art shadows, razor-sharp edge contrast, vivid primary accents"),
    ("Peter Lindbergh (Raw Dermis Leica M6 Monolith)", "unfiltered daylight pouring through tall industrial windows, soft diffused silver wrap, authentic raw dermal acutance"),
    ("Paolo Roversi (Deardorff 8x10 Ethereal Polaroid)", "soft-focus dreamlike pictorialism, long exposure light painting, glowing highlights with gentle halation"),
    ("David Fincher (RED Monstro 8K Low-Key Tungsten)", "meticulously controlled deep amber low-key cinematic lighting, rich shadow rolloff, desaturated cool tones"),
    ("Vogue Paris Studio (Profoto Giant Parabolic 240)", "massive 8-foot parabolic key light directly on axis, sculpted micro-shadows under cheekbones, crisp textile sheen"),
    ("Wong Kar-wai (Step-Printed Neon Chiaroscuro)", "rich emerald green and ruby red neon spill, atmospheric haze, moody step-printed film aesthetic"),
    ("Ellen von Unwerth (Grainy 35mm Erotic Verite)", "playful candid high-energy direct ring flash, authentic grainy Tri-X 400 push-processed black and white"),
    ("Greg Gorman (Sculpted Chiaroscuro Hard Key)", "dramatic razor-sharp grid spot key light carving deep muscular shadows, intense specular reflections on taut curves")
]

def main():
    print("=== Compiling Explicit Matrix for Tier 5 (525 Unique Poses) ===")
    archetypes = json.load(open(ARCHETYPES_PATH, encoding="utf-8"))
    wardrobe_vault = json.load(open(WARDROBE_PATH, encoding="utf-8"))
    ensembles = wardrobe_vault.get("ensembles", [])

    print(f"Loaded {len(archetypes)} explicit archetypes and {len(ensembles)} illicit ensembles.")

    t5_poses = []
    idx = 0
    for r in range(NUM_ROUNDS):
        for s in range(15):
            base_name = T5_SLOT_NAMES[s]
            base_pose = archetypes.get(str(s), f"explicit sensual pose for {base_name}")
            
            # Rotate ensembles, lighting, optics, envs
            attire = ensembles[(r * 15 + s) % len(ensembles)]
            env = T5_ENVS[(r * 2 + s) % len(T5_ENVS)]
            rig_name, light_desc = LIGHTING_RIGS[(r * 6 + s) % len(LIGHTING_RIGS)]

            item = {
                "pose_index": idx,
                "archetype_block": r,
                "round_number": r + 1,
                "slot_in_block": s,
                "slot_in_tier": s + 1,
                "global_slot_id": 50 + s,
                "tier": "T5",
                "name": f"T5_S{s+1:02d}_R{r+1:02d} ({base_name})",
                "framing": "medium" if s in [0, 1, 8, 10, 13] else "full-body",
                "pose": f"Uninhibited explicit adult shot capturing raw carnal anatomy and provocative framing. {base_pose}",
                "expression": "raw, uninhibited expression of defiant pleasure with parted soft lips and intense focused gaze, clean untreated eyelids",
                "attire": attire,
                "env": env,
                "physics": "realskin, natural neutral-olive Mediterranean skin with authentic biological micro-pores, natural epidermal texture, soft subcutaneous dermal warmth, and tactile material tension",
                "rig": rig_name,
                "lighting": light_desc,
                "optics": f"high-end erotic editorial photography in the iconic style of {rig_name}"
            }
            t5_poses.append(item)
            idx += 1

    print(f"Generated {len(t5_poses)} fully unified Tier 5 poses.")

    # 1. Save zit_t5_poses_525.json
    out_t5 = BASE_DIR / "data" / "zit_t5_poses_525.json"
    out_t5.write_text(json.dumps(t5_poses, indent=2), encoding="utf-8")
    (COMFY_NODE_DATA / "zit_t5_poses_525.json").write_text(json.dumps(t5_poses, indent=2), encoding="utf-8")

    # 2. Update zit_matrix_poses_2275.json
    if MATRIX_PATH.exists():
        matrix = json.load(open(MATRIX_PATH, encoding="utf-8"))
        matrix["tier5"] = t5_poses
        MATRIX_PATH.write_text(json.dumps(matrix, indent=2), encoding="utf-8")
        (COMFY_NODE_DATA / "zit_matrix_poses_2275.json").write_text(json.dumps(matrix, indent=2), encoding="utf-8")
        print("Updated master 2,275 matrix in both workstation and ComfyUI node data!")

    # 3. Update legacy zit_50_pose_slots.json so preview UI reflects it immediately
    slots_path = BASE_DIR / "data" / "zit_50_pose_slots.json"
    if slots_path.exists():
        slots_data = json.load(open(slots_path, encoding="utf-8"))
        slots_data["tier5"] = t5_poses[:15]
        slots_path.write_text(json.dumps(slots_data, indent=2), encoding="utf-8")
        (COMFY_NODE_DATA / "zit_50_pose_slots.json").write_text(json.dumps(slots_data, indent=2), encoding="utf-8")
        print("Updated zit_50_pose_slots.json!")

    print("\n🎉 ALL TIERS & COMPILED VAULTS LOCKED AND LOADED!")

if __name__ == "__main__":
    main()
