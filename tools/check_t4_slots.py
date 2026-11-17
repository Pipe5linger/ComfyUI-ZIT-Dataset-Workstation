import json

with open("data/zit_50_pose_slots.json", "r", encoding="utf-8") as f:
    d = json.load(f)

for tier_name in ["tier4", "tier5"]:
    print(f"\n--- {tier_name.upper()} ---")
    for i, s in enumerate(d.get(tier_name, [])):
        print(f"[{i}] {s.get('name')}:")
        for k in ["pose", "attire", "env", "expression"]:
            val = s.get(k, "")
            if "3B" in val or "3C" in val:
                print(f"   ⚠️ Found 3B/3C in {k}: {val}")
