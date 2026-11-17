import sqlite3

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()
cur.execute("SELECT rpg_tier, count(*) FROM golden_champions WHERE tier='T1' GROUP BY rpg_tier")
print("T1 Champions by tier:", cur.fetchall())
cur.execute("SELECT count(*) FROM golden_champions WHERE tier='T1'")
print("Total T1 champions in vault:", cur.fetchone()[0])
conn.close()
