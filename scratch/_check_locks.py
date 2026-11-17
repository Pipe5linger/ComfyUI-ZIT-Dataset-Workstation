import sqlite3
c = sqlite3.connect('data/curation_manifest.db')
print("slot_locks:", c.execute("select * from slot_locks").fetchall())
