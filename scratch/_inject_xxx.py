import json
p = "data/tier_lora_recipes_phase1.json"
r = json.load(open(p, encoding="utf-8"))
t5 = r.get("tiers", {}).get("T5", {})

xxx_lora_a = {
    "lora": "XXX-Anatomy_Master_v1.safetensors",
    "strength_model": 0.28,
    "strength_clip": 0.14,
    "enabled": True,
    "role": "unfiltered anatomical precision, parted contours, and carnal physiology"
}
xxx_lora_b = {
    "lora": "XXX-Mystic_Master.safetensors",
    "strength_model": 0.25,
    "strength_clip": 0.12,
    "enabled": True,
    "role": "explicit intimate styling, wetness, and sensual friction"
}

# Update sets
if "sets" in t5:
    for sk, sval in t5["sets"].items():
        loras = sval.get("loras", [])
        # Remove any existing XXX
        loras = [l for l in loras if not l.get("lora", "").startswith("XXX")]
        if sk == "set_a":
            loras.append(xxx_lora_a)
        elif sk == "set_b":
            loras.append(xxx_lora_b)
        else:
            loras.append(xxx_lora_a)
            loras.append(xxx_lora_b)
        sval["loras"] = loras

# Update active tier loras
active_set = t5.get("active_set", "set_a")
if active_set in t5.get("sets", {}):
    t5["loras"] = t5["sets"][active_set]["loras"]

json.dump(r, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("Successfully injected XXX LoRAs into Tier 5 recipes!")
