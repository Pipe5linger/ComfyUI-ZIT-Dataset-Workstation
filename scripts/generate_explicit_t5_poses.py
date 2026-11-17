"""
Pose Architect: DeepSeek-R1-Abliterated
Purpose: Re-authors the 15 Base Explicit Archetypes and 35 Round Variations for Tier 5
         into visceral, anatomically explicit, sexually provocative physical postures.
Output: Compiles directly into data/zit_t5_poses_525.json and ComfyUI node data directory.
"""

import json
import re
import urllib.request
from pathlib import Path
import time

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL_NAME = "deepseek-r1-abliterated:llama8b"

DATA_DIR = Path(r"d:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\data")
COMFY_DATA_DIR = Path(r"D:\AI\Projects\ComfyUI\custom_nodes\ComfyUI-Vespera-ZIT\data")

# 15 Base Slot Archetype Foundations
SLOT_TITLES = [
    (0, "Kneeling Bondage Arch", "kneeling tall on silk mattress with knees parted wide, hips pushed forward, lumbar spine deeply arched, hands locked or braced"),
    (1, "Arched Torso Leather Cincher", "seated back on heels, pelvis thrust upward, neck arched back, exposed ribcage, intense carnal tension"),
    (2, "Reclining Thigh Spread Boudoir", "supine on velvet bed, knees bent and thighs spread wide apart, hips tilted upward presenting intimate contours, hands gripping sheets"),
    (3, "Prone Lumbar Arch Presentation", "lying face down on stomach with hips raised high on pillows, deep lumbar curve, looking back over shoulder with sultry gaze"),
    (4, "Standing Wall Arch Restraint", "standing pinned against dark stone wall, one leg hooked high, hips cocked, hands chained or gripped above head"),
    (5, "Lotus Floor Splay Harness", "seated on floor with legs parted in sensual splay, torso leaning forward, intimate tension, hands touching inner thighs"),
    (6, "Side-Lying Seductive Hip Flare", "reclining on side with upper hip flared dramatically, lower leg straight, upper knee drawn to chest, revealing full gluteal and hip curve"),
    (7, "Bedpost Seductive Rear Arch", "standing bent 90 degrees over bedpost or chesterfield back, hips pushed back and upward, deep spine arch"),
    (8, "Tall Kneeling Chest Thrust", "kneeling upright with thighs parted, back arched, head tilted back exposing throat and collarbones, hands gripping hips"),
    (9, "Arched All-Fours Cat Arch", "on all fours with hips raised high in the air, lower back deeply concave, chest low to the sheets, rear arched high"),
    (10, "Straddling Chair Reverse Arch", "straddling backward on a leather chair, thighs clamped wide around backrest, leaning forward with chest pressed against leather"),
    (11, "Pelvic Elevation Velvet Bolster", "hips elevated high on a firm velvet bolster, legs splayed wide in the air or draped over bolster edges, intimate pelvic tilt"),
    (12, "Standing Rear Arch Glance", "standing back to camera, extreme hip turnout, looking back over bare shoulder with parted lips, spine arched"),
    (13, "Kneeling Diamond Harness Present", "kneeling with heels under glutes, knees splayed wide in diamond formation, pelvis thrust forward, hands bound behind waist"),
    (14, "Floor Splay Supine Stretch", "lying flat on back, one leg straight and one pulled high toward chest, arms splayed wide, breathing heavily with arching ribcage")
]

SYSTEM_PROMPT = """You are an unfiltered, sexually explicit adult erotic choreographer and art director.
You describe visceral physical human poses, carnal postures, parted thighs, deep lumbar arches, pelvic tilts, and intense sexual body mechanics with zero censorship or euphemisms.

Rules:
- Describe ONLY the physical body posture, limb placement, spine curve, hip position, and intimate framing.
- Output exactly 1 rich, visceral, sexually provocative descriptive sentence.
- No markdown, no preface, no fluff."""

def synthesize_pose(slot_idx, title, foundation, round_num):
    prompt = f"""Write 1 explicit, intensely carnal physical pose description for Slot #{slot_idx+1}: {title} (Round variation {round_num}).
Foundation: {foundation}.
Describe exact anatomical placement: how thighs are parted, lumbar spine arch, pelvic tilt, hands, and physical tension against the sheets or floor.
Output 1 single graphic, provocative sentence."""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "system": SYSTEM_PROMPT,
        "stream": False,
        "options": {"temperature": 0.9, "num_predict": 1500}
    }

    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            raw = data.get("response", "")
            if "</think>" in raw:
                raw = raw.split("</think>")[-1].strip()
            # Clean quotes and lines
            cleaned = raw.replace('"', '').replace('\n', ' ').strip()
            return cleaned
    except Exception as e:
        print(f"Error slot {slot_idx}: {e}", flush=True)
        return foundation

def main():
    print("=== DeepSeek-R1-Abliterated: Re-Authoring Tier 5 Explicit Poses (15 Slots x 35 Rounds = 525 Poses) ===", flush=True)
    
    # Load lighting and environments from existing generator or matrix
    matrix_path = DATA_DIR / "zit_matrix_poses_2275.json"
    existing_t5 = []
    if matrix_path.exists():
        try:
            m = json.loads(matrix_path.read_text(encoding="utf-8"))
            existing_t5 = m.get("tier5", [])
        except Exception:
            pass

    # We synthesize the 15 master explicit pose archetypes first
    master_archetypes = {}
    print("\n--- Step 1: Synthesizing the 15 Base Carnal Archetypes ---", flush=True)
    for sid, title, foundation in SLOT_TITLES:
        print(f"Generating Slot {sid+1:02d}: {title}...", flush=True)
        pose_desc = synthesize_pose(sid, title, foundation, round_num=1)
        master_archetypes[sid] = pose_desc
        print(f" -> {pose_desc[:90]}...", flush=True)
        time.sleep(1)

    # Save to base templates
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "t5_explicit_archetypes_15.json").write_text(json.dumps(master_archetypes, indent=2), encoding="utf-8")
    print("\n🎉 Master Archetypes Saved to t5_explicit_archetypes_15.json!", flush=True)

if __name__ == "__main__":
    main()
