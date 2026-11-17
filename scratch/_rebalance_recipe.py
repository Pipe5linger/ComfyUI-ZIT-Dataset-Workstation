import json
p = "data/tier_lora_recipes_phase1.json"
r = json.load(open(p, encoding="utf-8"))
t5 = r.get("tiers", {}).get("T5", {})

# Calibrated Tier 5 LoRA Stack with Facial Parity Anchor
balanced_stack_a = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.60,
        "strength_clip": 0.30,
        "enabled": True,
        "role": "sculpted 24-inch waistline and dramatic feminine hourglass curves"
    },
    {
        "lora": "Body-Age_Slider.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "mature late-30s French-Levantine bone structure and intense gaze"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.25,
        "strength_clip": 0.12,
        "enabled": True,
        "role": "subsurface scattering, authentic epidermal pores, and natural skin tension"
    },
    {
        "lora": "Detailer-Fine_Details.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "facial parity anchor: razor sharpness on hazel eyes, high cheekbones, and lip beauty mark"
    },
    {
        "lora": "Lighting-Low_Key_Moody.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "low-key chiaroscuro shadows carving intimate contours"
    },
    {
        "lora": "XXX-Anatomy_Master_v1.safetensors",
        "strength_model": 0.45,
        "strength_clip": 0.22,
        "enabled": True,
        "role": "calibrated explicit anatomy, manual penetration, and intimate details without facial corruption"
    }
]

balanced_stack_b = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.60,
        "strength_clip": 0.30,
        "enabled": True,
        "role": "sculpted 24-inch waistline and dramatic feminine hourglass curves"
    },
    {
        "lora": "Body-Age_Slider.safetensors",
        "strength_model": 0.18,
        "strength_clip": 0.09,
        "enabled": True,
        "role": "mature late-30s French-Levantine bone structure and intense gaze"
    },
    {
        "lora": "Skin-AntiPlastic_Analog.safetensors",
        "strength_model": 0.25,
        "strength_clip": 0.12,
        "enabled": True,
        "role": "subsurface scattering, authentic epidermal pores, and natural skin tension"
    },
    {
        "lora": "Detailer-Eye_MicroDetail.safetensors",
        "strength_model": 0.16,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "facial parity anchor: limbal ring acuity and captivating hazel-green gaze"
    },
    {
        "lora": "Lighting-Low_Key_Moody.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "low-key chiaroscuro shadows carving intimate contours"
    },
    {
        "lora": "XXX-Mystic_Master.safetensors",
        "strength_model": 0.42,
        "strength_clip": 0.21,
        "enabled": True,
        "role": "calibrated intimate friction, raw carnal moisture, and explicit anatomy"
    }
]

t5["sets"]["set_a"]["loras"] = balanced_stack_a
t5["sets"]["set_a"]["name"] = "Balanced Anatomy & Parity Anchor"
t5["sets"]["set_b"]["loras"] = balanced_stack_b
t5["sets"]["set_b"]["name"] = "Balanced Mystic & Eye Parity Anchor"
if "set_c" in t5["sets"]:
    t5["sets"]["set_c"]["loras"] = balanced_stack_a
    t5["sets"]["set_c"]["name"] = "Balanced Anatomy & Parity Anchor"

t5["loras"] = balanced_stack_a
t5["active_set"] = "set_a"

json.dump(r, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
import shutil
shutil.copy2(p, "D:/AI/Projects/ComfyUI/custom_nodes/ComfyUI-Vespera-ZIT/data/tier_lora_recipes_phase1.json")
print("Saved and synced rebalanced recipe with facial parity anchors!")
