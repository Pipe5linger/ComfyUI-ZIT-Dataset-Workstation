import json
from pathlib import Path

recipe_path = Path("data/tier_lora_recipes_phase1.json")
with open(recipe_path, "r", encoding="utf-8") as f:
    data = json.load(f)

# Consolidated Tier 3 Golden Master LoRAs
t3_master_loras = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.75,
        "strength_clip": 0.38,
        "enabled": True,
        "role": "preserves dramatic 24-inch waistline and hourglass posture under tailored clothing"
    },
    {
        "lora": "Body-Thick_Thighs.safetensors",
        "strength_model": 0.32,
        "strength_clip": 0.16,
        "enabled": True,
        "role": "preserves plush, powerful thigh volume in tailored trousers, skirts, and dresses"
    },
    {
        "lora": "Body-Hips_Slider.safetensors",
        "strength_model": 0.28,
        "strength_clip": 0.14,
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
    },
    {
        "lora": "Fashion-Editorial.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "high-fashion editorial drape, tailored silhouette, and textile acutance"
    },
    {
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "candid daylight fabric roll-off and natural lighting fidelity"
    },
    {
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.10,
        "strength_clip": 0.05,
        "enabled": True,
        "role": "directional studio key light defining fabric folds and silhouette"
    }
]

# Update T3 in recipe
data["tiers"]["T3"]["active_set"] = "set_a"
data["tiers"]["T3"]["loras"] = t3_master_loras
data["tiers"]["T3"]["sets"]["set_a"]["name"] = "Consolidated Tier 3 Golden Master (Haute Editorial & Daylight Drapery)"
data["tiers"]["T3"]["sets"]["set_a"]["loras"] = t3_master_loras

# Also calibrate Tier 4 to inherit the core biometric DNA
t4_inherited_base = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.75,
        "strength_clip": 0.38,
        "enabled": True,
        "role": "cinched athletic 24-inch waist and feminine ribcage contour in full-body shots"
    },
    {
        "lora": "Body-Thick_Thighs.safetensors",
        "strength_model": 0.32,
        "strength_clip": 0.16,
        "enabled": True,
        "role": "plush full muscular thighs and substantial feminine leg volume from head to toe"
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
        "role": "inherited late-30s facial maturity and cheekbone hollows at full distance"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.28,
        "strength_clip": 0.14,
        "enabled": True,
        "role": "biological skin texture and anti-plastic subsurface scattering"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "razor facial acuity, footwear acutance, and clothing edge clarity"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.12,
        "strength_clip": 0.06,
        "enabled": True,
        "role": "crisp hazel-green almond eye catchlights"
    }
]

# Set A for Tier 4: Dynamic Parisian Boulevard (Instapic + Rembrandt)
data["tiers"]["T4"]["sets"]["set_a"] = {
    "name": "Dynamic Parisian Boulevard (Natural Motion & Depth)",
    "loras": t4_inherited_base + [
        {
            "lora": "Realism-Instapic_Natural.safetensors",
            "strength_model": 0.20,
            "strength_clip": 0.10,
            "enabled": True,
            "role": "candid street depth and motion daylight roll-off"
        },
        {
            "lora": "Lighting-Rembrandt_Portrait.safetensors",
            "strength_model": 0.10,
            "strength_clip": 0.05,
            "enabled": True,
            "role": "directional rim light separating subject from background architecture"
        }
    ]
}

# Set B for Tier 4: Haute Kinetic Editorial (Editorial + Kodak Portra)
data["tiers"]["T4"]["sets"]["set_b"] = {
    "name": "Haute Kinetic Editorial (Architectural Depth)",
    "loras": t4_inherited_base + [
        {
            "lora": "Fashion-Editorial.safetensors",
            "strength_model": 0.20,
            "strength_clip": 0.10,
            "enabled": True,
            "role": "architectural poise, structural clothing drape, and editorial acutance"
        },
        {
            "lora": "Realism-Kodak_Portra.safetensors",
            "strength_model": 0.15,
            "strength_clip": 0.08,
            "enabled": True,
            "role": "analog film depth and natural pavement/architectural color fidelity"
        }
    ]
}

# Set C for Tier 4: Twilight Seine Promenade (Low-Key Moody + Dark Cinematic)
data["tiers"]["T4"]["sets"]["set_c"] = {
    "name": "Twilight Seine Promenade (Moody Evening Motion)",
    "loras": t4_inherited_base + [
        {
            "lora": "Lighting-Low_Key_Moody.safetensors",
            "strength_model": 0.18,
            "strength_clip": 0.09,
            "enabled": True,
            "role": "atmospheric Parisian evening streetlights and moody shadows"
        },
        {
            "lora": "Lighting-Dark_Cinematic.safetensors",
            "strength_model": 0.12,
            "strength_clip": 0.06,
            "enabled": True,
            "role": "cinematic contrast and rich cobblestone specular highlights"
        }
    ]
}
data["tiers"]["T4"]["active_set"] = "set_a"
data["tiers"]["T4"]["loras"] = data["tiers"]["T4"]["sets"]["set_a"]["loras"]

with open(recipe_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

print("Successfully consolidated Tier 3 and calibrated Tier 4 inheritance in data/tier_lora_recipes_phase1.json!")
