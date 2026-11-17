import sqlite3
from pathlib import Path

vault_dir = Path(r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\Golden_Vault_Archive")

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

cur.execute("SELECT slot_id, tier, filename, rpg_tier FROM golden_champions")
rows = cur.fetchall()

existing_by_slot = {}
for slot_id, tier, fn, rpg_tier in rows:
    if slot_id is None:
        continue
    p = vault_dir / tier / fn
    if p.exists():
        existing_by_slot.setdefault(slot_id, []).append((fn, rpg_tier))

print(f"Total slots with physical files in Vault: {len(existing_by_slot)} / 65")
missing_slots = [s for s in range(65) if s not in existing_by_slot]
print(f"Missing slots without physical files: {missing_slots}")
for s in sorted(existing_by_slot.keys()):
    tiers = [r[1] for r in existing_by_slot[s]]
    print(f"Slot {s:02d}: {len(existing_by_slot[s])} champions -> {tiers}")

conn.close()
