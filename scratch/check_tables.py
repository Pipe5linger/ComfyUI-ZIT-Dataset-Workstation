import sqlite3

conn = sqlite3.connect('data/curation_manifest.db')
c = conn.cursor()
c.execute("SELECT name FROM sqlite_master WHERE type='table'")
print("Tables:", c.fetchall())
for tbl in ['curation_items', 'golden_champions', 'slot_locks']:
    try:
        c.execute(f"PRAGMA table_info({tbl})")
        print(f"Columns in {tbl}:", [col[1] for col in c.fetchall()])
    except:
        pass
conn.close()
