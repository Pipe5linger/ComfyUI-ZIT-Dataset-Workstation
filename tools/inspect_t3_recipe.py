import json

with open("data/tier_lora_recipes_phase1.json", "r", encoding="utf-8") as f:
    d = json.load(f)

t3 = d["tiers"]["T3"]
print("T3 Name:", t3.get("name"))
print("T3 Active Set:", t3.get("active_set"))
for s_id, s_data in t3.get("sets", {}).items():
    print(f"\nSet {s_id} ({s_data.get('name')}):")
    for l in s_data.get("loras", []):
        print(f"  {l['lora']}: model={l['strength_model']}, clip={l['strength_clip']}")
