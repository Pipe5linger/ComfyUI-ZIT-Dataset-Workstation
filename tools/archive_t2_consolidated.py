import os
import shutil
import sqlite3

src_dir = r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace"
dst_dir = r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\Golden_Vault_Archive\T2"
os.makedirs(dst_dir, exist_ok=True)

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

# Get all Tier S and Tier A slots for T2 in slot_locks
cur.execute("""
    SELECT slot_id, filename, rpg_tier, set_id, set_name, dermal_pore_score, director_note 
    FROM slot_locks 
    WHERE tier = 'T2' AND rpg_tier IN ('S', 'A')
""")
rows = cur.fetchall()
print(f"Total T2 S/A slots in slot_locks: {len(rows)}")

copied = []
for r in rows:
    slot_id, fn, tier_rank, set_id, set_name, pore, note = r
    score = 0.98 if tier_rank == "S" else 0.92
    
    sp = os.path.join(src_dir, fn)
    dp = os.path.join(dst_dir, fn)
    if os.path.exists(sp):
        shutil.copy2(sp, dp)
        copied.append((fn, tier_rank, slot_id))
        
        cur.execute("""
            INSERT OR REPLACE INTO golden_champions 
            (slot_id, tier, filename, dermal_pore_score, set_id, set_name, rpg_tier, composite_parity_score, director_note)
            VALUES (?, 'T2', ?, ?, ?, ?, ?, ?, ?)
        """, (slot_id, fn, pore or 0.0, set_id, set_name, tier_rank, score, f"T2 Consolidated Master {tier_rank}-Tier Champion"))

# Update bridge request #8
cur.execute("UPDATE curation_bridge_requests SET status = 'completed' WHERE id = 8")
conn.commit()

cur.execute("SELECT count(*) FROM golden_champions WHERE tier='T2'")
t2_count = cur.fetchone()[0]
cur.execute("SELECT rpg_tier, count(*) FROM golden_champions WHERE tier='T2' GROUP BY rpg_tier")
tier_breakdown = cur.fetchall()

print(f"Vault updated! Total T2 Champions: {t2_count}")
print(f"T2 Breakdown: {tier_breakdown}")
for fn, r, s in copied:
    print(f"  Slot {s:02d} [{r}] {fn}")

# Check coverage of T2 slots (slots 15-24)
cur.execute("""
    SELECT DISTINCT slot_id 
    FROM golden_champions 
    WHERE tier = 'T2' AND rpg_tier IN ('S', 'A')
    ORDER BY slot_id ASC
""")
locked_t2 = [r[0] for r in cur.fetchall()]
print(f"Locked T2 Slots in Vault: {locked_t2} (Total: {len(locked_t2)}/10)")

conn.close()
