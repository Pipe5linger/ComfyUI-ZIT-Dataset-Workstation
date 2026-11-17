import json

with open('data/zit_t3_poses_525.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for item in data:
    sid = item.get('slot_id') or item.get('slot')
    r = item.get('round') or item.get('iteration')
    if sid in [32, 36] and r in [27, 28]:
        print(f"Slot {sid}, Round {r}:")
        print("Caption:", item.get('caption') or item.get('prompt') or item.get('pose'))
        print("Camera:", item.get('camera'))
        print("Lighting:", item.get('lighting'))
        print("Negative:", item.get('negative_prompt'))
        print("="*60)
