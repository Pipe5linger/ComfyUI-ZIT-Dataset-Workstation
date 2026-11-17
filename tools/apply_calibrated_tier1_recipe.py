import json
import shutil
import sqlite3
from pathlib import Path

# 1. Update data/tier_lora_recipes_phase1.json
recipe_path = Path("data/tier_lora_recipes_phase1.json")
with open(recipe_path, "r", encoding="utf-8") as f:
    recipe_data = json.load(f)

calibrated_stack = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.75,
        "strength_clip": 0.38,
        "enabled": True,
        "role": "sculpted clavicles, neck fullness, and natural hourglass posture"
    },
    {
        "lora": "Body-Age_Slider.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "mature late-30s French-Levantine bone structure and knowing gaze"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.28,
        "strength_clip": 0.14,
        "enabled": True,
        "role": "calibrated biological micro-pores preserving warm Mediterranean olive undertones (zero pale desaturation)"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "razor acuity on 1mm upper-left lip beauty mark and hazel-green iris striations"
    }
]

t1 = recipe_data["tiers"]["T1"]
t1["name"] = "Tier 1: Identity Anchors & Macro Facial Portraits (Calibrated Master)"
t1["active_set"] = "set_c"
t1["sets"]["set_a"] = {
    "name": "Set C (Unified Calibrated Master: Dermis & Acutance)",
    "loras": calibrated_stack
}
t1["sets"]["set_b"] = {
    "name": "Set C (Unified Calibrated Master: Dermis & Acutance)",
    "loras": calibrated_stack
}
t1["sets"]["set_c"] = {
    "name": "Set C (Unified Calibrated Master: Dermis & Acutance)",
    "loras": calibrated_stack
}
t1["loras"] = calibrated_stack

with open(recipe_path, "w", encoding="utf-8") as f:
    json.dump(recipe_data, f, indent=2)
print("Updated data/tier_lora_recipes_phase1.json with Calibrated Master Stack.")

# 2. Vault the 6 Champions into Golden_Vault_Archive/T1
workspace_dir = Path(r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace")
vault_dir = workspace_dir / "Golden_Vault_Archive" / "T1"
vault_crops_dir = vault_dir / "crops"
vault_dir.mkdir(parents=True, exist_ok=True)
vault_crops_dir.mkdir(parents=True, exist_ok=True)

champions = [
    ("T1_S09_R09", "S", 8),
    ("T1_S07_R09", "S", 6),
    ("T1_S03_R08", "A", 2),
    ("T1_S15_R09", "A", 14),
    ("T1_S15_R08", "A", 14),
    ("T1_S12_R09", "A", 11),
]

db_path = Path("data/curation_manifest.db")
conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Ensure slot_locks schema
cur.execute("""
    CREATE TABLE IF NOT EXISTS slot_locks (
        slot_id INTEGER,
        tier TEXT,
        filename TEXT PRIMARY KEY,
        crop_filename TEXT,
        dermal_pore_score REAL,
        rg_color_ratio REAL,
        active_lora_stack TEXT,
        set_id TEXT,
        set_name TEXT,
        is_locked INTEGER DEFAULT 0,
        rpg_tier TEXT DEFAULT 'B',
        is_skipped INTEGER DEFAULT 0,
        director_note TEXT DEFAULT '',
        composite_parity_score REAL DEFAULT 0.0,
        locked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")

vaulted_count = 0
for stem, rpg_rank, slot_idx in champions:
    img_f = workspace_dir / f"{stem}.png"
    meta_f = workspace_dir / f"{stem}.meta.json"
    txt_f = workspace_dir / f"{stem}.txt"
    crop_f = workspace_dir / "crops" / f"crop_{stem}.png"

    if img_f.exists():
        # Copy to golden vault
        shutil.copy2(img_f, vault_dir / f"{stem}.png")
        if meta_f.exists():
            shutil.copy2(meta_f, vault_dir / f"{stem}.meta.json")
        if txt_f.exists():
            shutil.copy2(txt_f, vault_dir / f"{stem}.txt")
        if crop_f.exists():
            shutil.copy2(crop_f, vault_crops_dir / f"crop_{stem}.png")

        # Read metadata for DB
        meta_d = {}
        if meta_f.exists():
            try:
                meta_d = json.loads(meta_f.read_text(encoding="utf-8"))
            except Exception:
                pass

        cur.execute("""
            INSERT OR REPLACE INTO slot_locks
            (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio,
             active_lora_stack, set_id, set_name, is_locked, rpg_tier, is_skipped, director_note, composite_parity_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, 0, 'Round 1 Champion', 0.95)
        """, (
            slot_idx,
            "T1",
            f"{stem}.png",
            f"crop_{stem}.png",
            float(meta_d.get("dermal_pore_score", 500.0)),
            float(meta_d.get("rg_color_ratio", 1.34)),
            json.dumps(calibrated_stack),
            "set_c",
            "Set C (Calibrated Master)",
            rpg_rank
        ))
        vaulted_count += 1
        print(f"Vaulted and locked: {stem} ({rpg_rank}-Tier)")

conn.commit()
conn.close()
print(f"Successfully vaulted {vaulted_count} champions into Golden_Vault_Archive/T1!")
