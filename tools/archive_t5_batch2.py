import os
import shutil
import sqlite3
import json

src_dir = r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace"
dst_dir = r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\Golden_Vault_Archive\T5"
os.makedirs(dst_dir, exist_ok=True)

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

# Get bridge request 14
cur.execute("SELECT payload FROM curation_bridge_requests WHERE id = 14")
row = cur.fetchone()
if not row:
    print("No bridge request 14 found")
    exit()

payload = json.loads(row[0])
cands = payload.get("top_candidates", [])
s_and_a = [c for c in cands if c.get("rpg_tier") in ["S", "A"]]
print(f"Total T5 S/A candidates to archive from Validation Sweep: {len(s_and_a)}")

copied = []
for c in s_and_a:
    fn = c.get("filename")
    tier_rank = c.get("rpg_tier")
    slot_id = c.get("slot_id")
    set_id = c.get("set_id", "set_a")
    set_name = c.get("set_name", "Consolidated Tier 5 Golden Master")
    pore = c.get("dermal_pore_score", 0.0)
    score = 0.98 if tier_rank == "S" else 0.92

    sp = os.path.join(src_dir, fn)
    dp = os.path.join(dst_dir, fn)
    if os.path.exists(sp):
        shutil.copy2(sp, dp)
        copied.append((fn, tier_rank, slot_id))

        cur.execute("""
            INSERT OR REPLACE INTO golden_champions 
            (slot_id, tier, filename, dermal_pore_score, set_id, set_name, rpg_tier, composite_parity_score, director_note)
            VALUES (?, 'T5', ?, ?, ?, ?, ?, ?, ?)
        """, (slot_id, fn, pore or 0.0, set_id, set_name, tier_rank, score, f"T5 Validation Sweep {tier_rank}-Tier Champion"))

# Update bridge request status
cur.execute("UPDATE curation_bridge_requests SET status = 'completed' WHERE id = 14")
conn.commit()

cur.execute("SELECT count(*) FROM golden_champions WHERE tier='T5'")
t5_count = cur.fetchone()[0]
cur.execute("SELECT rpg_tier, count(*) FROM golden_champions WHERE tier='T5' GROUP BY rpg_tier")
tier_breakdown = cur.fetchall()

print(f"Vault updated! Total T5 Champions: {t5_count}")
print(f"T5 Breakdown: {tier_breakdown}")

# Check coverage of T5 slots (slots 50-64)
cur.execute("""
    SELECT DISTINCT slot_id 
    FROM golden_champions 
    WHERE tier = 'T5' AND rpg_tier IN ('S', 'A')
    ORDER BY slot_id ASC
""")
locked_t5 = [r[0] for r in cur.fetchall()]
print(f"Locked T5 Slots in Vault: {locked_t5} (Total: {len(locked_t5)}/15)")

# Total across all tiers
cur.execute("SELECT count(*) FROM golden_champions")
grand_total = cur.fetchone()[0]
print(f"GRAND VAULT TOTAL (T1 + T2 + T3 + T4 + T5): {grand_total} Champions")

conn.close()
