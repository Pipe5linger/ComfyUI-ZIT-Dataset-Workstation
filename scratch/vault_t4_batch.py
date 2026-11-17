import json, shutil, sqlite3
from pathlib import Path

WS = Path(r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace")
CROPS = WS / "crops"
VAULT = WS / "Golden_Vault_Archive" / "T4"
EXPORT = Path(r"D:\AI\Projects\ai-toolkit\datasets\vespera_v2_phase1") / "T4"
SKIP_SLOTS = set(range(40, 50)) - {40}
RANK = {"S": 2, "A": 1}

conn = sqlite3.connect(r"data/curation_manifest.db", timeout=5.0)
cur = conn.cursor()
rows = cur.execute(
    """SELECT slot_id, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status,
              training_caption, active_lora_stack, set_id, set_name, composite_parity_score, rpg_tier, director_note
       FROM slot_locks WHERE tier='T4' AND rpg_tier IN ('S','A')"""
).fetchall()

best = {}
for r in rows:
    sid = r[0]
    if sid in SKIP_SLOTS:
        continue
    key = (RANK[r[11]], r[3] or 0.0)
    if sid not in best or key > best[sid][0]:
        best[sid] = (key, r)

VAULT.mkdir(parents=True, exist_ok=True)
(VAULT / "crops").mkdir(exist_ok=True)
EXPORT.mkdir(parents=True, exist_ok=True)

for sid in sorted(best):
    r = best[sid][1]
    (_, fname, crop, pore, rg, cull, cap, loras, set_id, set_name, comp, rpg, note) = r
    stem = Path(fname).stem
    for src, dsts in (
        (WS / fname, [VAULT, EXPORT]),
        (WS / f"{stem}.txt", [VAULT, EXPORT]),
        (WS / f"{stem}.meta.json", [VAULT]),
    ):
        if src.exists():
            for d in dsts:
                shutil.copy2(src, d / src.name)
        else:
            print("MISSING", src)
    if crop and (CROPS / crop).exists():
        shutil.copy2(CROPS / crop, VAULT / "crops" / crop)
    cur.execute("DELETE FROM golden_champions WHERE tier='T4' AND slot_id=?", (sid,))
    cur.execute(
        """INSERT INTO golden_champions
           (slot_id, tier, filename, crop_filename, dermal_pore_score, rg_color_ratio, culling_status,
            training_caption, active_lora_stack, set_id, set_name, vault_path, composite_parity_score,
            rpg_tier, director_note)
           VALUES (?, 'T4', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (sid, fname, crop, pore, rg, cull, cap, loras, set_id, set_name,
         str(VAULT / fname), comp or 0.0, rpg, note or ""),
    )
    # one champion per slot: lock winner only
    cur.execute("UPDATE slot_locks SET is_locked = CASE WHEN filename=? THEN 1 ELSE 0 END WHERE tier='T4' AND slot_id=?", (fname, sid))
    print(f"Slot {sid}: {fname} [{rpg}] pore={pore}")

conn.commit()
print(cur.execute("SELECT rpg_tier, count(*) FROM golden_champions WHERE tier='T4' GROUP BY rpg_tier").fetchall())
conn.close()
