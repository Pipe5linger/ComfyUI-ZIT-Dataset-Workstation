import json
from pathlib import Path

p = Path("data/tier_lora_recipes_phase1.json")
with open(p, "r", encoding="utf-8") as f:
    d = json.load(f)

t4_master_loras = [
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
        "role": "wide 38-inch hips, fuller rounded gluteal contours, and plush hip flare in dynamic motion"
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
        "role": "crisp hazel-green almond eye catchlights at full-body distance"
    },
    {
        "lora": "Fashion-Editorial.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "architectural poise, structural clothing drape, and editorial acutance in motion"
    },
    {
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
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

t4 = d["tiers"]["T4"]
t4["active_set"] = "set_a"
t4["sets"]["set_a"] = {
    "name": "Consolidated Tier 4 Golden Master (Kinetic Editorial & Natural Depth)",
    "loras": t4_master_loras
}
t4["sets"]["set_b"] = {
    "name": "Consolidated Tier 4 Golden Master (Mirror B)",
    "loras": t4_master_loras
}
t4["sets"]["set_c"] = {
    "name": "Consolidated Tier 4 Golden Master (Mirror C)",
    "loras": t4_master_loras
}
t4["loras"] = t4_master_loras

# Now calibrate Tier 5 to inherit our golden master DNA!
# Tier 5: Explicit After-Hours & Boudoir
# Needs: Skinny Voluptuous 0.75, Thick Thighs 0.32, Hips 0.28, Age 0.20, Anti-Plastic 0.28, Fine Details 0.15, Eye MicroDetail 0.12
# + Boudoir / Low-Key Lighting / Dark Cinematic
t5_inherited_base = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.75,
        "strength_clip": 0.38,
        "enabled": True,
        "role": "dramatic 24-inch waistline, defined ribcage, and hourglass curvature"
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
    }
]

# Set A for Tier 5: Intimate Boudoir Velvet (Low-Key Moody + Rembrandt key)
t5_set_a = t5_inherited_base + [
    {
        "lora": "Lighting-Low_Key_Moody.safetensors",
        "strength_model": 0.20,
        "strength_clip": 0.10,
        "enabled": True,
        "role": "atmospheric low-key moody evening shadows across skin and velvet"
    },
    {
        "lora": "Lighting-Rembrandt_Portrait.safetensors",
        "strength_model": 0.12,
        "strength_clip": 0.06,
        "enabled": True,
        "role": "directional rim light carving gluteal arch and spinal contours"
    }
]

# Set B for Tier 5: Dark Cinematic Noir (Dark Cinematic + Instapic Natural)
t5_set_b = t5_inherited_base + [
    {
        "lora": "Lighting-Dark_Cinematic.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "deep rich shadows and cinematic chiaroscuro tone"
    },
    {
        "lora": "Realism-Instapic_Natural.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "candid unedited dermal roll-off and raw anatomical fidelity"
    }
]

# Set C for Tier 5: Midnight Silk & Chiaroscuro (Aurora Glow + Kodak Portra)
t5_set_c = t5_inherited_base + [
    {
        "lora": "Lighting-Aurora_Glow.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "delicate specular sheen and soft bedroom ambient glow"
    },
    {
        "lora": "Realism-Kodak_Portra.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "analog warm skin roll-off and authentic bedsheet/silk texture"
    }
]

t5 = d["tiers"]["T5"]
t5["active_set"] = "set_a"
t5["sets"]["set_a"] = {"name": "Intimate Boudoir Velvet (Chiaroscuro & Low-Key)", "loras": t5_set_a}
t5["sets"]["set_b"] = {"name": "Dark Cinematic Noir (Raw Anatomy & Deep Shadows)", "loras": t5_set_b}
t5["sets"]["set_c"] = {"name": "Midnight Silk & Chiaroscuro (Ambient Sheen)", "loras": t5_set_c}
t5["loras"] = t5_set_a

with open(p, "w", encoding="utf-8") as f:
    json.dump(d, f, indent=2)

print("Successfully consolidated Tier 4 and pre-calibrated Tier 5 Boudoir Suite in data/tier_lora_recipes_phase1.json!")
