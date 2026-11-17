import json

with open("data/characters/vespera_evolved.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Character Name:", data.get("character_name"))
print("Demographics:", data.get("demographics"))
print("Invariant Traits:")
for k, v in data.get("invariant_traits", {}).items():
    print(f"  {k}: {v}")

print("Negative prompt anchor:", data.get("negative_prompt_anchor"))
