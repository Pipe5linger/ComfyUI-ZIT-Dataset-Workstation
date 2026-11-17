import sqlite3
import json

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

print("--- Bridge Requests ---")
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
print(f"Total ranked slots: {len(rows)}")
for r in rows:
    print(f"Slot {r[0]:02d} | Tier {r[2]} | {r[1]} | Set: {r[3]} ({r[4]}) | Pore: {r[5]} | Note: {r[6]}")

# Also check latest bridge payload if any
cur.execute("SELECT id, created_at, status, payload FROM curation_bridge_requests ORDER BY id DESC LIMIT 1")
row = cur.fetchone()
if row and row[3]:
    p = json.loads(row[3])
    print(f"\nLatest Bridge request #{row[0]} payload items: {len(p.get('top_candidates', []))}")
    for c in p.get("top_candidates", []):
        print(f"  Slot {c.get('slot_id'):02d}: {c.get('filename')} -> Tier {c.get('rpg_tier')} (Pore: {c.get('dermal_pore_score')})")

conn.close()
