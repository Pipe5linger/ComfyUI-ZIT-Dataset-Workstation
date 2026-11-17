import sqlite3
import json

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

print("--- Recent Bridge Requests ---")
cur.execute("SELECT id, created_at, tier, batch_count, status FROM curation_bridge_requests ORDER BY id DESC LIMIT 3")
for r in cur.fetchall():
    print(r)

print("\n--- Current Ranked Slots in slot_locks ---")
cur.execute("""
    SELECT slot_id, filename, rpg_tier, set_id, set_name, dermal_pore_score, director_note 
    FROM slot_locks 
    ORDER BY slot_id ASC
""")
rows = cur.fetchall()
print(f"Total ranked slots in slot_locks: {len(rows)}")
for r in rows:
    print(f"Slot {r[0]:02d} | Tier {r[2]} | {r[1]} | Set: {r[3]} ({r[4]}) | Pore: {r[5]} | Note: {r[6]}")

conn.close()
