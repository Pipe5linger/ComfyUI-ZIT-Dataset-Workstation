import json
import shutil
from pathlib import Path

BASE_DIR = Path(r"d:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation")
VAULT_BASE = BASE_DIR / "Golden_Vault_Archive"
COMFY_NODE_DATA = Path(r"D:\AI\Projects\ComfyUI\custom_nodes\ComfyUI-Vespera-ZIT\data")

RECIPE_PATH = BASE_DIR / "data" / "tier_lora_recipes_phase1.json"
EVOLVED_PATH = BASE_DIR / "data" / "characters" / "vespera_evolved.json"

WINNING_SETS = {
    "T1": {
        "set_id": "set_a",
        "name": "Set C Unified Master: Dermis & Acutance",
        "loras": [
            {"lora": "Body-Skinny_Voluptuous_Slider.safetensors", "strength_model": 0.75, "strength_clip": 0.38, "enabled": True, "role": "sculpted clavicles, neck fullness, and natural hourglass posture"},
            {"lora": "Body-Age_Slider.safetensors", "strength_model": 0.20, "strength_clip": 0.10, "enabled": True, "role": "mature late-30s French-Levantine bone structure and knowing gaze"},
            {"lora": "Skin-AntiPlastic_Analog.safetensors", "strength_model": 0.28, "strength_clip": 0.14, "enabled": True, "role": "calibrated biological micro-pores preserving warm Mediterranean olive undertones"},
            {"lora": "Detailer-Fine_Details.safetensors", "strength_model": 0.18, "strength_clip": 0.09, "enabled": True, "role": "razor acuity on 1mm upper-left lip beauty mark and hazel-green iris striations"}
        ]
    },
    "T2": {
        "set_id": "set_b",
        "name": "Consolidated Tier 2 Golden Master (Rembrandt Mirror)",
        "loras": [
            {"lora": "Body-Skinny_Voluptuous_Slider.safetensors", "strength_model": 0.75, "strength_clip": 0.38, "enabled": True, "role": "sculpted 24-inch waistline, defined ribcage, and hourglass curvature in boudoir poses"},
            {"lora": "Body-Thick_Thighs.safetensors", "strength_model": 0.32, "strength_clip": 0.16, "enabled": True, "role": "plush full muscular thighs and sensual leg volume in recumbent/boudoir poses"},
            {"lora": "Body-Hips_Slider.safetensors", "strength_model": 0.28, "strength_clip": 0.14, "enabled": True, "role": "wide 38-inch hips, fuller rounded gluteal contours, and plush pelvic flare"},
            {"lora": "Body-Age_Slider.safetensors", "strength_model": 0.20, "strength_clip": 0.10, "enabled": True, "role": "mature late-30s French-Levantine bone structure and knowing gaze"},
            {"lora": "Skin-AntiPlastic_Analog.safetensors", "strength_model": 0.28, "strength_clip": 0.14, "enabled": True, "role": "pure biological epidermal micro-pores and sensual subsurface scattering"},
            {"lora": "Detailer-Fine_Details.safetensors", "strength_model": 0.15, "strength_clip": 0.08, "enabled": True, "role": "razor acuity on skin creases, spinal groove, and lip contour"},
            {"lora": "Detailer-Eye_MicroDetail.safetensors", "strength_model": 0.12, "strength_clip": 0.06, "enabled": True, "role": "captivating deep hazel-green almond eyes and limbal ring definition"},
            {"lora": "Realism-Instapic_Natural.safetensors", "strength_model": 0.18, "strength_clip": 0.09, "enabled": True, "role": "candid unedited dermal roll-off and raw anatomical fidelity"},
            {"lora": "Lighting-Rembrandt_Portrait.safetensors", "strength_model": 0.10, "strength_clip": 0.05, "enabled": True, "role": "directional rim light carving gluteal arch and spinal contours"}
        ]
    },
    "T3": {
        "set_id": "set_c",
        "name": "Candid Paris Street Luxe & 35mm Analog Film",
        "loras": [
            {"lora": "Body-Skinny_Voluptuous_Slider.safetensors", "strength_model": 0.55, "strength_clip": 0.28, "enabled": True, "role": "preserves dramatic 24-inch waistline and hourglass posture under tailored clothing"},
            {"lora": "Body-Thick_Thighs.safetensors", "strength_model": 0.35, "strength_clip": 0.18, "enabled": True, "role": "preserves plush, powerful thigh volume in tailored trousers, skirts, and dresses"},
            {"lora": "Body-Hips_Slider.safetensors", "strength_model": 0.30, "strength_clip": 0.15, "enabled": True, "role": "preserves wide 38-inch hips and rounded gluteal contours under outerwear"},
            {"lora": "Body-Age_Slider.safetensors", "strength_model": 0.20, "strength_clip": 0.10, "enabled": True, "role": "inherited late-30s French-Levantine bone structure and facial maturity"},
            {"lora": "Skin-AntiPlastic_Analog.safetensors", "strength_model": 0.24, "strength_clip": 0.12, "enabled": True, "role": "biological skin texture on exposed neck, hands, and collarbones"},
            {"lora": "Photo-Candid_Street.safetensors", "strength_model": 0.18, "strength_clip": 0.09, "enabled": True, "role": "candid high-fashion street luxury drapery, moving fabric micro-acutance"},
            {"lora": "Realism-Kodak_Portra.safetensors", "strength_model": 0.16, "strength_clip": 0.08, "enabled": True, "role": "authentic film grain, rich natural colors, and fine skin tone roll-off"},
            {"lora": "Photo-35mm_Analog_Film.safetensors", "strength_model": 0.12, "strength_clip": 0.06, "enabled": True, "role": "subtle optical halation and tactile material texture across textiles"},
            {"lora": "Detailer-Detail_Daemon.safetensors", "strength_model": 0.14, "strength_clip": 0.07, "enabled": True, "role": "high-frequency weave acutance on cashmere, denim, and silks"},
            {"lora": "Detailer-Eye_MicroDetail.safetensors", "strength_model": 0.12, "strength_clip": 0.06, "enabled": True, "role": "almond iris striations through natural daylight catchlights"}
        ]
    },
    "T4": {
        "set_id": "set_b",
        "name": "Consolidated Tier 4 Golden Master (Mirror B)",
        "loras": [
            {"lora": "Body-Skinny_Voluptuous_Slider.safetensors", "strength_model": 0.75, "strength_clip": 0.38, "enabled": True, "role": "preserves dramatic 24-inch waistline and hourglass posture during kinetic motion"},
            {"lora": "Body-Thick_Thighs.safetensors", "strength_model": 0.32, "strength_clip": 0.16, "enabled": True, "role": "powerful athletic leg tone and gluteal balance in full-length perspective"},
            {"lora": "Body-Hips_Slider.safetensors", "strength_model": 0.28, "strength_clip": 0.14, "enabled": True, "role": "wide 38-inch hips and rounded contours anchored in environmental space"},
            {"lora": "Body-Age_Slider.safetensors", "strength_model": 0.20, "strength_clip": 0.10, "enabled": True, "role": "mature late-30s French-Levantine bone structure and knowing gaze"},
            {"lora": "Skin-AntiPlastic_Analog.safetensors", "strength_model": 0.28, "strength_clip": 0.14, "enabled": True, "role": "pure biological epidermal micro-pores across full-body scale"},
            {"lora": "Detailer-Fine_Details.safetensors", "strength_model": 0.15, "strength_clip": 0.08, "enabled": True, "role": "distant facial acuity, beauty mark retention, and limb contour definition"},
            {"lora": "Detailer-Eye_MicroDetail.safetensors", "strength_model": 0.12, "strength_clip": 0.06, "enabled": True, "role": "captivating deep hazel-green almond eyes resolved in wide-angle framing"},
            {"lora": "Fashion-Editorial.safetensors", "strength_model": 0.18, "strength_clip": 0.09, "enabled": True, "role": "spatial depth, full-body silhouette separation, and architectural drape"},
            {"lora": "Realism-Instapic_Natural.safetensors", "strength_model": 0.18, "strength_clip": 0.09, "enabled": True, "role": "candid depth-of-field roll-off and environmental clarity"},
            {"lora": "Lighting-Rembrandt_Portrait.safetensors", "strength_model": 0.10, "strength_clip": 0.05, "enabled": True, "role": "dynamic directional light wrap across walking and moving poses"}
        ]
    },
    "T5": {
        "set_id": "set_c",
        "name": "Balanced Anatomy & Parity Anchor",
        "loras": [
            {"lora": "Body-Skinny_Voluptuous_Slider.safetensors", "strength_model": 0.60, "strength_clip": 0.30, "enabled": True, "role": "sculpted 24-inch waistline and dramatic feminine hourglass curves"},
            {"lora": "Body-Age_Slider.safetensors", "strength_model": 0.18, "strength_clip": 0.09, "enabled": True, "role": "mature late-30s French-Levantine bone structure and intense gaze"},
            {"lora": "Skin-AntiPlastic_Analog.safetensors", "strength_model": 0.25, "strength_clip": 0.12, "enabled": True, "role": "subsurface scattering, authentic epidermal pores, and natural skin tension"},
            {"lora": "Detailer-Fine_Details.safetensors", "strength_model": 0.18, "strength_clip": 0.09, "enabled": True, "role": "facial parity anchor: razor sharpness on hazel eyes, high cheekbones, and lip beauty mark"},
            {"lora": "Lighting-Low_Key_Moody.safetensors", "strength_model": 0.15, "strength_clip": 0.08, "enabled": True, "role": "low-key chiaroscuro shadows carving intimate contours"}
        ]
    }
}

print("=== Committing Crowned Golden Recipes to Golden Vault Archive & Master Stacks ===")

# 1. Update Golden Vault Archive with golden_recipe.json for every tier
for tier, win in WINNING_SETS.items():
    t_vault = VAULT_BASE / tier
    t_vault.mkdir(parents=True, exist_ok=True)
    recipe_file = t_vault / "golden_recipe.json"
    
    payload = {
        "tier": tier,
        "winning_set_id": win["set_id"],
        "winning_set_name": win["name"],
        "crowned_formula": "Winner = argmax(S + A)",
        "loras": win["loras"]
    }
    recipe_file.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  🏆 Locked: {recipe_file}")

# 2. Update tier_lora_recipes_phase1.json so ComfyUI automatically runs the winning set for each tier
if RECIPE_PATH.exists():
    recipe_data = json.loads(RECIPE_PATH.read_text(encoding="utf-8"))
    for tier, win in WINNING_SETS.items():
        if tier in recipe_data.get("tiers", {}):
            t_data = recipe_data["tiers"][tier]
            t_data["active_set"] = win["set_id"]
            # Mirror the winning stack to all sub-sets so auto-cycling ALWAYS fires the crowned champion stack!
            for sk in t_data.get("sets", {}):
                t_data["sets"][sk]["loras"] = win["loras"]
                t_data["sets"][sk]["name"] = win["name"]
            t_data["loras"] = win["loras"]
            
    RECIPE_PATH.write_text(json.dumps(recipe_data, indent=2, ensure_ascii=False), encoding="utf-8")
    shutil.copy2(RECIPE_PATH, COMFY_NODE_DATA / "tier_lora_recipes_phase1.json")
    print(f"\n  ✅ Updated Master LoRA Recipe & Mirrored to ComfyUI node data!")

# 3. Commit to character evolution sheet
if EVOLVED_PATH.exists():
    evolved = json.loads(EVOLVED_PATH.read_text(encoding="utf-8"))
    evolved["crowned_golden_recipes"] = WINNING_SETS
    EVOLVED_PATH.write_text(json.dumps(evolved, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  ✅ Committed Crowned Golden Recipes into {EVOLVED_PATH.name}!")

print("\n🎉 ALL 5 TIERS LOCKED AS OFFICIALLY CROWNED GOLDEN RECIPES!")
