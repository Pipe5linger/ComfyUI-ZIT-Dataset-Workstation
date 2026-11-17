import json
import re

# 1. Update vespera.json and vespera_evolved.json
for json_path in ["data/characters/vespera.json", "data/characters/vespera_evolved.json"]:
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    # Demographics
    data.setdefault("demographics", {})["heritage"] = "French-Levantine and Southern European Mediterranean"
    data["demographics"]["age"] = "late 30s"
    
    # Invariant traits
    inv = data.setdefault("invariant_traits", {})
    inv["facial_structure"] = "sculpted French-Levantine facial structure with high cheekbones, subtle cheek hollows, chiseled heart-oval jawline, elegant soft-tapered button nose with delicate narrow bridge"
    inv["hair_base"] = "voluminous Mediterranean jet-black glossy spiral ringlets and defined corkscrew curls with fine interwoven electric-indigo highlights cascading naturally without bangs, framing face"
    inv["skin"] = "authentic luminous fair-to-neutral Mediterranean olive complexion, visible epidermal micro-pores, natural dermal micro-texture, subtle subcutaneous warmth, clean shadow roll-off, zero plastic CGI smoothing"
    
    # Hair arrangements
    hair_arr = data.get("variable_hair_arrangements", [])
    new_hair_arr = []
    for h in hair_arr:
        new_hair_arr.append(h.replace("3B/3C spiral corkscrew curls", "Mediterranean spiral ringlets and defined corkscrew curls").replace("3B/3C", "Mediterranean spiral"))
    data["variable_hair_arrangements"] = new_hair_arr
    
    # Negative prompt anchor
    neg = data.get("negative_prompt_anchor", "")
    neg_additions = ", broad flat nose bridge, flared nostrils, afro-textured hair, dreadlocks, cornrows, incorrect ethnic drift, overly bronzed skin"
    if "broad flat nose bridge" not in neg:
        neg = neg + neg_additions
    data["negative_prompt_anchor"] = neg
    
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Patched {json_path} successfully!")

# 2. Update zit_character_profile_node.py fallback strings
node_path = "zit_character_profile_node.py"
with open(node_path, "r", encoding="utf-8") as f:
    node_text = f.read()

node_text = node_text.replace(
    'voluminous jet-black 3B/3C spiral corkscrew curls',
    'voluminous Mediterranean jet-black glossy spiral ringlets and defined corkscrew curls'
)
node_text = node_text.replace(
    'sculpted facial structure with high cheekbones, subtle cheek hollows, chiseled heart-oval jawline, soft-tapered button nose',
    'sculpted French-Levantine facial structure with high cheekbones, subtle cheek hollows, chiseled heart-oval jawline, elegant soft-tapered button nose with delicate narrow bridge'
)

with open(node_path, "w", encoding="utf-8") as f:
    f.write(node_text)
print("Patched zit_character_profile_node.py successfully!")
