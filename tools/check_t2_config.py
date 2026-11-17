import json

with open("data/tier_lora_recipes_phase1.json", "r", encoding="utf-8") as f:
    d = json.load(f)

t2 = d["tiers"]["T2"]
print("T2 Name:", t2.get("name"))
print("T2 Active Set:", t2.get("active_set"))
for s_id, s_data in t2.get("sets", {}).items():
    print(f"\nSet {s_id} ({s_data.get('name')}):")
    for l in s_data.get("loras", []):
        print(f"  {l['lora']}: model={l['strength_model']}, clip={l['strength_clip']}")
