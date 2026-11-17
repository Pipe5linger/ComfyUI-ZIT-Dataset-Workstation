import sqlite3
import json

with open("data/latest_vespera_bridge_request.json", "r", encoding="utf-8") as f:
    bridge = json.load(f)

conn = sqlite3.connect("data/curation_manifest.db")
c = conn.cursor()

# Check what's in slot_locks
print("Current Slot Locks in DB:")
c.execute("SELECT slot_id, filename, rpg_tier, director_note FROM slot_locks WHERE tier='T3' AND slot_id IN (32, 36)")
for r in c.fetchall():
    print(r)

conn.close()
