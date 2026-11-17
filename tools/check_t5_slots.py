import json

with open("data/zit_50_pose_slots.json", "r", encoding="utf-8") as f:
    d = json.load(f)

t5_slots = d.get("tier5", [])
print(f"Total Tier 5 slots in zit_50_pose_slots.json: {len(t5_slots)}")
for i, s in enumerate(t5_slots):
    print(f"Slot {50 + i}: {s.get('name')} | Pose: {s.get('pose')[:60]}... | Attire: {s.get('attire')[:60]}...")
