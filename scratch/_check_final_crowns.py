import sqlite3
c = sqlite3.connect("data/curation_manifest.db", timeout=5)
rows = c.execute("select filename, slot_id, rpg_tier, is_locked, dermal_pore_score, updated_at from slot_locks where tier='T5' and slot_id in (54, 56) and rpg_tier in ('S', 'A') order by updated_at desc").fetchall()
print(f"Crowned cards in Slots 54 & 56:")
for r in rows:
    print(f"  Slot {r[1]}: {r[0]} [{r[2]}] lock={r[3]} pore={r[4]} ({r[5]})")
