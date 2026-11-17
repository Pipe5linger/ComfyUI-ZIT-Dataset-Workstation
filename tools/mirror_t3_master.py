import json
from pathlib import Path

p = Path("data/tier_lora_recipes_phase1.json")
with open(p, "r", encoding="utf-8") as f:
    d = json.load(f)

t3 = d["tiers"]["T3"]
master_loras = t3["sets"]["set_a"]["loras"]

t3["sets"]["set_b"] = {
    "name": "Consolidated Tier 3 Golden Master (Mirror B)",
    "loras": master_loras
}
t3["sets"]["set_c"] = {
    "name": "Consolidated Tier 3 Golden Master (Mirror C)",
    "loras": master_loras
}
t3["loras"] = master_loras
t3["active_set"] = "set_a"

with open(p, "w", encoding="utf-8") as f:
    json.dump(d, f, indent=2)

print("T3 sets mirrored and locked to Consolidated Tier 3 Golden Master!")
