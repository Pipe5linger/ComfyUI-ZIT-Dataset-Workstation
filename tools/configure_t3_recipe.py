import json

recipe_path = "data/tier_lora_recipes_phase1.json"
with open(recipe_path, "r", encoding="utf-8") as f:
    recipe = json.load(f)

# Tier 3 Inherited Base DNA (Face, Age, Clean Dermis, 24-inch Waist, Thick Thighs, 38-inch Hips)
t3_base = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.75,
        "strength_clip": 0.38,
        "enabled": True,
        "role": "preserves dramatic 24-inch waistline and hourglass posture under tailored clothing"
    },
    {
        "lora": "Body-Thick_Thighs.safetensors",
        "strength_model": 0.30,
        "strength_clip": 0.15,
        "enabled": True,
        "role": "preserves plush, powerful thigh volume in tailored trousers, skirts, and dresses"
    },
    {
        "lora": "Body-Hips_Slider.safetensors",
        "strength_model": 0.25,
        "strength_clip": 0.12,
        "enabled": True,
        "role": "preserves wide 38-inch hips and rounded gluteal contours under outerwear"
    },
    {
        "lora": "Body-Age_Slider.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "inherited late-30s French-Levantine bone structure and facial maturity"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.28,
        "strength_clip": 0.14,
        "enabled": True,
        "role": "biological skin texture on exposed neck, hands, and collarbones"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "crisp textile seams, button acutance, fabric weave, and facial sharpness"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.12,
        "strength_clip": 0.06,
        "enabled": True,
        "role": "hazel-green almond eye catchlights at fashion distance"
    }
]

# Set A: Parisian Streetwear & Daylight Drapery
t3_set_a = list(t3_base) + [
    {
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "candid daylight fabric roll-off (leather, trench coats, silk)"
    },
    {
        "lora": "Realism-Kodak_Portra.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "analog color fidelity and authentic textile texture"
    }
]

# Set B: Haute Editorial & Architectural Tailoring
t3_set_b = list(t3_base) + [
    {
        "lora": "Photo-Editorial_Photolab.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "high-fashion editorial finish, crisp tailoring, and blazer drape"
    },
    {
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.12,
        "strength_clip": 0.06,
        "enabled": True,
        "role": "directional studio key light defining fabric folds and silhouette"
    }
]

# Set C: Boudoir Evening & Moody Silk
t3_set_c = list(t3_base) + [
    {
        "lora": "Lighting-Low_Key_Moody.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "atmospheric low-key moody evening light across sheer silk and velvet"
    },
    {
        "lora": "Lighting-Dark_Cinematic.safetensors",
        "strength_model": 0.12,
        "strength_clip": 0.06,
        "enabled": True,
        "role": "cinematic shadow depth and evening color tone"
    }
]

recipe["tiers"]["T3"]["active_set"] = "set_a"
recipe["tiers"]["T3"]["sets"] = {
    "set_a": {
        "name": "Parisian Streetwear & Daylight Drapery",
        "loras": t3_set_a
    },
    "set_b": {
        "name": "Haute Editorial & Architectural Tailoring",
        "loras": t3_set_b
    },
    "set_c": {
        "name": "Boudoir Evening & Moody Silk",
        "loras": t3_set_c
    }
}
recipe["tiers"]["T3"]["loras"] = t3_set_a

with open(recipe_path, "w", encoding="utf-8") as f:
    json.dump(recipe, f, indent=2)

print("Updated data/tier_lora_recipes_phase1.json for Tier 3 successfully!")
