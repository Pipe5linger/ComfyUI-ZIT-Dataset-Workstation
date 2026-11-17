import sqlite3
import json

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

cur.execute("SELECT id, created_at, tier, batch_count, director_notes, payload, status FROM curation_bridge_requests ORDER BY id DESC LIMIT 3")
rows = cur.fetchall()

for r in rows:
    req_id, created_at, tier, batch_count, notes, payload_raw, status = r
    print(f"\nRequest ID: {req_id} | Tier: {tier} | Status: {status} | Created: {created_at}")
    print(f"Notes: {notes}")
    try:
        p = json.loads(payload_raw) if payload_raw else {}
        top_cands = p.get("top_candidates", [])
        print(f"Top candidates count: {len(top_cands)}")
        tiers = {}
        for c in top_cands:
            t = c.get("rpg_tier", "Unknown")
            tiers[t] = tiers.get(t, 0) + 1
        print(f"Tier breakdown: {tiers}")
        for c in top_cands:
            print(f"  Slot {c.get('slot_id')}: {c.get('filename')} | Tier: {c.get('rpg_tier')} | Pore: {c.get('dermal_pore_score')} | Set: {c.get('set_name')}")
    except Exception as e:
        print("Error parsing payload:", e)

conn.close()
