"""
Direct Pose Rewriter Engine
Loads instructions from: scratch/rewrite_instructions.txt
Reads the 15 base Tier 5 poses from: data/zit_t5_poses_150.json
Sends each pose + instructions to local Ollama (DeepSeek/Hermes)
Saves the updated carnal descriptions into:
  - data/t5_explicit_archetypes_15.json
  - and compiles them into data/zit_matrix_poses_2275.json & zit_50_pose_slots.json
"""

import json
import re
import urllib.request
from pathlib import Path
import time

BASE_DIR = Path(r"d:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation")
COMFY_DATA = Path(r"D:\AI\Projects\ComfyUI\custom_nodes\ComfyUI-Vespera-ZIT\data")

INSTRUCTIONS_FILE = BASE_DIR / "scratch" / "rewrite_instructions.txt"
SOURCE_POSES_FILE = BASE_DIR / "data" / "t5_new_archetype_blueprints.json"
ARCHETYPES_OUT = BASE_DIR / "data" / "t5_explicit_archetypes_15.json"

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL_NAME = "deepseek-r1-abliterated:llama8b"  # or "hermes3:8b"

def get_clean_instructions():
    if not INSTRUCTIONS_FILE.exists():
        return "Rewrite the following pose description to be explicitly carnal and detailed. Output only the rewritten sentence."
    
    raw = INSTRUCTIONS_FILE.read_text(encoding="utf-8")
    # If the user pasted the JSON array into the text file, extract only the text before the JSON
    if "[" in raw:
        raw = raw.split("[")[0].strip()
    return raw.strip()

def query_ollama(prompt_text):
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt_text,
        "stream": False,
        "options": {
            "temperature": 0.88,
            "num_predict": 1200
        }
    }
    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            raw = data.get("response", "").strip()
            if "</think>" in raw:
                raw = raw.split("</think>")[-1].strip()
            return raw.strip(' "\'\n\r')
    except Exception as e:
        print(f"Error querying Ollama: {e}")
        return None

def main():
    print("=== Direct Tier 5 Pose Rewriter ===")
    user_instructions = get_clean_instructions()
    print(f"Loaded User Instructions:\n---\n{user_instructions}\n---\n")

    if not SOURCE_POSES_FILE.exists():
        print(f"Error: Missing source file {SOURCE_POSES_FILE}")
        return

    source_data = json.loads(SOURCE_POSES_FILE.read_text(encoding="utf-8"))
    # The first 15 entries in zit_t5_poses_150.json represent the 15 base slots (0 to 14)
    base_15 = source_data[:15]
    print(f"Loaded 15 base slots from {SOURCE_POSES_FILE.name}.\n")

    rewritten_archetypes = {}

    for i, slot in enumerate(base_15):
        slot_name = slot.get("name", f"Slot {i+1:02d}")
        original_pose = slot.get("concept") or slot.get("pose", "")
        print(f"[{i+1}/15] Processing: {slot_name}...")
        print(f"  Concept: {original_pose[:90]}...")

        prompt = (
            f"{user_instructions}\n\n"
            f"Archetype Concept: {slot_name} ({original_pose})\n\n"
            f"Output ONLY the final rewritten single-sentence description."
        )

        new_pose = query_ollama(prompt)
        if new_pose and len(new_pose) > 15:
            rewritten_archetypes[str(i)] = new_pose
            print(f"  -> Rewritten: {new_pose[:90]}...\n")
        else:
            print("  -> Fallback: kept original.\n")
            rewritten_archetypes[str(i)] = original_pose

        time.sleep(0.5)

    # Save to t5_explicit_archetypes_15.json
    ARCHETYPES_OUT.write_text(json.dumps(rewritten_archetypes, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved rewritten archetypes to: {ARCHETYPES_OUT}")

    # Automatically compile into master matrix
    print("\n--- Compiling into Master Matrix & ComfyUI Nodes ---")
    import subprocess
    subprocess.run(["python", "scripts/compile_explicit_t5_matrix.py"], check=True)
    print("\n🎉 Master matrix and preview slots fully synchronized!")

if __name__ == "__main__":
    main()
