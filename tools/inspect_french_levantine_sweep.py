import sqlite3
import json

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

print("--- Recent Bridge Requests ---")
cur.execute("SELECT id, created_at, tier, batch_count, status FROM curation_bridge_requests ORDER BY id DESC LIMIT 3")
for r in cur.fetchall():
    print(r)

# Read the latest bridge request payload
cur.execute("SELECT id, created_at, status, payload FROM curation_bridge_requests ORDER BY id DESC LIMIT 1")
row = cur.fetchone()
if row:
    print(f"\nLatest Bridge request #{row[0]} at {row[1]} status: {row[2]}")
    if row[3]:
        p = json.loads(row[3])
        print(f"Targeted slots: {p.get('targeted_slots')}")
        print(f"Director notes: {p.get('director_notes')}")
        cands = p.get("top_candidates", [])
        print(f"Total candidates in payload: {len(cands)}")
        for c in cands:
            print(f"Slot {c.get('slot_id'):02d}: {c.get('filename')} -> Tier {c.get('rpg_tier')} | Set: {c.get('set_name')} | Pore: {c.get('dermal_pore_score')}")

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
