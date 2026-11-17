import os
import sqlite3
import json

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

# Get bridge request 3 payload
cur.execute("SELECT payload FROM curation_bridge_requests WHERE id = 3")
row = cur.fetchone()
if row:
    payload = json.loads(row[0])
    cands = payload.get("top_candidates", [])
    s_and_a = [c for c in cands if c.get("rpg_tier") in ["S", "A"]]
    print(f"Total S and A candidates in Batch 3: {len(s_and_a)}")
    for c in s_and_a:
        fn = c.get("filename")
        fp = os.path.join(r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace", fn)
        exists = os.path.exists(fp)
        print(f"Slot {c.get('slot_id'):02d} | Tier {c.get('rpg_tier')} | {fn} | Exists: {exists} | Set: {c.get('set_id')} | Pore: {c.get('dermal_pore_score')}")

conn.close()
