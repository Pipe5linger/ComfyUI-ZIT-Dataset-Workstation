import json
from pathlib import Path

p = Path("data/tier_lora_recipes_phase1.json")
with open(p, "r", encoding="utf-8") as f:
    d = json.load(f)

t5_master_loras = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.75,
        "strength_clip": 0.38,
        "enabled": True,
        "role": "dramatic 24-inch waistline, defined ribcage, and hourglass curvature in boudoir poses"
    },
    {
        "lora": "Body-Thick_Thighs.safetensors",
        "strength_model": 0.32,
        "strength_clip": 0.16,
        "enabled": True,
        "role": "plush full muscular thighs and sensual leg volume in recumbent/boudoir poses"
    },
    {
        "lora": "Body-Hips_Slider.safetensors",
        "strength_model": 0.28,
        "strength_clip": 0.14,
        "enabled": True,
        "role": "wide 38-inch hips, fuller rounded gluteal contours, and plush pelvic flare"
    },
    {
        "lora": "Body-Age_Slider.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "mature late-30s French-Levantine bone structure and knowing gaze"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.30,
        "strength_clip": 0.15,
        "enabled": True,
        "role": "pure biological epidermal micro-pores and sensual subsurface scattering"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "razor acuity on skin creases, spinal groove, and lip contour"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.12,
        "strength_clip": 0.06,
        "enabled": True,
        "role": "captivating deep hazel-green almond eyes and limbal ring definition"
    },
    {
        "lora": "Lighting-Low_Key_Moody.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "atmospheric low-key moody evening shadows across skin and velvet"
    },
    {
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.10,
        "strength_clip": 0.05,
        "enabled": True,
        "role": "directional rim light carving gluteal arch and spinal contours"
    },
    {
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "candid unedited dermal roll-off and raw anatomical fidelity"
    }
]

t5 = d["tiers"]["T5"]
t5["active_set"] = "set_a"
t5["sets"]["set_a"] = {
    "name": "Consolidated Tier 5 Golden Master (Boudoir Velvet & Chiaroscuro Noir)",
    "loras": t5_master_loras
}
t5["sets"]["set_b"] = {
    "name": "Consolidated Tier 5 Golden Master (Mirror B)",
    "loras": t5_master_loras
}
t5["sets"]["set_c"] = {
    "name": "Consolidated Tier 5 Golden Master (Mirror C)",
    "loras": t5_master_loras
}
t5["loras"] = t5_master_loras

with open(p, "w", encoding="utf-8") as f:
    json.dump(d, f, indent=2)

print("Successfully consolidated Tier 5 Golden Master in data/tier_lora_recipes_phase1.json!")
