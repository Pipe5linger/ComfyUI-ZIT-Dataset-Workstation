import sqlite3
conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()
cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='slot_locks'")
print(cur.fetchone()[0])
conn.close()
