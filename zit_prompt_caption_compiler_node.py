"""
Node    : ZITPromptCaptionCompilerNode
Package : ComfyUI-Vespera-ZIT (v2.0 Core)
Purpose : Single source of truth for dual-channel compilation:
          1. Positive Prompt (Full Biometrics + Scene for Diffusion KSampler)
          2. Training Caption (Strictly Dissociated .txt for ai-toolkit training)
          Guarantees zero cosmetic or lighting burn-in by enforcing bare-face rules on T1/T2
          and writing variable cosmetics/lighting directly into the training caption for T3/T4.
"""

import re
from pathlib import Path
from typing import Dict, Any, Tuple

try:
    import folder_paths
except ModuleNotFoundError:
    folder_paths = None

class ZITPromptCaptionCompilerNode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "character_profile": ("CHARACTER_PROFILE",),
                "slot_payload": ("MATRIX_SLOT_PAYLOAD",),
                "output_subfolder": ("STRING", {"default": "", "multiline": False}),
            },
            "optional": {
                "custom_prompt_suffix": ("STRING", {"default": "8k raw photograph, natural dermal texture, authentic pores", "multiline": False}),
                "custom_negative_suffix": ("STRING", {"default": "", "multiline": False}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = (
        "positive_prompt",
        "negative_prompt",
        "training_caption_txt",
        "face_detailer_prompt",
        "filename_prefix",
        "compiler_telemetry"
    )
    FUNCTION = "compile_prompts"
    CATEGORY = "Vespera Dataset Suite/v2 Core"

    def _sanitize_macro_wardrobe(self, wardrobe: str, footwear: str, tier: str, framing: str) -> Tuple[str, str]:
        """Sanitize wardrobe & footwear:
        1. Normalize mangled hosiery-replacement phrases (e.g. 'matte black patterned bare legs' -> 'bare legs').
        2. Drop mutually exclusive bottom-garment collisions (e.g. 'midi skirt' + 'wool trousers').
        3. Strip footwear on medium/three-quarter/waist-up crops and both footwear & lower-body on macro/close-up crops.
        """
        f_low = (framing or "").lower()
        is_macro = tier == "T1" or any(k in f_low for k in ("macro", "close-up", "closeup", "headshot"))
        is_three_q = tier == "T3" or any(
            k in f_low for k in ("three-quarter", "three-quarters", "waist-up", "cowboy", "medium", "mid-shot", "mid shot", "half-body", "bust-up")
        )

        footwear_re = re.compile(
            r"\b(stockings?|tights|pantyhose|nylon|fishnet|hosiery|thigh-?highs?|garter|"
            r"socks?|heels?|stilettos?|pumps|mules?|oxfords?|monk\s*straps?|wedges?|moccasins?|slippers?|"
            r"boots?|booties|sneakers?|runners?|trainers?|sandals?|loafers?|flats|clogs?|espadrilles?|"
            r"brogues?|derbies?|slides?|flip-?flops?|shoes?|footwear|barefoot)\b",
            re.IGNORECASE,
        )
        lower_re = re.compile(
            r"\b(mini-?skirts?|midi-?skirts?|maxi-?skirts?|skirts?|trousers?|pants|jeans|"
            r"leggings|shorts|culottes?|capris?|chinos?|joggers?|slacks|bare\s+legs)\b",
            re.IGNORECASE,
        )
        mangled_bare_legs_re = re.compile(
            r"^(?:(?:matte|opaque|sheer|patterned|ribbed|lacy|floral|dark|black|tinted|"
            r"mesh|fishnet|seamed|nylon|silk|satin|velvet|burgundy|charcoal|navy|espresso|"
            r"ultra-?fine|\d+-?denier)\s+)+bare\s+legs$",
            re.IGNORECASE,
        )
        dress_or_skirt_re = re.compile(
            r"\b(?:midi-?dress|mini-?dress|maxi-?dress|slip\s+dress|bodycon\s+dress|evening\s+gown|"
            r"gown|dress(?!\s+(?:shirt|jacket|coat|shoes?|boots?|pants|trousers))|"
            r"mini-?skirts?|midi-?skirts?|maxi-?skirts?|pencil\s+skirts?|pleated\s+skirts?|skirts?)\b",
            re.IGNORECASE,
        )
        trousers_or_pants_re = re.compile(
            r"\b(?:trousers?|pants|jeans|leggings|shorts|culottes?|capris?|chinos?|joggers?|slacks)\b",
            re.IGNORECASE,
        )

        raw_clauses = [c.strip() for c in (wardrobe or "").split(",") if c.strip()]
        normalized = []
        seen_bottom_kind = None  # "dress_skirt" or "trousers"

        for clause in raw_clauses:
            # 1. Fix mangled hosiery->bare legs replacements (e.g. "matte black patterned bare legs" -> "bare legs")
            if mangled_bare_legs_re.match(clause):
                clause = "bare legs"

            # 2. Enforce bottom-garment mutual exclusion (avoid skirt+trousers or dress+trousers collisions)
            has_dress_skirt = bool(dress_or_skirt_re.search(clause))
            has_trousers = bool(trousers_or_pants_re.search(clause))
            if has_dress_skirt and not has_trousers:
                if seen_bottom_kind == "trousers":
                    continue
                seen_bottom_kind = "dress_skirt"
            elif has_trousers and not has_dress_skirt:
                if seen_bottom_kind == "dress_skirt":
                    continue
                seen_bottom_kind = "trousers"

            normalized.append(clause)

        # 3. Framing-aware stripping
        if is_macro:
            kept = [c for c in normalized if not footwear_re.search(c) and not lower_re.search(c)]
            return ", ".join(kept), ""
        if is_three_q:
            kept = [c for c in normalized if not footwear_re.search(c)]
            return ", ".join(kept), ""

        # Also clean mangled bare-legs in footwear slot if present
        fw_clean = (footwear or "").strip()
        if fw_clean and mangled_bare_legs_re.match(fw_clean):
            fw_clean = "bare legs"
        return ", ".join(normalized), fw_clean

    def _strip_invariants(self, text: str, strip_patterns: list) -> str:
        """Strips invariant biometric traits from text using regex to prevent training caption leakage."""
        cleaned = text
        for pat in strip_patterns:
            try:
                cleaned = re.sub(pat, "", cleaned, flags=re.IGNORECASE)
            except Exception:
                pass
        # Clean extra commas and spaces
        cleaned = re.sub(r',\s*,+', ',', cleaned)
        cleaned = re.sub(r'^\s*,\s*', '', cleaned)
        cleaned = re.sub(r'\s*,\s*$', '', cleaned)
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        return cleaned

    def compile_prompts(
        self,
        character_profile: dict,
        slot_payload: dict,
        output_subfolder: str = "",
        custom_prompt_suffix: str = "8k raw photograph, natural dermal texture, authentic pores",
        custom_negative_suffix: str = ""
    ):
        trigger = character_profile.get("trigger_word", "vespera")
        phase_mode = character_profile.get("phase_mode", "Phase 1: Full Biometric Injection (Foundation)")
        is_bare = slot_payload.get("is_bare_face", False)
        tier = slot_payload.get("tier", "T1")
        slot_id = slot_payload.get("slot_id", 0)
        seed = slot_payload.get("seed", 0)
        wardrobe_clean, footwear_clean = self._sanitize_macro_wardrobe(
            slot_payload.get("wardrobe", ""),
            slot_payload.get("footwear", ""),
            tier,
            slot_payload.get("framing", ""),
        )
        framing_clean = slot_payload.get("framing", "")
        if tier == "T4" and "head-to-toe" not in framing_clean.lower():
            framing_clean = f"{framing_clean}, full-length head-to-toe framing with feet planted on ground".strip(", ")

        # 1. Resolve Cosmetics & Hair Styling
        if is_bare:
            bare_cos = character_profile.get("default_bare_cosmetics", {})
            cosmetic_prompt_chunk = f"{bare_cos.get('eyelids', 'bare natural eyelids')}, {bare_cos.get('lips', 'bare uncolored natural satin lips')}, {bare_cos.get('face_finish', 'natural matte skin finish')}"
            cosmetic_caption_chunk = "bare natural face, zero makeup, uncolored lips"
            hair_chunk = "voluminous natural 3B/3C spiral corkscrew curls framing face"
        else:
            palettes = character_profile.get("variable_cosmetic_palettes", [])
            cos_idx = (seed + slot_id) % max(1, len(palettes))
            cosmetic_prompt_chunk = palettes[cos_idx] if palettes else "chic smoky kohl eyeliner with satin lip"
            cosmetic_caption_chunk = cosmetic_prompt_chunk

            hair_arr = character_profile.get("variable_hair_arrangements", [])
            h_idx = (seed + slot_id) % max(1, len(hair_arr))
            hair_chunk = hair_arr[h_idx] if hair_arr else "textured updo with spiral tendrils"

        # 2. Build Positive Diffusion Prompt (For KSampler)
        # Phase 1: Inject invariant biometric description to form identity without LoRA
        # Phase 2/3: Pure trigger + light reinforcement
        inv = character_profile.get("invariant_traits", {})
        if "Phase 1" in phase_mode:
            if tier == "T1":
                # Tier 1 (Macro Face & Headshots): Facial biometrics ONLY.
                # Never inject navel, gluteal contours, or bust into a close-up macro face framing!
                bio_parts = [
                    inv.get("facial_structure", ""),
                    inv.get("eyes", ""),
                    inv.get("lips", ""),
                    inv.get("beauty_mark", ""),
                    inv.get("hair_base", ""),
                    inv.get("skin", "")
                ]
                bio_core = ", ".join([p for p in bio_parts if p])
            elif tier in ["T3", "T4", "T5"]:
                # Tier 3 (Wardrobe Agnosticism), Tier 4 (3D Spatial Movement) & Tier 5 (Candid Lifestyle):
                # Clothed structural silhouette. Never demand exposed "defined vertical navel" or bare bust tokens
                # that force the latent diffusion model to unbutton or tear open garments.
                clothed_silhouette = "voluptuous athletic hourglass silhouette with cinched narrow 24-inch waist, wide 38-inch feminine hips, and elegant tailored posture"
                bio_parts = [
                    inv.get("facial_structure", ""),
                    inv.get("eyes", ""),
                    inv.get("lips", ""),
                    inv.get("beauty_mark", ""),
                    clothed_silhouette,
                    inv.get("hair_base", ""),
                    inv.get("skin", "")
                ]
                bio_core = ", ".join([p for p in bio_parts if p])
            else:
                # Tier 2 (Raw Anatomy & Boudoir) & Tier 5 (After-Hours & Bondage):
                # Full uninhibited anatomical precision.
                bio_core = character_profile.get("full_biometric_str", "")

            scene_clean = re.sub(r"^\s*situated\s+", "", (slot_payload.get("scene", "") or "").strip(), flags=re.IGNORECASE)
            scene_part = f"in {scene_clean}" if scene_clean else ""
            lighting_clean = (slot_payload.get("lighting", "") or "").strip()
            lighting_part = f"under {lighting_clean}" if lighting_clean else ""

            pos_parts = [
                f"{bio_core}",
                f"{framing_clean} framing",
                f"{slot_payload.get('pose', '')}",
                f"with {slot_payload.get('expression', '')}",
                hair_chunk,
                cosmetic_prompt_chunk,
                wardrobe_clean,
                footwear_clean,
                scene_part,
                lighting_part,
                slot_payload.get("optics", ""),
                custom_prompt_suffix
            ]
        else:
            # Phase 2 or Phase 3: LoRA is active, rely on trigger word to prevent prompt overload
            scene_clean = re.sub(r"^\s*situated\s+", "", (slot_payload.get("scene", "") or "").strip(), flags=re.IGNORECASE)
            scene_part = f"in {scene_clean}" if scene_clean else ""
            lighting_clean = (slot_payload.get("lighting", "") or "").strip()
            lighting_part = f"under {lighting_clean}" if lighting_clean else ""

            pos_parts = [
                f"photograph of {trigger}",
                f"{framing_clean} shot",
                f"{slot_payload.get('pose', '')}",
                f"with {slot_payload.get('expression', '')}",
                hair_chunk,
                cosmetic_prompt_chunk,
                wardrobe_clean,
                footwear_clean,
                scene_part,
                lighting_part,
                slot_payload.get("optics", ""),
                custom_prompt_suffix
            ]

        positive_prompt = ", ".join([p.strip() for p in pos_parts if p and p.strip()])

        # 3. Build Negative Prompt
        neg_anchor = character_profile.get("negative_prompt_anchor", "")
        # In Tier 3 & Tier 4 (clothed dataset curation tiers), enforce anti-malfunction guards unless skipped (Cosplay Studio)
        if tier in ["T3", "T4"] and not slot_payload.get("skip_wardrobe_guard", False):
            wardrobe_guard = (
                "wardrobe malfunction, exposed breasts, topless, falling clothes, slipping straps, unbuttoned shirt showing breasts, exposed nipples, nude, naked, "
                "horse face, long face, narrow elongated jaw, gaunt hollow cheeks, long chin, pointed chin, severe angular jaw, stretched face, "
                "blush, rouge, pink cheeks, red cheeks, clown makeup, painted blush, rosy cheeks, "
                "blown out whites, clipped highlights, overexposed stone, oily skin, greasy sheen, shiny forehead, sweat"
            )
            negative_prompt = f"{neg_anchor}, {wardrobe_guard}, {custom_negative_suffix}".strip(", ")
        else:
            negative_prompt = f"{neg_anchor}, {custom_negative_suffix}".strip(", ")

        # 4. Build Training Caption (.txt for ai-toolkit)
        # CRITICAL DISSOCIATION: Start strictly with trigger_word, followed by VARIABLE features only.
        # Strips all invariant bone structure, eye color, and body measurements so the UNet isolates identity.
        raw_variable_caption = (
            f"{slot_payload.get('framing', '')} shot, "
            f"{slot_payload.get('pose', '')}, "
            f"{slot_payload.get('expression', '')}, "
            f"{hair_chunk}, "
            f"{cosmetic_caption_chunk}, "
            f"{wardrobe_clean}, "
            f"{footwear_clean}, "
            f"{slot_payload.get('scene', '')}, "
            f"{slot_payload.get('lighting', '')}"
        )
        
        # Scrub invariant patterns
        scrubbed_variables = self._strip_invariants(raw_variable_caption, character_profile.get("invariant_strip_regex", []))
        training_caption_txt = f"{trigger}, {scrubbed_variables}".strip(", ")

        # 5. Dedicated Face Detailer Dynamic Micro-Prompt
        face_detailer_prompt = (
            f"hyper-detailed photograph of {trigger}, deep-set almond hazel-green eyes with amber flecks, "
            f"positive canthal tilt, high cheekbones, button nose, tiny beauty mark near upper-left lip, "
            f"{cosmetic_prompt_chunk}, pristine eye focus, natural dermal pores"
        )

        # 6. Standardized Filename Prefix (supports relative subfolder or absolute path inside ComfyUI output)
        raw_sub = (output_subfolder or "").strip()
        sub = ""
        if raw_sub:
            cand = Path(raw_sub)
            if cand.is_absolute():
                base_out = Path(folder_paths.get_output_directory()).resolve() if (folder_paths and folder_paths.get_output_directory()) else None
                if base_out:
                    try:
                        rel = cand.resolve().relative_to(base_out)
                        sub = "" if str(rel) == "." else rel.as_posix()
                    except ValueError:
                        sub = cand.name
                else:
                    sub = cand.name
            else:
                sub = raw_sub.strip("/\\").replace("\\", "/")
        slot_in_tier = slot_payload.get("slot_in_tier", slot_id + 1)
        round_num = slot_payload.get("round_number", 1)
        if slot_payload.get("universe"):
            pose_slug = re.sub(r"[^A-Za-z0-9_-]+", "_", str(slot_payload.get("pose_name", f"Cosplay_{slot_in_tier:02d}"))).strip("_")
            name_tag = f"{pose_slug}_R{round_num:02d}"
        else:
            name_tag = f"{tier}_S{slot_in_tier:02d}_R{round_num:02d}"
        filename_prefix = f"{sub}/{name_tag}" if sub else name_tag

        telemetry = (
            f"📝 COMPILED {name_tag} (Global #{slot_id:02d}) | Trigger: '{trigger}' | "
            f"Positive Length: {len(positive_prompt)} chars | Caption Length: {len(training_caption_txt)} chars"
        )

        return (
            positive_prompt,
            negative_prompt,
            training_caption_txt,
            face_detailer_prompt,
            filename_prefix,
            telemetry
        )

