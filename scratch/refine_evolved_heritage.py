import json

evolved_path = "data/characters/vespera_evolved.json"
with open(evolved_path, "r", encoding="utf-8") as f:
    evolved = json.load(f)

evolved["invariant_traits"]["facial_structure"] = (
    "sculpted French-European and Levantine facial structure with proportional feminine facial width, "
    "full high cheekbones, soft rounded feminine jawline, balanced heart-shaped face, "
    "elegant soft-tapered button nose with delicate narrow nose bridge"
)

with open(evolved_path, "w", encoding="utf-8") as f:
    json.dump(evolved, f, indent=2, ensure_ascii=False)

print("Updated vespera_evolved.json with French-European + delicate narrow nose bridge anchor.")
