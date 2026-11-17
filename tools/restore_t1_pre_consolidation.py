import json
from pathlib import Path

p = Path("data/tier_lora_recipes_phase1.json")
with open(p, "r", encoding="utf-8") as f:
    d = json.load(f)

set_a_original = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.75,
        "strength_clip": 0.38,
        "enabled": True,
        "role": "sculpted clavicles, neck fullness, and natural hourglass posture"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.35,
        "strength_clip": 0.18,
        "enabled": True,
        "role": "biological subsurface scattering, epidermal micro-pores, anti-CGI sheen"
    },
    {
        "lora": "Skin-Warm_Olive_Tone.safetensors",
        "strength_model": 0.35,
        "strength_clip": 0.18,
        "enabled": True,
        "role": "luminous Mediterranean golden-olive warmth"
    },
    {
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.25,
        "strength_clip": 0.12,
        "enabled": True,
        "role": "candid raw skin fidelity and authentic unedited daylight roll-off"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "crisp iris clarity, amber-gold flecks, and natural sclera moisture"
    },
    {
        "lora": "Body-Age_Slider.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "mature late-30s facial bone definition and knowing eye depth"
    }
]

set_b_original = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.75,
        "strength_clip": 0.38,
        "enabled": True,
        "role": "sculpted clavicles and hourglass neck posture"
    },
    {
        "lora": "Skin-Warm_Olive_Tone.safetensors",
        "strength_model": 0.40,
        "strength_clip": 0.20,
        "enabled": True,
        "role": "boosted golden Mediterranean skin warmth"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.30,
        "strength_clip": 0.15,
        "enabled": True,
        "role": "biological epidermal micro-pores"
    },
    {
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "directional key-light sculpting cheekbones at 45-deg angles"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "hazel-green almond iris specularity"
    },
    {
        "lora": "Body-Age_Slider.safetensors",
        "strength_model": 0.22,
        "strength_clip": 0.11,
        "enabled": True,
        "role": "mature facial depth under dramatic chiaroscuro lighting"
    }
]

set_c_original = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.75,
        "strength_clip": 0.38,
        "enabled": True,
        "role": "sculpted clavicles and hourglass neck posture without widening jaw"
    },
    {
        "lora": "Skin-Warm_Olive_Tone.safetensors",
        "strength_model": 0.35,
        "strength_clip": 0.18,
        "enabled": True,
        "role": "luminous Mediterranean skin warmth"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.30,
        "strength_clip": 0.15,
        "enabled": True,
        "role": "natural micro-pore dispersion"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "chiseled facial micro-detail, lip contour, and hairline acutance"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "crisp iris clarity and limbal ring definition"
    },
    {
        "lora": "Body-Age_Slider.safetensors",
        "strength_model": 0.25,
        "strength_clip": 0.12,
        "enabled": True,
        "role": "sophisticated late-30s gravitas and chiseled maturity"
    }
]

t1 = d["tiers"]["T1"]
t1["active_set"] = "set_a"
t1["sets"]["set_a"] = {
    "name": "Voluptuous Naturalist",
    "loras": set_a_original
}
t1["sets"]["set_b"] = {
    "name": "Rembrandt Chiaroscuro",
    "loras": set_b_original
}
t1["sets"]["set_c"] = {
    "name": "Chiseled Micro-Detail",
    "loras": set_c_original
}
t1["loras"] = set_a_original

with open(p, "w", encoding="utf-8") as f:
    json.dump(d, f, indent=2)

print("SUCCESS: Restored Tier 1 to exact pre-consolidation stacks!")
print("Set A: Voluptuous Naturalist (6 LoRAs)")
print("Set B: Rembrandt Chiaroscuro (6 LoRAs)")
print("Set C: Chiseled Micro-Detail (6 LoRAs)")
