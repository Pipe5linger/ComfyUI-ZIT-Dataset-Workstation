import json
import shutil
import sqlite3
from pathlib import Path

WS = Path(r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace")
CROPS = WS / "crops"
VAULT = WS / "Golden_Vault_Archive" / "T5"
EXPORT = Path(r"D:\AI\Projects\ai-toolkit\datasets\vespera_v2_phase1") / "T5"

# The 8 newly crowned S-Tier slots
NEW_S_SLOTS = {50, 52, 55, 57, 60, 61, 62, 64}

conn = sqlite3.connect("data/curation_manifest.db", timeout=5.0)
cur = conn.cursor()

rows = cur.execute(
    """SELECT slot_id, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status,
              training_caption, active_lora_stack, set_id, set_name, composite_parity_score, rpg_tier, director_note
       FROM slot_locks WHERE tier='T5' AND rpg_tier='S'"""
).fetchall()

best = {}
for r in rows:
    sid = r[0]
    if sid in NEW_S_SLOTS:
        # prefer highest dermal pore score if multiple S exist
        pore = r[3] or 0.0
        if sid not in best or pore > best[sid][0]:
            best[sid] = (pore, r)

VAULT.mkdir(parents=True, exist_ok=True)
(VAULT / "crops").mkdir(exist_ok=True)
EXPORT.mkdir(parents=True, exist_ok=True)

print(f"Vaulting {len(best)} New S-Tier Champions into Golden Vault Archive & ai-toolkit...")

for sid in sorted(best):
    r = best[sid][1]
    (_, fname, crop, pore, rg, cull, cap, loras, set_id, set_name, comp, rpg, note) = r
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
    # Lock the winning champion
    cur.execute("UPDATE slot_locks SET is_locked = CASE WHEN filename=? THEN 1 ELSE 0 END WHERE tier='T5' AND slot_id=?", (fname, sid))
    print(f"  🏆 Slot {sid}: {fname} [S] | Pore={pore:.1f}")

conn.commit()

# Current totals
cur.execute("SELECT slot_id, filename, rpg_tier FROM golden_champions WHERE tier='T5' ORDER BY slot_id")
t5_vaulted = cur.fetchall()
print(f"\nTotal T5 Champions Vaulted: {len(t5_vaulted)}/15 (All S-Tier!)")
for s in t5_vaulted:
    print(f"  Slot {s[0]}: {s[1]} [{s[2]}]")

conn.close()
