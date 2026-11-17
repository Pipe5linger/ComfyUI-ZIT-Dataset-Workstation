import sqlite3
c = sqlite3.connect('data/curation_manifest.db')
c.execute("UPDATE slot_locks SET rpg_tier = 'S', is_locked = 1 WHERE filename = 'T1_S01_R176.png'")
c.commit()
print("Updated R176 to S-Tier:", c.execute("select filename, is_locked, is_skipped, rpg_tier from slot_locks where filename = 'T1_S01_R176.png'").fetchall())
