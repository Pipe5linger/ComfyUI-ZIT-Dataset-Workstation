import json
p = "data/t5_explicit_archetypes_15.json"
d = json.load(open(p, encoding="utf-8"))
d["4"] = "Like a coiled serpent, her spine arcs in a fluid, carnal dance, one leg hooked high behind, hips cocked insolently, hands gripped high above her head against dark stone, body suspended in deep pelvic tension."
json.dump(d, open(p, "w", encoding="utf-8"), indent=2)
print("Updated Slot 5! Current keys:", len(d))
for k, v in sorted(d.items(), key=lambda x: int(x[0])):
    print(f"Slot {int(k)+1:02d}: {v[:85]}...")
