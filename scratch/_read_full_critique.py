import sqlite3
c = sqlite3.connect("data/curation_manifest.db", timeout=5)
r = c.execute("select director_notes from curation_bridge_requests where id=43").fetchone()[0]
print(r)
