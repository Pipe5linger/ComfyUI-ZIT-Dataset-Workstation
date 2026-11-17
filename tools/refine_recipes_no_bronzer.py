import json

recipe_path = "data/tier_lora_recipes_phase1.json"
with open(recipe_path, "r", encoding="utf-8") as f:
    recipe = json.load(f)

# Refined Consolidated Golden Master for T1 (Olive Tone purged, Fine Details injected)
t1_refined_stack = [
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
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.32,
        "strength_clip": 0.16,
        "enabled": True,
        "role": "pure biological epidermal micro-pores and subsurface scattering (zero artificial orange bronzer)"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "razor facial acuity, lip contour, eyelid creases, and high-fidelity bone definition"
    },
    {
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "candid raw skin fidelity and authentic unedited daylight roll-off"
    },
    {
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.10,
        "strength_clip": 0.05,
        "enabled": True,
        "role": "delicate directional cheekbone key light without harsh dark shadow cast"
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
recipe["tiers"]["T1"]["sets"]["set_a"]["name"] = "Consolidated Golden Master (v2 - Clean Dermis)"
recipe["tiers"]["T1"]["sets"]["set_a"]["loras"] = t1_refined_stack

# Also set set_b and set_c to inherit or mirror for total consistency
recipe["tiers"]["T1"]["sets"]["set_b"]["name"] = "Rembrandt Chiaroscuro (Clean Dermis)"
recipe["tiers"]["T1"]["sets"]["set_b"]["loras"] = [l for l in t1_refined_stack if l["lora"] != "Lighting-Rembrandt_Portrait.safetensors"] + [
    {
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "moderate directional key-light sculpting cheekbones at 45-deg angles"
    }
]

recipe["tiers"]["T1"]["sets"]["set_c"]["name"] = "Chiseled Micro-Detail (Clean Dermis)"
recipe["tiers"]["T1"]["sets"]["set_c"]["loras"] = [l for l in t1_refined_stack if l["lora"] != "Lighting-Rembrandt_Portrait.safetensors"]

recipe["tiers"]["T1"]["loras"] = t1_refined_stack

# 2. Refine Tier 2 (Purge Olive Tone, inherit Fine Details and Clean Dermis)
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
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.30,
        "strength_clip": 0.15,
        "enabled": True,
        "role": "inherited biological subsurface scattering and natural non-CGI dermal texture"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "razor facial acuity, lip contour, and hairline acutance"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "crisp hazel-green almond eye specularity"
    }
]

recipe["tiers"]["T2"]["active_set"] = "set_a"
recipe["tiers"]["T2"]["sets"]["set_a"] = {
    "name": "Hourglass Naturalist (Clean Dermis)",
    "loras": list(t2_base) + [{
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.25,
        "strength_clip": 0.12,
        "enabled": True,
        "role": "candid daylight roll-off and raw unretouched anatomical texture"
    }]
}
recipe["tiers"]["T2"]["sets"]["set_b"] = {
    "name": "Boudoir Sculptor (Clean Dermis)",
    "loras": list(t2_base) + [{
        "lora": "Lighting-Low_Key_Moody.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "low-key atmospheric side-lighting carving out waist curves and hip contours"
    }]
}
recipe["tiers"]["T2"]["sets"]["set_c"] = {
    "name": "Editorial Silhouette (Clean Dermis)",
    "loras": list(t2_base) + [{
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.12,
        "strength_clip": 0.06,
        "enabled": True,
        "role": "subtle directional lighting across torso"
    }]
}
recipe["tiers"]["T2"]["loras"] = recipe["tiers"]["T2"]["sets"]["set_a"]["loras"]

with open(recipe_path, "w", encoding="utf-8") as f:
    json.dump(recipe, f, indent=2)

print("Updated data/tier_lora_recipes_phase1.json successfully without olive bronzer!")
