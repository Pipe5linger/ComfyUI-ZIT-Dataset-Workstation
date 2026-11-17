import json

recipe_path = "data/tier_lora_recipes_phase1.json"
with open(recipe_path, "r", encoding="utf-8") as f:
    recipe = json.load(f)

# Consolidated Tier 2 Golden Master (Fusing Set C + Set A + Thick Thighs & Hips)
t2_consolidated = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.75,
        "strength_clip": 0.38,
        "enabled": True,
        "role": "cinched athletic 24-inch waist and feminine ribcage contour"
    },
    {
        "lora": "Body-Thick_Thighs.safetensors",
        "strength_model": 0.32,
        "strength_clip": 0.16,
        "enabled": True,
        "role": "plush full muscular thighs and substantial feminine leg volume"
    },
    {
        "lora": "Body-Hips_Slider.safetensors",
        "strength_model": 0.28,
        "strength_clip": 0.14,
        "enabled": True,
        "role": "wide 38-inch hips, fuller rounded gluteal contours, and plush hip flare"
    },
    {
        "lora": "Body-Age_Slider.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "inherited late-30s facial maturity and cheekbone hollows in mid-shots"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.28,
        "strength_clip": 0.14,
        "enabled": True,
        "role": "pure biological subsurface scattering and natural non-CGI dermal texture"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "razor facial acuity, lip contour, and hairline acutance"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.12,
        "strength_clip": 0.06,
        "enabled": True,
        "role": "crisp hazel-green almond eye specularity"
    },
    {
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "candid daylight roll-off and raw unretouched anatomical skin texture"
    },
    {
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.10,
        "strength_clip": 0.05,
        "enabled": True,
        "role": "delicate directional rim/key lighting defining the waist indentation and gluteal arch"
    }
]

recipe["tiers"]["T2"]["active_set"] = "set_a"
recipe["tiers"]["T2"]["sets"]["set_a"] = {
    "name": "Consolidated Tier 2 Golden Master",
    "loras": t2_consolidated
}
recipe["tiers"]["T2"]["sets"]["set_b"] = {
    "name": "Consolidated Tier 2 Golden Master (Rembrandt Mirror)",
    "loras": t2_consolidated
}
recipe["tiers"]["T2"]["sets"]["set_c"] = {
    "name": "Consolidated Tier 2 Golden Master (Boudoir Mirror)",
    "loras": t2_consolidated
}
recipe["tiers"]["T2"]["loras"] = t2_consolidated

with open(recipe_path, "w", encoding="utf-8") as f:
    json.dump(recipe, f, indent=2)

print("Updated data/tier_lora_recipes_phase1.json with Consolidated Tier 2 Golden Master!")
