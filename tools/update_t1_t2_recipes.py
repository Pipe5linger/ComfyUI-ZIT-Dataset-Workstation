import json

recipe_path = "data/tier_lora_recipes_phase1.json"
with open(recipe_path, "r", encoding="utf-8") as f:
    recipe = json.load(f)

# 1. Update T1
t1_golden_stack = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.75,
        "strength_clip": 0.38,
        "enabled": True,
        "role": "sculpted clavicles, neck fullness, and natural hourglass posture"
    },
    {
        "lora": "Body-Age_Slider.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "mature late-30s facial structure, cheekbone hollows, and knowing gaze"
    },
    {
        "lora": "Skin-Warm_Olive_Tone.safetensors",
        "strength_model": 0.35,
        "strength_clip": 0.18,
        "enabled": True,
        "role": "luminous Mediterranean golden-olive warmth"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.32,
        "strength_clip": 0.16,
        "enabled": True,
        "role": "biological subsurface scattering and epidermal micro-pores"
    },
    {
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "candid raw skin fidelity and authentic unedited daylight roll-off"
    },
    {
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.12,
        "strength_clip": 0.06,
        "enabled": True,
        "role": "subtle directional cheekbone key light without harsh shadows"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "crisp hazel-green almond iris clarity and limbal ring definition"
    }
]

recipe["tiers"]["T1"]["active_set"] = "set_a"
recipe["tiers"]["T1"]["sets"]["set_a"]["name"] = "Consolidated Golden Master"
recipe["tiers"]["T1"]["sets"]["set_a"]["loras"] = t1_golden_stack
recipe["tiers"]["T1"]["loras"] = t1_golden_stack

# 2. Update T2
t2_base = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.90,
        "strength_clip": 0.45,
        "enabled": True,
        "role": "athletic narrow 24-inch waist, bust-hip volume, and voluptuous hourglass silhouette"
    },
    {
        "lora": "Body-Age_Slider.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "inherited late-30s facial maturity and cheekbone hollows in mid-shots"
    },
    {
        "lora": "Skin-Warm_Olive_Tone.safetensors",
        "strength_model": 0.35,
        "strength_clip": 0.18,
        "enabled": True,
        "role": "inherited luminous Mediterranean golden-olive warmth across torso and shoulders"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.30,
        "strength_clip": 0.15,
        "enabled": True,
        "role": "inherited biological subsurface scattering and natural non-CGI dermal texture"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "crisp hazel-green almond eye specularity"
    }
]

# Set A: Hourglass Naturalist (+ Instapic)
t2_set_a = list(t2_base) + [
    {
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.25,
        "strength_clip": 0.12,
        "enabled": True,
        "role": "candid daylight roll-off and raw unretouched anatomical texture"
    }
]

# Set B: Boudoir Sculptor (+ Low Key Moody)
t2_set_b = list(t2_base) + [
    {
        "lora": "Lighting-Low_Key_Moody.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "low-key atmospheric side-lighting carving out waist curves and hip contours"
    }
]

# Set C: Editorial Silhouette (+ Fine Details)
t2_set_c = list(t2_base) + [
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "crisp fabric drape, hair definition, and silhouette sharpness without cosmetics"
    }
]

recipe["tiers"]["T2"]["active_set"] = "set_a"
recipe["tiers"]["T2"]["sets"]["set_a"] = {
    "name": "Hourglass Naturalist",
    "loras": t2_set_a
}
recipe["tiers"]["T2"]["sets"]["set_b"] = {
    "name": "Boudoir Sculptor",
    "loras": t2_set_b
}
recipe["tiers"]["T2"]["sets"]["set_c"] = {
    "name": "Editorial Silhouette",
    "loras": t2_set_c
}
recipe["tiers"]["T2"]["loras"] = t2_set_a

with open(recipe_path, "w", encoding="utf-8") as f:
    json.dump(recipe, f, indent=2)

print("Updated data/tier_lora_recipes_phase1.json successfully!")
