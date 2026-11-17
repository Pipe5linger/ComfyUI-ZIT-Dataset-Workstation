import json
r = json.load(open("data/tier_lora_recipes_phase1.json", encoding="utf-8"))
t5_loras = r.get("tiers", {}).get("T5", {}).get("sets", {}).get("set_a", {}).get("loras", [])
print(f"Total LoRAs in active T5 stack: {len(t5_loras)}")
sum_m = sum(l.get("strength_model", 0) for l in t5_loras)
sum_c = sum(l.get("strength_clip", 0) for l in t5_loras)
print(f"Total Cumulative Strength: Model={sum_m:.2f}, CLIP={sum_c:.2f}\n")
for l in t5_loras:
    print(f"  {l.get('lora'):<42} | M={l.get('strength_model'):.2f} | C={l.get('strength_clip'):.2f}")
