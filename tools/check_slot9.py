import sqlite3
import os
import shutil

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()

# Check slot 9 in slot_locks
cur.execute("""
    SELECT slot_id, filename, rpg_tier, set_id, set_name, dermal_pore_score, director_note 
    FROM slot_locks 
    WHERE slot_id = 9
""")
row = cur.fetchone()
print(f"Slot 9 in slot_locks: {row}")

# Check any recent updates or bridge requests
cur.execute("SELECT id, created_at, status FROM curation_bridge_requests ORDER BY id DESC LIMIT 3")
print("Recent bridge requests:", cur.fetchall())

# If row is Tier A, copy to Golden_Vault_Archive/T1/
if row and row[2] in ["S", "A"]:
    fn = row[1]
    tier_rank = row[2]
    set_id = row[3]
    set_name = row[4]
    pore = row[5] or 0.0
    
    src_path = os.path.join(r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace", fn)
    dst_path = os.path.join(r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\Golden_Vault_Archive\T1", fn)
    
    if os.path.exists(src_path):
        shutil.copy2(src_path, dst_path)
        print(f"Successfully copied {fn} to Golden_Vault_Archive/T1/")
        
        cur.execute("""
            INSERT OR REPLACE INTO golden_champions 
            (slot_id, tier, filename, dermal_pore_score, set_id, set_name, rpg_tier, composite_parity_score, director_note)
            VALUES (9, 'T1', ?, ?, ?, ?, ?, 0.92, 'Grand Slam Tier 1 Champion (Slot 9)')
        """, (fn, pore, set_id, set_name, tier_rank))
        conn.commit()
        print("Inserted into golden_champions table!")

# Now check overall slot coverage
cur.execute("""
    SELECT DISTINCT slot_id 
    FROM golden_champions 
    WHERE tier = 'T1' AND rpg_tier IN ('S', 'A') AND slot_id IS NOT NULL
    ORDER BY slot_id ASC
""")
locked = [r[0] for r in cur.fetchall()]
print(f"\nFinal T1 Locked Slots: {locked} (Total: {len(locked)}/15)")

cur.execute("SELECT count(*) FROM golden_champions WHERE tier='T1'")
total_t1 = cur.fetchone()[0]
print(f"Total T1 Champions in Vault: {total_t1}")

conn.close()
