import sqlite3
from pathlib import Path

WORKSPACE_DIR = Path("D:/AI/Projects/ComfyUI/output/ZIT_Phase1_Workspace")
VAULT_T3 = WORKSPACE_DIR / "Golden_Vault_Archive" / "T3"

print("Files in WORKSPACE_DIR matching R408 or R399:")
for f in WORKSPACE_DIR.glob("*R408*"):
    print(" ", f.name)
for f in WORKSPACE_DIR.glob("*R399*"):
    print(" ", f.name)

print("\nFiles in VAULT_T3:")
for f in sorted(VAULT_T3.glob("*.png")):
    print(" ", f.name)

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()
print("\nGolden champions in DB for T3:")
cur.execute("SELECT slot_id, filename, rpg_tier, dermal_pore_score, rg_color_ratio FROM golden_champions WHERE tier='T3' ORDER BY slot_id")
for r in cur.fetchall():
    print(" ", r)
conn.close()
