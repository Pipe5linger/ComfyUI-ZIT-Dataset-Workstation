import json
with open('data/tier_lora_recipes_phase1.json', 'r') as f:
    d = json.load(f)
t1 = d.get('tiers', {}).get('T1', {})
print("active_set:", t1.get('active_set'))
for sk, sv in t1.get('sets', {}).items():
    print(f"Set '{sk}': {sv.get('name')}")
    for l in sv.get('loras', []):
        print(f"   {l.get('lora')}: sm={l.get('strength_model')}, sc={l.get('strength_clip')}")
