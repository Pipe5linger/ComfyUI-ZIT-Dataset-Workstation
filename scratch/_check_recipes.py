import json
with open('data/tier_lora_recipes_phase1.json', 'r') as f:
    d = json.load(f)
print("T1 keys / data:", json.dumps(d.get('tiers', {}).get('T1', {}), indent=2)[:1000])
