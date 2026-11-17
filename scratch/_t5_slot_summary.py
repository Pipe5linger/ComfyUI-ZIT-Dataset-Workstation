import sqlite3
c = sqlite3.connect("data/curation_manifest.db", timeout=5)
print("Locked S & A per slot:")
for sid in range(50, 65):
    cards = c.execute("select filename, rpg_tier, is_locked, director_note from slot_locks where tier='T5' and slot_id=? order by rpg_tier", (sid,)).fetchall()
    print(f"Slot {sid}: {cards}")
