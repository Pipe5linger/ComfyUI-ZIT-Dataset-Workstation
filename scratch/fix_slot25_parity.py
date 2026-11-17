import sqlite3
conn = sqlite3.connect("data/curation_manifest.db", timeout=5.0)
cur = conn.cursor()
cur.execute("UPDATE golden_champions SET composite_parity_score = 0.85 WHERE slot_id = 25 AND tier = 'T3'")
conn.commit()
conn.close()
print("Updated Slot 25 composite_parity_score to 0.85")
