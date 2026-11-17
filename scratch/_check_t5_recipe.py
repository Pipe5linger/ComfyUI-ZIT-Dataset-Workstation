import json
r = json.load(open("data/tier_lora_recipes_phase1.json", encoding="utf-8"))
t5 = r.get("tiers", {}).get("T5", {})
print("T5 Active Set:", t5.get("active_set"))
print("T5 Sets:")
for k, v in t5.get("sets", {}).items():
    print(f"  {k} ({v.get('name')}):")
    for lora in v.get("loras", []):
        print(f"    - {lora.get('lora')} (M={lora.get('strength_model')}, C={lora.get('strength_clip')}, Enabled={lora.get('enabled')})")
