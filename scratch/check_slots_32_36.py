import json

with open('data/zit_t3_poses_525.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for item in data:
    if item.get('global_slot_id') in [32, 36] and item.get('round_number') in [27, 28]:
        print(f"Global Slot {item['global_slot_id']}, Round {item['round_number']}, Name: {item['name']}")
        print("Pose:", item['pose'])
        print("Expression:", item['expression'])
        print("Attire:", item['attire'])
        print("Env:", item['env'])
        print("Optics:", item['optics'])
        print("Lighting:", item['lighting'])
        print("-" * 50)
