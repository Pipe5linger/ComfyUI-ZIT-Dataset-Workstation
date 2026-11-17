import sqlite3
c = sqlite3.connect('data/curation_manifest.db')
print("Record for R176:", c.execute("select filename, is_locked, is_skipped, rpg_tier from slot_locks where filename like '%R176%'").fetchall())
