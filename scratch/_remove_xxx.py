import json
p = "data/tier_lora_recipes_phase1.json"
r = json.load(open(p, encoding="utf-8"))
t5 = r.get("tiers", {}).get("T5", {})

# Remove all XXX LoRAs cleanly from all T5 sets
for sk, sval in t5.get("sets", {}).items():
    sval["loras"] = [l for l in sval.get("loras", []) if not l.get("lora", "").startswith("XXX")]

t5["loras"] = [l for l in t5.get("loras", []) if not l.get("lora", "").startswith("XXX")]

json.dump(r, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
import shutil
shutil.copy2(p, "D:/AI/Projects/ComfyUI/custom_nodes/ComfyUI-Vespera-ZIT/data/tier_lora_recipes_phase1.json")
print("XXX slider cleanly removed from Tier 5!")
for l in t5["loras"]:
    print(f"  - {l['lora']} (M={l['strength_model']})")
