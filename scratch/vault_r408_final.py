import sqlite3
import json
import shutil
from pathlib import Path

WORKSPACE_DIR = Path("D:/AI/Projects/ComfyUI/output/ZIT_Phase1_Workspace")
CROPS_DIR = WORKSPACE_DIR / "crops"
GOLDEN_ANCHOR_DIR = WORKSPACE_DIR / "Golden_Vault_Archive"
DATASET_EXPORT_DIR = Path(r"D:\AI\Projects\ai-toolkit\datasets\vespera_v2_phase1")

fname = "T3_S12_R408.png"
stem = "T3_S12_R408"
meta_path = WORKSPACE_DIR / f"{stem}.meta.json"
m_data = json.loads(meta_path.read_text(encoding="utf-8"))
m_data["rpg_tier"] = "S"
meta_path.write_text(json.dumps(m_data, indent=2), encoding="utf-8")

crop_fname = m_data.get("crop_filename", f"crop_{fname}")
pore_s = m_data.get("dermal_pore_score", 535.44)
rg_r = m_data.get("rg_color_ratio", 1.17)
cull_st = m_data.get("culling_status", "PASS (10/10)")
cap_txt = m_data.get("training_caption", "")
lora_st = json.dumps(m_data.get("active_lora_stack", []))
set_id = m_data.get("set_id", "set_c")
set_name = m_data.get("set_name", "Candid Paris Street Luxe & 35mm Analog")

tier_vault = GOLDEN_ANCHOR_DIR / "T3"
tier_vault.mkdir(parents=True, exist_ok=True)
tier_crops = tier_vault / "crops"
tier_crops.mkdir(parents=True, exist_ok=True)
tier_export = DATASET_EXPORT_DIR / "T3"
tier_export.mkdir(parents=True, exist_ok=True)

# True file copies via shutil.copy2 (Absolute Hardlink Prohibition enforced)
shutil.copy2(WORKSPACE_DIR / fname, tier_vault / fname)
shutil.copy2(WORKSPACE_DIR / fname, tier_export / fname)
shutil.copy2(meta_path, tier_vault / f"{stem}.meta.json")
if (WORKSPACE_DIR / f"{stem}.txt").exists():
    shutil.copy2(WORKSPACE_DIR / f"{stem}.txt", tier_vault / f"{stem}.txt")
    shutil.copy2(WORKSPACE_DIR / f"{stem}.txt", tier_export / f"{stem}.txt")
if (CROPS_DIR / crop_fname).exists():
    shutil.copy2(CROPS_DIR / crop_fname, tier_crops / crop_fname)

conn = sqlite3.connect("data/curation_manifest.db", timeout=5.0)
cur = conn.cursor()

cur.execute("""
    INSERT OR REPLACE INTO slot_locks 
    (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status, training_caption, active_lora_stack, set_id, set_name, is_locked, is_archived, composite_parity_score, rpg_tier, director_note)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 0, ?, 'S', '')
""", (36, "T3", fname, crop_fname, pore_s, rg_r, cull_st, cap_txt, lora_st, set_id, set_name, 0.88))

cur.execute("""
    INSERT OR REPLACE INTO golden_champions 
    (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, 
     culling_status, training_caption, active_lora_stack, set_id, set_name, vault_path, composite_parity_score, rpg_tier, director_note)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'S', '')
""", (36, "T3", fname, crop_fname, pore_s, rg_r, cull_st, cap_txt, lora_st, set_id, set_name, str(tier_vault / fname), 0.88))

conn.commit()

print("=== FULL TIER 3 GOLDEN CHAMPIONS ROSTER (SLOTS 25..39) ===")
cur.execute("SELECT slot_id, filename, rpg_tier, dermal_pore_score, rg_color_ratio, set_id FROM golden_champions WHERE tier = 'T3' ORDER BY slot_id")
rows = cur.fetchall()
print(f"Total Vaulted Tier 3 Champions: {len(rows)} / 15")
s_count = sum(1 for r in rows if r[2] == 'S')
a_count = sum(1 for r in rows if r[2] == 'A')
print(f"Breakdown: {s_count} S-Tier | {a_count} A-Tier")
for r in rows:
    print(f"  Slot {r[0]:2d}: {r[1]:18s} | [{r[2]}] | Pores: {r[3]:7.2f} | RG: {r[4]:.2f} | Set: {r[5]}")

conn.close()
