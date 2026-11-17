import json
from pathlib import Path

p = Path("data/tier_lora_recipes_phase1.json")
with open(p, "r", encoding="utf-8") as f:
    d = json.load(f)

set_a_naturalist = [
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
        "strength_model": 0.30,
        "strength_clip": 0.15,
        "enabled": True,
        "role": "pure biological epidermal micro-pores and natural subsurface scattering"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "razor facial acuity, lip contour, and hairline acutance"
    },
    {
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "candid raw skin fidelity and authentic unedited daylight roll-off"
    }
]

set_b_studio_sculptor = [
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
        "strength_model": 0.30,
        "strength_clip": 0.15,
        "enabled": True,
        "role": "pure biological epidermal micro-pores and natural subsurface scattering"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "razor facial acuity, lip contour, and high-fidelity bone definition"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "crisp hazel-green almond iris clarity and limbal ring definition"
    },
    {
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "classic 45-degree directional Rembrandt key lighting sculpting cheekbones"
    }
]

set_c_minimalist_dermis = [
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
        "role": "pure biological epidermal micro-pores and subsurface scattering without any lighting filters"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "razor facial acuity, lip contour, eyelid creases, and high-fidelity bone definition"
    }
]

t1 = d["tiers"]["T1"]
t1["active_set"] = "set_a"
t1["sets"]["set_a"] = {
    "name": "Set A: The Naturalist (Candid Daylight & Raw Dermis)",
    "loras": set_a_naturalist
}
t1["sets"]["set_b"] = {
    "name": "Set B: The Studio Sculptor (Rembrandt Chiaroscuro)",
    "loras": set_b_studio_sculptor
}
t1["sets"]["set_c"] = {
    "name": "Set C: The Minimalist Dermis (Pure Biological Baseline - Zero Style Bias)",
    "loras": set_c_minimalist_dermis
}
t1["loras"] = set_a_naturalist

with open(p, "w", encoding="utf-8") as f:
    json.dump(d, f, indent=2)

print("Successfully established 3 pure isolated candidate sets for Tier 1 in data/tier_lora_recipes_phase1.json!")
