import sqlite3

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

cur.execute("""
    SELECT slot_id, filename, rpg_tier, is_locked, dermal_pore_score, director_note 
    FROM slot_locks 
    WHERE filename LIKE '%R28%' OR filename LIKE '%R29%'
    ORDER BY slot_id ASC
""")
rows = cur.fetchall()
print(f"Total entries from recent runs: {len(rows)}")
for r in rows:
    print(r)

conn.close()
