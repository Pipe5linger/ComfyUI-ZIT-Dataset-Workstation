"""
Node    : ZITCharacterProfileNode
Package : ComfyUI-Vespera-ZIT (v2.0 Core)
Purpose : Enforces mathematical separation of Invariant Identity from Forbidden Drift.
          Emits structured CHARACTER_PROFILE containing invariant biometrics, default bare states,
          and regex patterns for downstream dual-output compilation.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any

CHARACTER_DATA_DIR = Path(__file__).resolve().parent / "data" / "characters"

class ZITCharacterProfileNode:
    PHASE_MODES = [
        "Phase 1: Full Biometric Injection (Foundation)",
        "Phase 2/3: Trigger + Reinforce (Locked LoRA Active)",
        "Strict Benchmark: Trigger Only"
    ]

    @classmethod
    def INPUT_TYPES(cls):
        presets = ["Vespera"]
        if CHARACTER_DATA_DIR.exists():
            custom = [f.stem for f in CHARACTER_DATA_DIR.glob("*.json") if f.stem.lower() != "vespera"]
            presets.extend(custom)
        presets.append("Custom Override")

        return {
            "required": {
                "character_preset": (presets, {"default": "Vespera"}),
                "phase_mode": (cls.PHASE_MODES, {"default": "Phase 1: Full Biometric Injection (Foundation)"}),
            },
            "optional": {
                "custom_json_path": ("STRING", {"default": "", "multiline": False}),
                "custom_biometric_override": ("STRING", {"default": "", "multiline": True}),
            }
        }

    RETURN_TYPES = ("CHARACTER_PROFILE", "STRING", "STRING")
    RETURN_NAMES = ("character_profile", "trigger_word", "profile_summary")
    FUNCTION = "build_profile"
    CATEGORY = "Vespera Dataset Suite/v2 Core"

    def build_profile(
        self,
        character_preset: str,
        phase_mode: str,
        custom_json_path: str = "",
        custom_biometric_override: str = ""
    ):
        profile_data = {}
        # 1. Resolve JSON source
        if custom_json_path and os.path.exists(custom_json_path):
            with open(custom_json_path, "r", encoding="utf-8") as f:
                profile_data = json.load(f)
        else:
            evolved_file = CHARACTER_DATA_DIR / f"{character_preset.lower()}_evolved.json"
            preset_file = CHARACTER_DATA_DIR / f"{character_preset.lower()}.json"
            target_file = evolved_file if evolved_file.exists() else preset_file
            if target_file.exists():
                with open(target_file, "r", encoding="utf-8") as f:
                    profile_data = json.load(f)
            else:
                # Built-in fallback for Vespera if file missing
                profile_data = {
                    "character_name": "Vespera",
                    "trigger_word": "vespera",
                    "demographics": {"age": "late 30s", "height": "5'5\"", "heritage": "French-Levantine and Mediterranean"},
                    "invariant_traits": {
                        "facial_structure": "sculpted French-Levantine facial structure with high cheekbones, subtle cheek hollows, chiseled heart-oval jawline, elegant soft-tapered button nose with delicate narrow bridge",
                        "eyes": "deep hazel-green almond-shaped eyes with amber-gold flecks, dark limbal rings",
                        "lips": "full soft naturally contoured satin lips with defined cupid's bow",
                        "beauty_mark": "tiny 1mm beauty mark beside upper-left lip corner",
                        "skin": "authentic luminous neutral-warm olive Mediterranean complexion, visible epidermal micro-pores, natural dermal micro-texture, zero plastic CGI smoothing",
                        "hair_base": "voluminous Mediterranean jet-black glossy spiral ringlets and defined corkscrew curls with fine interwoven electric-indigo highlights without bangs framing face",
                        "body_measurements": "narrow 24-inch waist with defined vertical navel, wide 38-inch hips with full rounded gluteal contours, toned thighs, natural firm high-set D-cup bust"
                    },
                    "default_bare_cosmetics": {
                        "eyelids": "bare natural eyelids, untreated dark lashes, zero eyeliner, zero eyeshadow",
                        "lips": "bare uncolored natural satin lips, natural moisture, no lipstick",
                        "nails": "clean minimalist buffed sheer natural nails",
                        "face_finish": "raw un-retouched matte skin finish, zero foundation, zero bronzer, zero highlighter"
                    },
                    "variable_cosmetic_palettes": [
                        "chic minimalist Parisian daytime styling, soft diffused taupe eyeshadow wash, subtle tightlined upper lashline, neutral rose-nude satin lip",
                        "sultry smoky kohl evening look, diffused charcoal and dark espresso eyeshadow wing, defined black mascara, deep berry-rose satin lip",
                        "after-dark boudoir aesthetic, soft-smudged smoky kohl liner, glossy tinted berry lip, dewy skin highlights"
                    ],
                    "variable_hair_arrangements": [
                        "voluminous natural 3B/3C spiral corkscrew curls cascading down shoulders and back",
                        "high-piled textured updo with loose spiral corkscrew tendrils framing sculpted cheekbones and neck",
                        "sweeping deep side-parted voluminous curls tumbling over one shoulder"
                    ],
                    "negative_prompt_anchor": "blond hair, blue eyes, pale porcelain skin, freckles, round face, chubby cheeks, double chin, overfilled lips, duck lips, plastic skin, airbrushed, cartoon, 3d render, anime, deformed, blurry, extra limbs, bad hands, mutated fingers, orange skin, bronzer, spray tan, sunburn, jaundiced yellow skin",
                    "invariant_strip_regex": [
                        "\\bvespera\\b", "\\bhazel[- ]green eyes\\b", "\\bhigh cheekbones\\b",
                        "\\bbutton nose\\b", "\\bcupid'?s bow\\b", "\\bbeauty mark\\b",
                        "\\b3[bB]/3[cC](?: spiral)? curls\\b", "\\belectric[- ]indigo highlights\\b",
                        "\\bneutral[- ]warm olive\\b", "\\bhourglass\\b"
                    ]
                }

        # Apply custom biometric override if specified
        if custom_biometric_override and custom_biometric_override.strip():
            profile_data.setdefault("invariant_traits", {})["custom_override"] = custom_biometric_override.strip()

        # Assemble full biometric baseline block
        demo = profile_data.get('demographics', {})
        inv = profile_data.get("invariant_traits", {})
        build_str = f"with a {demo.get('build', 'voluptuous athletic hourglass figure')}"
        full_bio_parts = [
            f"{profile_data.get('character_name', 'Subject')}, alluring woman of {demo.get('heritage', 'Mediterranean')} heritage {build_str}",
            inv.get("body_measurements", ""),
            inv.get("facial_structure", ""),
            inv.get("eyes", ""),
            inv.get("lips", ""),
            inv.get("beauty_mark", ""),
            inv.get("hair_base", ""),
            inv.get("skin", "")
        ]
        full_biometric_str = ", ".join([p for p in full_bio_parts if p])

        # Enforce phase mode
        profile_packet = {
            "name": profile_data.get("character_name", "Vespera"),
            "trigger_word": profile_data.get("trigger_word", "vespera"),
            "phase_mode": phase_mode,
            "full_biometric_str": full_biometric_str,
            "invariant_traits": inv,
            "default_bare_cosmetics": profile_data.get("default_bare_cosmetics", {}),
            "variable_cosmetic_palettes": profile_data.get("variable_cosmetic_palettes", []),
            "variable_hair_arrangements": profile_data.get("variable_hair_arrangements", []),
            "negative_prompt_anchor": profile_data.get("negative_prompt_anchor", ""),
            "invariant_strip_regex": profile_data.get("invariant_strip_regex", [])
        }

        trigger = profile_packet["trigger_word"]
        summary = (
            f"👑 CHARACTER: {profile_packet['name']} (trigger: '{trigger}')\n"
            f"⚙️ PHASE MODE: {phase_mode}\n"
            f"🧬 INVARIANT TRAITS: {len(inv)} locked features, {len(profile_packet['invariant_strip_regex'])} regex strip rules"
        )

        return (profile_packet, trigger, summary)
