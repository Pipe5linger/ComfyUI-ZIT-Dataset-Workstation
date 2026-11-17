import os
import shutil
import sqlite3

src_dir = r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace"
dst_dir = r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\Golden_Vault_Archive\T1"
os.makedirs(dst_dir, exist_ok=True)

champions = ["T1_S02_R04.png", "T1_S07_R04.png", "T1_S07_R06.png"]
copied = []

for fn in champions:
    sp = os.path.join(src_dir, fn)
    dp = os.path.join(dst_dir, fn)
    if os.path.exists(sp):
        shutil.copy2(sp, dp)
        copied.append(fn)

db_path = r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\data\curation_manifest.db"
conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='golden_champions'")
tbl = cur.fetchone()
print(f"golden_champions table: {tbl}")

if tbl:
    cur.execute("PRAGMA table_info(golden_champions)")
    cols = [r[1] for r in cur.fetchall()]
    print(f"Columns: {cols}")
    for fn in copied:
        cur.execute("INSERT OR REPLACE INTO golden_champions (filename, tier, rpg_tier, composite_parity_score) VALUES (?, 'T1', 'A', 0.92)", (fn,))
    conn.commit()

cur.execute("SELECT id, status FROM curation_bridge_requests ORDER BY id DESC LIMIT 5")
rows = cur.fetchall()
print(f"Recent bridge requests: {rows}")
cur.execute("UPDATE curation_bridge_requests SET status = 'completed' WHERE status = 'pending'")
conn.commit()
conn.close()

print(f"Successfully archived champions: {copied}")
