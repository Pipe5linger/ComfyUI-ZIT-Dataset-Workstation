import json
p = "data/tier_lora_recipes_phase1.json"
r = json.load(open(p, encoding="utf-8"))
t5 = r.get("tiers", {}).get("T5", {})

# Lean, high-impact 5-LoRA master stack
lean_stack_a = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.65,
        "strength_clip": 0.32,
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
        "lora": "Lighting-Low_Key_Moody.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "low-key chiaroscuro shadows carving intimate contours"
    },
    {
        "lora": "XXX-Anatomy_Master_v1.safetensors",
        "strength_model": 0.60,
        "strength_clip": 0.30,
        "enabled": True,
        "role": "dominant uninhibited explicit anatomy, manual penetration, and intimate details"
    }
]

lean_stack_b = [
    {
        "lora": "Body-Skinny_Voluptuous_Slider.safetensors",
        "strength_model": 0.65,
        "strength_clip": 0.32,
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
        "lora": "Lighting-Low_Key_Moody.safetensors",
        "strength_model": 0.15,
        "strength_clip": 0.08,
        "enabled": True,
        "role": "low-key chiaroscuro shadows carving intimate contours"
    },
    {
        "lora": "XXX-Mystic_Master.safetensors",
        "strength_model": 0.55,
        "strength_clip": 0.28,
        "enabled": True,
        "role": "dominant intimate friction, raw carnal moisture, and explicit anatomy"
    }
]

if "sets" in t5:
    t5["sets"]["set_a"]["loras"] = lean_stack_a
    t5["sets"]["set_a"]["name"] = "Lean Anatomy Master (High XXX Dominance)"
    t5["sets"]["set_b"]["loras"] = lean_stack_b
    t5["sets"]["set_b"]["name"] = "Lean Mystic Master (High XXX Dominance)"
    if "set_c" in t5["sets"]:
        t5["sets"]["set_c"]["loras"] = lean_stack_a
        t5["sets"]["set_c"]["name"] = "Lean Anatomy Master (High XXX Dominance)"

t5["loras"] = lean_stack_a
t5["active_set"] = "set_a"

json.dump(r, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
import shutil
shutil.copy2(p, "D:/AI/Projects/ComfyUI/custom_nodes/ComfyUI-Vespera-ZIT/data/tier_lora_recipes_phase1.json")
print("Lean 5-LoRA recipe saved and synced!")
