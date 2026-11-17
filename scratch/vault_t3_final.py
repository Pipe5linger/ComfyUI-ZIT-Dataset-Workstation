import urllib.request
import json
import sqlite3
import shutil
from pathlib import Path

# 1. Crown Slot 36 (T3_S12_R408.png [S]) and Slot 32 (T3_S08_R399.png [A]) via API
for fname, sid in [("T3_S12_R408.png", 36), ("T3_S08_R399.png", 32)]:
    req = urllib.request.Request(
        "http://127.0.0.1:8885/api/crown_slot",
        data=json.dumps({"filename": fname, "slot_id": sid}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req) as resp:
        print(f"Crown {fname} (Slot {sid}):", resp.read().decode("utf-8"))

# 2. Ensure T3_S12_R408.png has rpg_tier = 'S' and T3_S08_R399.png has rpg_tier = 'A' in slot_locks
conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()
cur.execute("UPDATE slot_locks SET rpg_tier = 'S', is_locked = 1, is_skipped = 0 WHERE filename = 'T3_S12_R408.png'")
cur.execute("UPDATE slot_locks SET rpg_tier = 'A', is_locked = 1, is_skipped = 0 WHERE filename = 'T3_S08_R399.png'")
conn.commit()

# 3. Vault T3_S12_R408.png into Golden_Vault_Archive/T3 and Dataset_Export/T3 (using shutil.copy2 strictly!)
WORKSPACE_DIR = Path("D:/AI/Projects/ComfyUI/output/ZIT_Phase1_Workspace")
CROPS_DIR = WORKSPACE_DIR / "crops"
GOLDEN_ANCHOR_DIR = WORKSPACE_DIR / "Golden_Vault_Archive"
DATASET_EXPORT_DIR = WORKSPACE_DIR / "Dataset_Export"

cur.execute("""
    SELECT slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, 
           culling_status, training_caption, active_lora_stack, set_id, set_name, composite_parity_score, rpg_tier, director_note
    FROM slot_locks WHERE filename IN ('T3_S12_R408.png', 'T3_S08_R399.png')
""")
rows = cur.fetchall()
for row in rows:
    sid, tier, fname, crop_fname, pore_s, rg_r, cull_st, cap_txt, lora_st, set_id, set_name, comp_p, rpg_t, dir_note = row
    stem = Path(fname).stem
    tier_vault = GOLDEN_ANCHOR_DIR / tier
    tier_vault.mkdir(parents=True, exist_ok=True)
    tier_crops = tier_vault / "crops"
    tier_crops.mkdir(parents=True, exist_ok=True)
    tier_export = DATASET_EXPORT_DIR / tier
    tier_export.mkdir(parents=True, exist_ok=True)

    src_img = WORKSPACE_DIR / fname
    if src_img.exists():
        shutil.copy2(src_img, tier_vault / fname)
        shutil.copy2(src_img, tier_export / fname)

    src_meta = WORKSPACE_DIR / f"{stem}.meta.json"
    if src_meta.exists():
        shutil.copy2(src_meta, tier_vault / f"{stem}.meta.json")

    src_txt = WORKSPACE_DIR / f"{stem}.txt"
    if src_txt.exists():
        shutil.copy2(src_txt, tier_vault / f"{stem}.txt")
        shutil.copy2(src_txt, tier_export / f"{stem}.txt")

    src_crop = CROPS_DIR / crop_fname
    if src_crop.exists():
        shutil.copy2(src_crop, tier_crops / crop_fname)

    cur.execute("""
        INSERT OR REPLACE INTO golden_champions 
        (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, 
         culling_status, training_caption, active_lora_stack, set_id, set_name, vault_path, composite_parity_score, rpg_tier, director_note)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        sid, tier, fname, crop_fname, pore_s, rg_r, cull_st, cap_txt, lora_st, set_id, set_name, str(tier_vault / fname), comp_p or 0.85, rpg_t, dir_note or ""
    ))

conn.commit()

print("\n=== FULL TIER 3 GOLDEN CHAMPIONS AUDIT (SLOTS 25..39) ===")
cur.execute("SELECT slot_id, filename, rpg_tier, dermal_pore_score, rg_color_ratio, set_id FROM golden_champions WHERE tier = 'T3' ORDER BY slot_id")
t3_champs = cur.fetchall()
print(f"Total Tier 3 Champions: {len(t3_champs)} / 15")
for c in t3_champs:
    print(f"  Slot {c[0]:2d}: {c[1]:18s} | [{c[2]}] | Pores: {c[3]:7.2f} | RG: {c[4]:.2f} | Set: {c[5]}")

conn.close()
