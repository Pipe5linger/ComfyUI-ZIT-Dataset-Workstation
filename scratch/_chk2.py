import sqlite3
c=sqlite3.connect("data/curation_manifest.db",timeout=5)
for t in ("curation_bridge_requests","slot_locks","golden_champions"):
    print(t,[r[1] for r in c.execute(f"pragma table_info({t})")])
print(c.execute("select count(*) from curation_bridge_requests").fetchall())
for r in c.execute("select * from curation_bridge_requests order by rowid desc limit 3"): print(str(r)[:3000])
