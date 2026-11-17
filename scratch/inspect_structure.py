import json

with open('data/zit_t3_poses_525.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("Total items:", len(data))
print("First item keys:", list(data[0].keys()))
print("Sample first item:", json.dumps(data[0], indent=2))

slots = set()
for item in data:
    slots.add(item.get('slot_id', item.get('slot_index', item.get('slot'))))
print("Unique slots in file:", sorted(list(slots)))
