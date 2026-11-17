import json

recipe_path = "data/tier_lora_recipes_phase1.json"
with open(recipe_path, "r", encoding="utf-8") as f:
    recipe = json.load(f)

# Refined Tier 2 base with thickened thighs and larger hips/glutes
t2_thicc_base = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.80,
        "strength_clip": 0.40,
        "enabled": True,
        "role": "cinched 24-inch waist, bust-hip volume, and natural feminine hourglass posture"
    },
    {
        "lora": "Body-Thick_Thighs.safetensors",
        "strength_model": 0.35,
        "strength_clip": 0.18,
        "enabled": True,
        "role": "plush full muscular thighs and substantial feminine leg volume"
    },
    {
        "lora": "Body-Hips_Slider.safetensors",
        "strength_model": 0.30,
        "strength_clip": 0.15,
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
        "strength_model": 0.30,
        "strength_clip": 0.15,
        "enabled": True,
        "role": "inherited biological subsurface scattering and natural non-CGI dermal texture"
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
    }
]

recipe["tiers"]["T2"]["active_set"] = "set_a"
recipe["tiers"]["T2"]["sets"]["set_a"] = {
    "name": "Voluptuous Thighs & Curves (Instapic Daylight)",
    "loras": list(t2_thicc_base) + [{
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "candid daylight roll-off and raw unretouched anatomical skin texture"
    }]
}
recipe["tiers"]["T2"]["sets"]["set_b"] = {
    "name": "Boudoir Sculptor (Low-Key Moody Glutes)",
    "loras": list(t2_thicc_base) + [{
        "lora": "Lighting-Low_Key_Moody.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "low-key atmospheric side-lighting carving out waist curves, thighs, and hip contours"
    }]
}
recipe["tiers"]["T2"]["sets"]["set_c"] = {
    "name": "Plush Hourglass (Rembrandt Keylight)",
    "loras": list(t2_thicc_base) + [{
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.12,
        "strength_clip": 0.06,
        "enabled": True,
        "role": "subtle directional lighting across torso, hips, and thighs"
    }]
}
recipe["tiers"]["T2"]["loras"] = recipe["tiers"]["T2"]["sets"]["set_a"]["loras"]

with open(recipe_path, "w", encoding="utf-8") as f:
    json.dump(recipe, f, indent=2)

print("Updated data/tier_lora_recipes_phase1.json with Thick Thighs & Hips Sliders!")
