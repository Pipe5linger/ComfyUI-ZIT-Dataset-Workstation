import sqlite3
import json

conn = sqlite3.connect("data/curation_manifest.db")
c = conn.cursor()

print("=== SLOT LOCKS FOR SLOTS 32 & 36 ===")
c.execute("SELECT slot_id, filename, rpg_tier, is_locked, director_note FROM slot_locks WHERE slot_id IN (32, 36)")
for r in c.fetchall():
    print(r)

print("\n=== GOLDEN CHAMPIONS FOR SLOTS 32 & 36 ===")
c.execute("SELECT slot_id, filename, rpg_tier, director_note FROM golden_champions WHERE slot_id IN (32, 36)")
for r in c.fetchall():
    print(r)

conn.close()

with open("data/latest_vespera_bridge_request.json", "r", encoding="utf-8") as f:
    b = json.load(f)

print("\n=== BRIDGE ITEMS WITH S OR A ===")
for item in b.get("all_items", []):
    if item.get("rpg_tier") in ["S", "A"]:
        print(f"Slot {item.get('slot_id')}: {item.get('filename')} [{item.get('rpg_tier')}] - {item.get('director_note')}")
