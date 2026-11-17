import sqlite3
import os
from pathlib import Path

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

cur.execute("SELECT id, slot_id, tier, filename, rpg_tier, dermal_pore_score FROM golden_champions ORDER BY tier ASC, slot_id ASC")
rows = cur.fetchall()
print(f"Total golden_champions records: {len(rows)}")

workspace_dir = Path(r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace")
vault_dir = Path(r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\Golden_Vault_Archive")
export_dir = Path(r"D:\AI\Projects\ai-toolkit\datasets\vespera_v2_phase1")

found_in_vault = 0
found_in_workspace = 0
missing = []

for r in rows:
    gc_id, slot_id, tier, fn, rpg_tier, pore = r
    v_path = vault_dir / tier / fn
    w_path = workspace_dir / fn
    if v_path.exists():
        found_in_vault += 1
    elif w_path.exists():
        found_in_workspace += 1
    else:
        missing.append((tier, slot_id, fn))

print(f"Found in Golden_Vault_Archive: {found_in_vault}")
print(f"Found in ZIT_Phase1_Workspace: {found_in_workspace}")
print(f"Missing from both: {len(missing)}")
if missing:
    print("Sample missing:", missing[:5])

conn.close()
