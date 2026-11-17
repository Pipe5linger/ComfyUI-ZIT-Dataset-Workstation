import os
import shutil
import sqlite3
import json

src_dir = r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace"
dst_dir = r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\Golden_Vault_Archive\T1"
os.makedirs(dst_dir, exist_ok=True)

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

# Get bridge request 7
cur.execute("SELECT payload FROM curation_bridge_requests WHERE id = 7")
row = cur.fetchone()
if not row:
    print("No bridge request 7 found")
    exit()

payload = json.loads(row[0])
cands = payload.get("top_candidates", [])
s_and_a = [c for c in cands if c.get("rpg_tier") in ["S", "A"]]

copied = []
for c in s_and_a:
    fn = c.get("filename")
    tier_rank = c.get("rpg_tier")
    slot_id = c.get("slot_id")
    set_id = c.get("set_id")
    set_name = c.get("set_name")
    pore = c.get("dermal_pore_score", 0.0)
    score = 0.98 if tier_rank == "S" else 0.92

    sp = os.path.join(src_dir, fn)
    dp = os.path.join(dst_dir, fn)
    if os.path.exists(sp):
        shutil.copy2(sp, dp)
        copied.append((fn, tier_rank))

        cur.execute("""
            INSERT OR REPLACE INTO golden_champions 
            (slot_id, tier, filename, dermal_pore_score, set_id, set_name, rpg_tier, composite_parity_score, director_note)
            VALUES (?, 'T1', ?, ?, ?, ?, ?, ?, ?)
        """, (slot_id, fn, pore, set_id, set_name, tier_rank, score, f"French-Levantine Benchmark {tier_rank}-Tier Champion"))

cur.execute("UPDATE curation_bridge_requests SET status = 'completed' WHERE id = 7")
conn.commit()

cur.execute("SELECT count(*) FROM golden_champions WHERE tier='T1'")
total = cur.fetchone()[0]
print(f"Vault updated! Total T1 Champions: {total}")
for fn, r in copied:
    print(f"  [{r}] {fn}")

conn.close()
