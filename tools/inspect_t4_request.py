import sqlite3

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

cur.execute("""
    SELECT slot_id, filename, rpg_tier, dermal_pore_score, set_name, director_note 
    FROM golden_champions 
    WHERE tier = 'T4' 
    ORDER BY slot_id ASC, filename ASC
""")
rows = cur.fetchall()
print(f"Total T4 champions in vault: {len(rows)}")
for r in rows:
    print(r)

conn.close()
