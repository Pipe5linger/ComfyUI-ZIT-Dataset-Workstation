import sqlite3
import json

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

cur.execute("PRAGMA table_info(slot_locks)")
print("slot_locks cols:", [r[1] for r in cur.fetchall()])

cur.execute("""
    SELECT slot_id, filename, rpg_tier, set_id, set_name, dermal_pore_score, director_note 
    FROM slot_locks 
    WHERE rpg_tier IS NOT NULL AND rpg_tier != ''
    ORDER BY slot_id ASC
""")
rows = cur.fetchall()
print(f"Total ranked slots in slot_locks: {len(rows)}")
for r in rows:
    print(r)

# Check the latest bridge request #3 payload
cur.execute("SELECT id, created_at, status, payload FROM curation_bridge_requests ORDER BY id DESC LIMIT 1")
row = cur.fetchone()
if row:
    print(f"\nBridge request #{row[0]} at {row[1]} status: {row[2]}")
    p = json.loads(row[3])
    print(f"Targeted slots: {p.get('targeted_slots')}")
    print(f"Director notes: {p.get('director_notes')}")
    candidates = p.get("top_candidates", [])
    print(f"Total candidates in payload: {len(candidates)}")
    # Print candidates with tier A, B, or C
    ranked_cands = [c for c in candidates if c.get('rpg_tier') in ['S', 'A', 'B']]
    print(f"High ranked candidates: {len(ranked_cands)}")
    for c in ranked_cands:
        print(f"  Slot {c.get('slot_id')}: {c.get('filename')} -> Tier {c.get('rpg_tier')} (Set: {c.get('set_id')} - {c.get('set_name')}, Pore: {c.get('dermal_pore_score')})")

conn.close()
