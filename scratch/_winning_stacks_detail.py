import json
r = json.load(open("data/tier_lora_recipes_phase1.json", encoding="utf-8"))
print("=== ACTIVE RECIPE DEFINITIONS FOR WINNING SETS ===")
winners = {
    "T1": "set_a", # Set C Unified Master in Set A slot
    "T2": "set_b",
    "T3": "set_c", # or active stack
    "T4": "set_b",
    "T5": "set_c"  # Lean Anatomy Master
}
for t, w in winners.items():
    t_cfg = r["tiers"][t]
    s_cfg = t_cfg["sets"].get(w, t_cfg["sets"].get("set_a", {}))
    print(f"\n[{t}] Winning Set: '{w}' ({s_cfg.get('name')})")
    for lora in s_cfg.get("loras", []):
        print(f"  - {lora.get('lora'):<42} | M={lora.get('strength_model'):.2f} | C={lora.get('strength_clip'):.2f}")
