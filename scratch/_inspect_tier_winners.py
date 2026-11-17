import json

r = json.load(open("data/tier_lora_recipes_phase1.json", encoding="utf-8"))

print("=== CURRENT ACTIVE WINNING STACKS PER TIER ===")
for t in ["T1", "T2", "T3", "T4", "T5"]:
    t_cfg = r["tiers"].get(t, {})
    act_set = t_cfg.get("active_set", "set_a")
    set_obj = t_cfg.get("sets", {}).get(act_set, {})
    set_name = set_obj.get("name", "Unknown")
    loras = set_obj.get("loras", t_cfg.get("loras", []))
    print(f"\n👑 {t} CROWNED MASTER SET: [{act_set}] '{set_name}' ({len(loras)} LoRAs):")
    for l in loras:
        print(f"   - {l.get('lora'):<40} | M={l.get('strength_model'):<4} | C={l.get('strength_clip'):<4} | {l.get('role')}")
