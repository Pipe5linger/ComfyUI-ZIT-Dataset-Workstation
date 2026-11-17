import sqlite3
import json

p = 'data/curation_manifest.db'
c = sqlite3.connect(p)
print("Tables:", [r[0] for r in c.execute("select name from sqlite_master where type='table'").fetchall()])
for t in ['ratings', 'slot_locks', 'curation_history']:
    try:
        cnt = c.execute(f"select count(*) from {t}").fetchone()[0]
        print(f"{t}: {cnt} rows")
    except Exception as e:
        print(f"{t} err: {e}")
