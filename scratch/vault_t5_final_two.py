import json
import shutil
import sqlite3
from pathlib import Path

WS = Path(r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace")
CROPS = WS / "crops"
VAULT = WS / "Golden_Vault_Archive" / "T5"
EXPORT = Path(r"D:\AI\Projects\ai-toolkit\datasets\vespera_v2_phase1") / "T5"

# The final 2 crowning slots
FINAL_SLOTS = {54, 56}

conn = sqlite3.connect("data/curation_manifest.db", timeout=5.0)
cur = conn.cursor()

# We pick the explicitly locked S cards chosen by Bobby
# Slot 54: T5_S05_R74605954887154.png [S]
# Slot 56: T5_S07_R74605954887151.png [S]
rows = cur.execute(
    """SELECT slot_id, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status,
              training_caption, active_lora_stack, set_id, set_name, composite_parity_score, rpg_tier, director_note
       FROM slot_locks 
       WHERE tier='T5' AND slot_id IN (54, 56) AND is_locked=1 AND rpg_tier='S'"""
).fetchall()

VAULT.mkdir(parents=True, exist_ok=True)
(VAULT / "crops").mkdir(exist_ok=True)
EXPORT.mkdir(parents=True, exist_ok=True)

print(f"Vaulting the FINAL 2 S-Tier Champions into Golden Vault Archive & ai-toolkit...")

for r in rows:
    (sid, fname, crop, pore, rg, cull, cap, loras, set_id, set_name, comp, rpg, note) = r
    stem = Path(fname).stem
    
    # 1. Copy full resolution image, txt, and metadata
    for src, dsts in (
        (WS / fname, [VAULT, EXPORT]),
        (WS / f"{stem}.txt", [VAULT, EXPORT]),
        (WS / f"{stem}.meta.json", [VAULT]),
    ):
        if src.exists():
            for d in dsts:
                shutil.copy2(src, d / src.name)
        else:
            print("MISSING FILE:", src)

    # 2. Copy crop
    if crop and (CROPS / crop).exists():
        shutil.copy2(CROPS / crop, VAULT / "crops" / crop)

    # 3. Insert into golden_champions table
    cur.execute("DELETE FROM golden_champions WHERE tier='T5' AND slot_id=?", (sid,))
    cur.execute(
        """INSERT INTO golden_champions 
           (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status,
            training_caption, active_lora_stack, set_id, set_name, vault_path, composite_parity_score,
            rpg_tier, director_note)
           VALUES (?, 'T5', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (sid, fname, crop, pore, rg, cull, cap, loras, set_id, set_name,
         str(VAULT / fname), comp or 0.0, rpg, note or ""),
    )
    print(f"  🏆 Final Champion Slot {sid}: {fname} [S] | Pore={pore:.1f}")

conn.commit()
conn.close()
