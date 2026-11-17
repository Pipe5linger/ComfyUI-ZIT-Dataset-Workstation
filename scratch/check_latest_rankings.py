import json

with open("data/latest_vespera_bridge_request.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("DIRECTOR NOTES:")
print(data.get("director_notes"))
print("="*60)

print("ALL ITEMS:")
for item in data.get("all_items", []):
    print(f"Slot {item.get('slot_id')} | {item.get('filename')} | Tier: [{item.get('rpg_tier')}] | Locked: {item.get('is_locked')} | Note: {item.get('director_note')}")
