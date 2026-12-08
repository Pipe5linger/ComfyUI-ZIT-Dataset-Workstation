"""

File    : pose_action_node_refactor.py

Purpose : Standalone Refactored Pose & Action Node with full 4-tier matrix sweeps and explicit cinematic poses.

"""

import re

import random

try:

    from .zit_data import (

        LORA_TIER1_ANCHORS,

        LORA_TIER2_ANATOMY,

        LORA_TIER3_WARDROBE,

        LORA_TIER4_SPATIAL,

        LORA_TIER5_EXPLICIT,

        DIRECTOR_RIG_CONFIGS,

        POSES_POOL_NSFW,

        POSES_POOL_SFW,

        EXPRESSIONS_POOL_NSFW,

        EXPRESSIONS_POOL_SFW,

    )

except (ImportError, ModuleNotFoundError):

    try:

        from zit_data import (

            LORA_TIER1_ANCHORS,

            LORA_TIER2_ANATOMY,

            LORA_TIER3_WARDROBE,

            LORA_TIER4_SPATIAL,

        LORA_TIER5_EXPLICIT,

            DIRECTOR_RIG_CONFIGS,

            POSES_POOL_NSFW,

            POSES_POOL_SFW,

            EXPRESSIONS_POOL_NSFW,

            EXPRESSIONS_POOL_SFW,

        )

    except Exception:

        LORA_TIER1_ANCHORS = []

        LORA_TIER2_ANATOMY = []

        LORA_TIER3_WARDROBE = []

        LORA_TIER4_SPATIAL = []

        LORA_TIER5_EXPLICIT = []

        DIRECTOR_RIG_CONFIGS = {}

        POSES_POOL_NSFW = []

        POSES_POOL_SFW = []

        EXPRESSIONS_POOL_NSFW = []

        EXPRESSIONS_POOL_SFW = []

try:

    from .sweep_round_engine import ROUND_MODULATIONS_40, get_round_attire, get_round_scene_lighting, get_round_footwear

except (ImportError, ModuleNotFoundError):

    try:

        from sweep_round_engine import ROUND_MODULATIONS_40, get_round_attire, get_round_scene_lighting, get_round_footwear

    except Exception:

        ROUND_MODULATIONS_40 = {}

        def get_round_attire(round_num, tier_prefix, slot_idx):

            return ""

        def get_round_scene_lighting(round_num, slot_idx=0):

            return ""

        def get_round_footwear(round_num, tier_prefix, slot_idx):

            return ""

        LORA_TIER2_ANATOMY = []

        LORA_TIER3_WARDROBE = []

        LORA_TIER4_SPATIAL = []

        LORA_TIER5_EXPLICIT = []

        DIRECTOR_RIG_CONFIGS = {}

        POSES_POOL_NSFW = []

        POSES_POOL_SFW = []

        EXPRESSIONS_POOL_NSFW = []

        EXPRESSIONS_POOL_SFW = []

class RefactoredPoseActionNode:

    """Refactored Pose & Action Node: Deterministic modulo sweeps (Tier 1-4) and explicit cinematic poses."""

    POSE_MODES = [
        "💨 Smoke Test: 5-Tier Full Spectrum (T1 to T5 - 5 Batch)",
        "💨 Smoke Test: 5-Tier Rapid Sweep (T1 to T5 - 5 Batch)",
        "💨 Smoke Test: 4-Tier Rapid Sweep (T1 to T4 - 4 Batch)",
        "🔄 Full Master Sweep (1 Round: Tier 1 to Tier 5 - 65 Poses)",
        "🔁 Mega Dataset Sweep (5 Rounds: Tier 1 to Tier 5 - 325 Batch)",
        "🔁 Foundation Sweep (10 Rounds: Tier 1 to Tier 5 - 650 Batch)",
        "🔁 Enterprise Sweep (20 Rounds: Tier 1 to Tier 5 - 1300 Batch)",
        "🔁 Odyssey Sweep (30 Rounds: Tier 1 to Tier 5 - 1950 Batch)",
        "🔁 Matrix Sweep (40 Rounds: Tier 1 to Tier 5 - 2600 Batch)",
        "🔄 Legacy 4-Tier Master Sweep (1 Round: Tier 1 to Tier 4 - 50 Poses)",
        "🔁 Legacy 4-Tier Mega Dataset Sweep (5 Rounds - 250 Batch)",

        "🎯 Tier 1: Sequential Sweep (15 Identity Anchors)",

        "💪 Tier 2: Sequential Sweep (10 Anatomy Ratios)",

        "👗 Tier 3: Sequential Sweep (15 Wardrobe Slots)",

        "🌐 Tier 4: Sequential Sweep (10 Spatial Environments)",

        "⛓️ Tier 5: Sequential Sweep (150 Explicit & Bondage Poses)",

        "🎯 Tier 1: Identity Anchors (Close-Ups & 3D Head Angles)",

        "🔥 Tier 2: Raw Anatomy (Body Proportions, Mid/Full-Body & Natural Skin)",

        "👗 Tier 3: Wardrobe Agnosticism (Cowboy & Haute Couture/Casual/Business Mix)",

        "🌐 Tier 4: 3D Spatial Awareness (Full-Body, Back Views & Dynamic Action)",

        "⛓️ Tier 5: Explicit After-Hours (150 Uninhibited Poses & Haute Kink)",

        "🎲 Dynamic Random Pose",

        "Seductive Kneeling with Arched Back",

        "Sensual Reclining with Parted Legs",

        "Dominant 3/4 Standing Silhouette",

        "Poised Seated Posture with Crossed Legs",

        "POV Intimate Perspective Lying Back",

        "Looking Back Over Bare Shoulder",

        "All Fours with Arched Spine & Direct Gaze",

        "Side profile view of face, looking away from camera, gazing off into the distance",

        "Viewed from behind, looking over her shoulder back at the camera",

        "Extreme close up macro portrait, framing only face and neck, high detail",

        "Full body shot from head to toe, standing confidently, looking off to the side",

        "High angle shot from above, looking up at the camera",

        "Low angle shot from below, looking slightly down at the camera",

        "Dynamic full body shot, walking confidently forward",

        "Reclining flat on back, looking up at the ceiling",

        "3/4 profile view, looking thoughtfully away from the lens",

        "Hands in pockets, casual confident stance",

        "Leaning against a wall with arms crossed",

        "One hand on hip, sassy model stance",

        "Standing with legs crossed at ankles",

        "Tiptoe reaching upward, arms extended overhead",

        "Walking away from camera, glancing back over shoulder",

        "Profile silhouette, chin lifted, highlighting jawline",

        "Sitting cross-legged on the floor, hands resting on knees",

        "Sitting on floor with knees drawn up to chest, arms wrapped around legs",

        "Sitting backwards on a chair, arms resting on the chair back",

        "Perched on the edge of a surface, legs dangling",

        "Kneeling tall on both knees, hands resting on thighs",

        "Lying on stomach, propped up on elbows, chin in hands",

        "Lying on side, head resting on hand, legs slightly bent",

        "Reclining back on hands, legs extended forward",

        "Crouching low in a powerful athletic stance",

        "Bent forward at the waist, hands on knees, looking up",

        "Arms wrapped around herself, protective intimate posture",

        "Head tilted back, eyes closed, hands resting on chest",

        "Chin resting on hand, thoughtful contemplative pose",

        "Looking down with eyes slightly lifted toward camera",

        "Hands framing the face, fingers lightly touching jawline"

    ]

    @classmethod

    def INPUT_TYPES(cls):

        return {

            "required": {

                "master_seed": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFFFFF}),

                "pose_action_mode": (cls.POSE_MODES, {"default": "🎯 Tier 1: Sequential Sweep (15 Identity Anchors)"}),

            },

            "optional": {

                "custom_pose_override": ("STRING", {"multiline": True, "default": "", "forceInput": True}),

            }

        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING", "STRING", "STRING")

    RETURN_NAMES = ("pose_prompt", "active_tier_tag", "camera_framing", "wardrobe_prompt", "scene_lighting_prompt", "expression_prompt")

    FUNCTION = "run"

    CATEGORY = "Dataset Workstation/Legacy"

    ROUND_MODULATIONS = {

        1: {

            "theme": "Pristine Editorial Studio",

            "lighting": "balanced neutral studio key lighting with soft directional wrap-around fill, 5600K daylight balance, subtle specular hair light, authentic spatial separation",

            "camera_85": "shot on 85mm prime portrait lens at f/1.4, razor-sharp eyelash plane, creamy background bokeh, distinct catchlights",

            "camera_50": "shot on 50mm f/1.4 prime lens, natural direct perspective, pristine optical acutance, authentic depth falloff",

            "exp_nuance": "calm, intense direct gaze with steady focus",

            "env_tone": "minimalist high-fashion studio with seamless warm-grey cyclorama wall"

        },

        2: {

            "theme": "Chiaroscuro & Low-Key Drama",

            "lighting": "dramatic low-key chiaroscuro lighting, deep sculptural directional shadow falloff, subtle warm 3200K tungsten edge rim, rich atmospheric density",

            "camera_85": "shot on 85mm f/1.4 cinema lens, subtle low-angle tilt, authentic micro-tonal gradation",

            "camera_50": "shot on 50mm f/1.4 cinema lens, intimate low-key angle, authentic filmic contrast",

            "exp_nuance": "penetrating focused stare with subtle parted lips and deep intensity",

            "env_tone": "atmospheric dark architectural interior with rich charcoal shadows and subtle practical tungsten glow"

        },

        3: {

            "theme": "Cool High-Key Daylight & Window Ambient",

            "lighting": "cool overcast natural daylight, soft diffused North-facing window bounce, luminous skin reflection with organic micro-tonal gradation",

            "camera_85": "shot on 85mm f/1.8 prime lens, natural eye-level framing, delicate organic depth falloff",

            "camera_50": "shot on 50mm f/1.8 prime lens, natural eye-level framing, delicate organic focal falloff",

            "exp_nuance": "contemplative, relaxed expression with softened gaze and natural composure",

            "env_tone": "high-ceiling Parisian atelier apartment with tall French windows and airy soft daylight"

        },

        4: {

            "theme": "Editorial Dual-Tone & Chromatic Edge",

            "lighting": "high-contrast editorial dual-tone lighting, soft warm key with subtle electric-violet rim backlight catching curl contours, razor-sharp optical acutance",

            "camera_85": "shot on 85mm f/1.2 lens, dynamic slight angle, ultra-shallow depth of field",

            "camera_50": "shot on 50mm f/1.2 lens, dynamic three-quarter framing, crisp edge separation",

            "exp_nuance": "knowing confident expression with slight eyebrow arch and subtle micro-smirk",

            "env_tone": "sleek contemporary gallery with dark brushed surfaces and dramatic accent beams"

        },

        5: {

            "theme": "Warm Golden Hour & Sunset Rake",

            "lighting": "warm golden hour rake lighting, low-angle late-afternoon sunbeam catching cheekbones and collarbones, rich golden skin undertones with delicate lens flare",

            "camera_85": "shot on 85mm portrait prime, warm organic falloff, fine photographic grain, subtle lens flare",

            "camera_50": "shot on 50mm portrait prime, warm organic focal falloff, fine photographic grain",

            "exp_nuance": "radiant magnetic expression with soft parted lips catching warm sun highlights",

            "env_tone": "luxury penthouse terrace at sunset with golden amber horizon and warm ambient glow"

        }

    }

    def run(self, master_seed: int, pose_action_mode: str, custom_pose_override: str = "", **kwargs):

        if custom_pose_override and custom_pose_override.strip():

            return (custom_pose_override.strip(), "custom_override", "custom framing", "", "", "")

        rng = random.Random(master_seed)

        def clean_slug(text: str) -> str:

            slug = re.sub(r'[^a-zA-Z0-9]', '_', text)

            return re.sub(r'_+', '_', slug).strip('_')

        active_tier_tag = "dynamic_pose"

        camera_framing = "85mm portrait lens, shallow depth of field"

        if "Smoke Test" in pose_action_mode:
            # 💨 Smoke Test Rapid Sweep: Round-robin across all 5 tiers (T1 -> T2 -> T3 -> T4 -> T5)
            tier_groups = [
                ("T1", LORA_TIER1_ANCHORS),
                ("T2", LORA_TIER2_ANATOMY),
                ("T3", LORA_TIER3_WARDROBE),
                ("T4", LORA_TIER4_SPATIAL),
            ]
            if LORA_TIER5_EXPLICIT:
                tier_groups.append(("T5", LORA_TIER5_EXPLICIT))

            num_tiers = len(tier_groups)

            eff_seed = (master_seed - 1) if master_seed > 0 else 0

            tier_idx = eff_seed % num_tiers

            cycle_idx = eff_seed // num_tiers

            round_num = (cycle_idx % 40) + 1

            tier_prefix, pool = tier_groups[tier_idx]

            slot_idx = cycle_idx % len(pool) if pool else 0

            cfg = pool[slot_idx] if pool else {}

            raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))

            slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))

            active_tier_tag = f"{tier_prefix}_{slot_idx+1:02d}_SmokeTest_R{round_num}_{slug_name}"

            mod_idx = ((round_num - 1) % 40) + 1

            mod = ROUND_MODULATIONS_40.get(mod_idx, self.ROUND_MODULATIONS.get(((round_num - 1) % 5) + 1, self.ROUND_MODULATIONS[1]))

            camera_framing = mod.get("camera_85", "85mm portrait prime lens") if tier_prefix == "T1" else mod.get("camera_50", "50mm prime lens")

            base_exp = cfg.get('expression', '').strip()

            exp_nuance = mod.get("exp_nuance", "focused gaze")

            if round_num == 1 or not base_exp:

                active_exp = base_exp if base_exp else exp_nuance

            else:

                active_exp = f"{base_exp}, {exp_nuance}"

            selected_pose = cfg.get('pose', '').strip()

            selected_physics = cfg.get('physics', '').strip()

            pose_prompt = ", ".join(p for p in [selected_pose, active_exp, selected_physics] if p)

            if round_num > 1:

                scene_lighting = get_round_scene_lighting(round_num, slot_idx)

                round_attire = get_round_attire(round_num, tier_prefix, slot_idx)

            else:

                lut_part = f", {mod['lut']}" if "lut" in mod else ""

                slot_env = cfg.get('env', '').strip()

                active_env = slot_env if slot_env else mod.get('env_tone', '')

                scene_lighting = f"{active_env}, {mod.get('lighting', '')}{lut_part}".strip(", ")

                slot_attire = cfg.get('attire', '').strip()

                if tier_prefix in ("T2", "T3", "T4", "T5") and slot_attire:

                    round_attire = slot_attire

                else:

                    round_attire = get_round_attire(round_num, tier_prefix, slot_idx)

            if tier_prefix in ("T2", "T3", "T4", "T5"):

                fw = get_round_footwear(round_num, tier_prefix, slot_idx)

                if fw and fw not in round_attire:

                    round_attire = f"{round_attire}, {fw}"

            # Context-Aware Pelvic / Anatomical Exposure Detection
            pelvic_exposure_keywords = [
                "parted wide", "spread wide", "thigh spread", "legs parted", "wide straddle",
                "inverted v-shape", "butterfly", "knees wide", "knees opened", "pelvis tilted",
                "dropped towel", "completely nude front", "straddle", "crotch", "pelvic",
                "spread", "supine stretch", "all-fours", "thighs parted", "bare glutes", "nude",
                "splay", "legs dangling", "uninhibited explicit", "parted knees", "buttocks"
            ]
            full_pose_attire_text = (pose_prompt.lower() + " " + round_attire.lower()) if round_attire else pose_prompt.lower()
            is_pelvic_exposed = tier_prefix in ("T2", "T5") and any(kw in full_pose_attire_text for kw in pelvic_exposure_keywords)

            if is_pelvic_exposed:
                anatomical_prompt = (
                    "fully exposed natural female genitalia, anatomically precise vulva with defined labia majora and minora, "
                    "natural pinkish-rose inner labial folds, subtle mucosal moisture highlight, clean hairless mons pubis, "
                    "authentic pelvic creases"
                )
                if "anatomically precise vulva" not in pose_prompt.lower():
                    pose_prompt = f"{pose_prompt}, {anatomical_prompt}"

            return (pose_prompt, active_tier_tag, camera_framing, round_attire, scene_lighting, active_exp)

        elif "Sweep" in pose_action_mode and ("Batch" in pose_action_mode or "Round" in pose_action_mode):
            # Parse max rounds from mode string
            rmatch = re.search(r'\((\d+)\s+Rounds?', pose_action_mode)
            max_rounds = int(rmatch.group(1)) if rmatch else 40
            
            is_legacy_4tier = "Legacy" in pose_action_mode or ("Tier 1 to Tier 4" in pose_action_mode and "Tier 5" not in pose_action_mode)
            eff_seed = (master_seed - 1) if master_seed > 0 else 0

            if is_legacy_4tier:
                total_slots = 50
                round_num = ((eff_seed // total_slots) % max_rounds) + 1
                take_num = (eff_seed // (total_slots * max_rounds)) + 1
                take_tag = f"_Take{take_num}" if take_num > 1 else ""
                slot_idx = (eff_seed + (round_num * 17)) % total_slots if round_num > 5 else eff_seed % total_slots
                all_tiers = (
                    [("T1", i, cfg) for i, cfg in enumerate(LORA_TIER1_ANCHORS)] +
                    [("T2", i, cfg) for i, cfg in enumerate(LORA_TIER2_ANATOMY)] +
                    [("T3", i, cfg) for i, cfg in enumerate(LORA_TIER3_WARDROBE)] +
                    [("T4", i, cfg) for i, cfg in enumerate(LORA_TIER4_SPATIAL)]
                )
                tier_prefix, sub_idx, cfg = all_tiers[slot_idx]
                raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))
                slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))
                active_tier_tag = f"{tier_prefix}_{sub_idx+1:02d}_R{round_num}{take_tag}_{slug_name}"
            else:
                # 5-Tier Full Spectrum Master Sweep (65 Poses per Round: T1=15, T2=10, T3=15, T4=10, T5=15)
                total_slots = 65
                round_num = ((eff_seed // total_slots) % max_rounds) + 1
                take_num = (eff_seed // (total_slots * max_rounds)) + 1
                take_tag = f"_Take{take_num}" if take_num > 1 else ""
                slot_in_round = eff_seed % total_slots
                
                if slot_in_round < 15:
                    tier_prefix = "T1"
                    sub_idx = slot_in_round
                    cfg = LORA_TIER1_ANCHORS[sub_idx % len(LORA_TIER1_ANCHORS)]
                    raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))
                    slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))
                    active_tier_tag = f"T1_{sub_idx+1:02d}_R{round_num}{take_tag}_{slug_name}"
                elif slot_in_round < 25:
                    tier_prefix = "T2"
                    sub_idx = slot_in_round - 15
                    cfg = LORA_TIER2_ANATOMY[sub_idx % len(LORA_TIER2_ANATOMY)]
                    raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))
                    slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))
                    active_tier_tag = f"T2_{sub_idx+1:02d}_R{round_num}{take_tag}_{slug_name}"
                elif slot_in_round < 40:
                    tier_prefix = "T3"
                    sub_idx = slot_in_round - 25
                    cfg = LORA_TIER3_WARDROBE[sub_idx % len(LORA_TIER3_WARDROBE)]
                    raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))
                    slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))
                    active_tier_tag = f"T3_{sub_idx+1:02d}_R{round_num}{take_tag}_{slug_name}"
                elif slot_in_round < 50:
                    tier_prefix = "T4"
                    sub_idx = slot_in_round - 40
                    cfg = LORA_TIER4_SPATIAL[sub_idx % len(LORA_TIER4_SPATIAL)]
                    raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))
                    slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))
                    active_tier_tag = f"T4_{sub_idx+1:02d}_R{round_num}{take_tag}_{slug_name}"
                else:
                    tier_prefix = "T5"
                    t5_archetype_offset = (round_num - 1) * 15
                    t5_sub_idx = slot_in_round - 50
                    t5_global_idx = (t5_archetype_offset + t5_sub_idx) % len(LORA_TIER5_EXPLICIT) if LORA_TIER5_EXPLICIT else 0
                    cfg = LORA_TIER5_EXPLICIT[t5_global_idx] if LORA_TIER5_EXPLICIT else {}
                    sub_idx = t5_global_idx
                    raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))
                    slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))
                    active_tier_tag = f"T5_{t5_global_idx+1:02d}_R{round_num}{take_tag}_{slug_name}"

            mod_idx = ((round_num - 1) % 40) + 1

            mod = ROUND_MODULATIONS_40.get(mod_idx, self.ROUND_MODULATIONS.get(((round_num - 1) % 5) + 1, self.ROUND_MODULATIONS[1]))

            camera_framing = mod.get("camera_85", "85mm portrait prime lens") if tier_prefix == "T1" else mod.get("camera_50", "50mm prime lens")

            base_exp = cfg.get('expression', '').strip()

            exp_nuance = mod.get("exp_nuance", "focused gaze")

            if round_num == 1 or not base_exp:

                active_exp = base_exp if base_exp else exp_nuance

            else:

                active_exp = f"{base_exp}, {exp_nuance}"

            selected_pose = cfg.get('pose', '').strip()

            selected_physics = cfg.get('physics', '').strip()

            pose_prompt = ", ".join(p for p in [selected_pose, active_exp, selected_physics] if p)

            if round_num > 1:

                scene_lighting = get_round_scene_lighting(round_num, sub_idx)

                round_attire = get_round_attire(round_num, tier_prefix, sub_idx)

            else:

                lut_part = f", {mod['lut']}" if "lut" in mod else ""

                slot_env = cfg.get('env', '').strip()

                active_env = slot_env if slot_env else mod.get('env_tone', '')

                scene_lighting = f"{active_env}, {mod.get('lighting', '')}{lut_part}".strip(", ")

                slot_attire = cfg.get('attire', '').strip()

                if tier_prefix in ("T2", "T3", "T4", "T5") and slot_attire:

                    round_attire = slot_attire

                else:

                    round_attire = get_round_attire(round_num, tier_prefix, sub_idx)

            if tier_prefix in ("T2", "T3", "T4", "T5"):
                has_fw = any(k in round_attire.lower() for k in ["heels", "boots", "mules", "stilettos", "pumps", "slippers", "bare feet", "bare soles"])
                if not has_fw:
                    fw = get_round_footwear(round_num, tier_prefix, sub_idx)
                    if fw and fw not in round_attire:
                        round_attire = f"{round_attire}, {fw}"

            # Context-Aware Pelvic / Anatomical Exposure Detection (Tiers 2 & 5 exposed poses)
            pelvic_exposure_keywords = [
                "parted wide", "spread wide", "thigh spread", "legs parted", "wide straddle",
                "inverted v-shape", "butterfly", "knees wide", "knees opened", "pelvis tilted",
                "dropped towel", "completely nude front", "straddle", "crotch", "pelvic",
                "spread", "supine stretch", "all-fours", "thighs parted", "bare glutes", "nude",
                "splay", "legs dangling", "uninhibited explicit", "parted knees", "buttocks"
            ]
            full_pose_attire_text = (pose_prompt.lower() + " " + round_attire.lower()) if round_attire else pose_prompt.lower()
            is_pelvic_exposed = tier_prefix in ("T2", "T5") and any(kw in full_pose_attire_text for kw in pelvic_exposure_keywords)

            if is_pelvic_exposed:
                anatomical_prompt = (
                    "fully exposed natural female genitalia, anatomically precise vulva with defined labia majora and minora, "
                    "natural pinkish-rose inner labial folds, subtle mucosal moisture highlight, clean hairless mons pubis, "
                    "authentic pelvic creases"
                )
                if "anatomically precise vulva" not in pose_prompt.lower():
                    pose_prompt = f"{pose_prompt}, {anatomical_prompt}"

            return (pose_prompt, active_tier_tag, camera_framing, round_attire, scene_lighting, active_exp)

        elif "Tier 1" in pose_action_mode and LORA_TIER1_ANCHORS:

            total = len(LORA_TIER1_ANCHORS)

            round_num = ((master_seed // total) % 40) + 1

            slot_idx = master_seed % total

            cfg = LORA_TIER1_ANCHORS[slot_idx]

            raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))

            slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))

            active_tier_tag = f"T1_{slot_idx+1:02d}_R{round_num}_{slug_name}"

            mod_idx = ((round_num - 1) % 40) + 1

            mod = ROUND_MODULATIONS_40.get(mod_idx, self.ROUND_MODULATIONS[1])

            camera_framing = mod.get("camera_85", "85mm portrait prime")

            base_exp = cfg.get('expression', '').strip()

            exp_nuance = mod.get("exp_nuance", "focused gaze")

            active_exp = base_exp if round_num == 1 or not base_exp else f"{base_exp}, {exp_nuance}"

            lut_part = f", {mod['lut']}" if "lut" in mod else ""

            slot_env = cfg.get('env', '').strip()

            active_env = slot_env if (round_num == 1 and slot_env) else mod.get('env_tone', '')

            scene_lighting = f"{active_env}, {mod.get('lighting', '')}{lut_part}".strip(", ")

            selected_pose = cfg.get('pose', '').strip()

            selected_physics = cfg.get('physics', '').strip()

            pose_prompt = ", ".join(p for p in [selected_pose, active_exp, selected_physics] if p)

            round_attire = get_round_attire(round_num, "T1", slot_idx)

            return (pose_prompt, active_tier_tag, camera_framing, round_attire, scene_lighting, active_exp)

        elif "Tier 2" in pose_action_mode and LORA_TIER2_ANATOMY:

            total = len(LORA_TIER2_ANATOMY)

            round_num = ((master_seed // total) % 40) + 1

            slot_idx = master_seed % total

            cfg = LORA_TIER2_ANATOMY[slot_idx]

            raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))

            slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))

            active_tier_tag = f"T2_{slot_idx+1:02d}_R{round_num}_{slug_name}"

            mod_idx = ((round_num - 1) % 40) + 1

            mod = ROUND_MODULATIONS_40.get(mod_idx, self.ROUND_MODULATIONS[1])

            camera_framing = mod.get("camera_50", "50mm prime")

            base_exp = cfg.get('expression', '').strip()

            exp_nuance = mod.get("exp_nuance", "focused gaze")

            active_exp = base_exp if round_num == 1 or not base_exp else f"{base_exp}, {exp_nuance}"

            lut_part = f", {mod['lut']}" if "lut" in mod else ""

            slot_env = cfg.get('env', '').strip() or mod.get('env_tone', '')

            scene_lighting = f"{slot_env}, {mod.get('lighting', '')}{lut_part}".strip(", ")

            selected_pose = cfg.get('pose', '').strip()

            selected_physics = cfg.get('physics', '').strip()

            pose_prompt = ", ".join(p for p in [selected_pose, active_exp, selected_physics] if p)

            round_attire = cfg.get('attire', '').strip() or get_round_attire(round_num, "T2", slot_idx)

            fw = get_round_footwear(round_num, "T2", slot_idx)

            if fw and fw not in round_attire:

                round_attire = f"{round_attire}, {fw}"

            return (pose_prompt, active_tier_tag, camera_framing, round_attire, scene_lighting, active_exp)

        elif "Tier 3" in pose_action_mode and LORA_TIER3_WARDROBE:

            total = len(LORA_TIER3_WARDROBE)

            round_num = ((master_seed // total) % 40) + 1

            slot_idx = master_seed % total

            cfg = LORA_TIER3_WARDROBE[slot_idx]

            raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))

            slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))

            active_tier_tag = f"T3_{slot_idx+1:02d}_R{round_num}_{slug_name}"

            mod_idx = ((round_num - 1) % 40) + 1

            mod = ROUND_MODULATIONS_40.get(mod_idx, self.ROUND_MODULATIONS[1])

            camera_framing = mod.get("camera_50", "50mm prime")

            base_exp = cfg.get('expression', '').strip()

            exp_nuance = mod.get("exp_nuance", "focused gaze")

            active_exp = base_exp if round_num == 1 or not base_exp else f"{base_exp}, {exp_nuance}"

            lut_part = f", {mod['lut']}" if "lut" in mod else ""

            slot_env = cfg.get('env', '').strip() or mod.get('env_tone', '')

            scene_lighting = f"{slot_env}, {mod.get('lighting', '')}{lut_part}".strip(", ")

            selected_pose = cfg.get('pose', '').strip()

            selected_physics = cfg.get('physics', '').strip()

            pose_prompt = ", ".join(p for p in [selected_pose, active_exp, selected_physics] if p)

            round_attire = cfg.get('attire', '').strip() or get_round_attire(round_num, "T3", slot_idx)

            fw = get_round_footwear(round_num, "T3", slot_idx)

            if fw and fw not in round_attire:

                round_attire = f"{round_attire}, {fw}"

            return (pose_prompt, active_tier_tag, camera_framing, round_attire, scene_lighting, active_exp)

        elif "Tier 4" in pose_action_mode and LORA_TIER4_SPATIAL:

            total = len(LORA_TIER4_SPATIAL)

            round_num = ((master_seed // total) % 40) + 1

            slot_idx = master_seed % total

            cfg = LORA_TIER4_SPATIAL[slot_idx]

            raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))

            slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))

            active_tier_tag = f"T4_{slot_idx+1:02d}_R{round_num}_{slug_name}"

            mod_idx = ((round_num - 1) % 40) + 1

            mod = ROUND_MODULATIONS_40.get(mod_idx, self.ROUND_MODULATIONS[1])

            camera_framing = mod.get("camera_50", "50mm prime")

            base_exp = cfg.get('expression', '').strip()

            exp_nuance = mod.get("exp_nuance", "focused gaze")

            active_exp = base_exp if round_num == 1 or not base_exp else f"{base_exp}, {exp_nuance}"

            lut_part = f", {mod['lut']}" if "lut" in mod else ""

            slot_env = cfg.get('env', '').strip() or mod.get('env_tone', '')

            scene_lighting = f"{slot_env}, {mod.get('lighting', '')}{lut_part}".strip(", ")

            selected_pose = cfg.get('pose', '').strip()

            selected_physics = cfg.get('physics', '').strip()

            pose_prompt = ", ".join(p for p in [selected_pose, active_exp, selected_physics] if p)

            round_attire = cfg.get('attire', '').strip() or get_round_attire(round_num, "T4", slot_idx)

            fw = get_round_footwear(round_num, "T4", slot_idx)

            if fw and fw not in round_attire:

                round_attire = f"{round_attire}, {fw}"

            return (pose_prompt, active_tier_tag, camera_framing, round_attire, scene_lighting, active_exp)

        elif "Tier 5" in pose_action_mode and LORA_TIER5_EXPLICIT:

            total = len(LORA_TIER5_EXPLICIT)

            round_num = ((master_seed // total) % 40) + 1

            slot_idx = master_seed % total

            cfg = LORA_TIER5_EXPLICIT[slot_idx]

            raw_name_match = re.search(r'\((.*?)\)', cfg.get('name', ''))

            slug_name = clean_slug(raw_name_match.group(1)) if raw_name_match else clean_slug(cfg.get('name', ''))

            active_tier_tag = f"T5_{slot_idx+1:02d}_R{round_num}_{slug_name}"

            mod_idx = ((round_num - 1) % 40) + 1

            mod = ROUND_MODULATIONS_40.get(mod_idx, self.ROUND_MODULATIONS[1])

            camera_framing = mod.get("camera_50", "50mm prime")

            base_exp = cfg.get('expression', '').strip()

            exp_nuance = mod.get("exp_nuance", "seductive direct gaze")

            active_exp = base_exp if round_num == 1 or not base_exp else f"{base_exp}, {exp_nuance}"

            lut_part = f", {mod['lut']}" if "lut" in mod else ""

            slot_env = cfg.get('env', '').strip() or mod.get('env_tone', '')

            scene_lighting = f"{slot_env}, {mod.get('lighting', '')}{lut_part}".strip(", ")

            selected_pose = cfg.get('pose', '').strip()

            selected_physics = cfg.get('physics', '').strip()

            pose_prompt = ", ".join(p for p in [selected_pose, active_exp, selected_physics] if p)

            round_attire = cfg.get('attire', '').strip() or get_round_attire(round_num, "T2", slot_idx)

            fw = get_round_footwear(round_num, "T2", slot_idx)

            if fw and fw not in round_attire:

                round_attire = f"{round_attire}, {fw}"

            return (pose_prompt, active_tier_tag, camera_framing, round_attire, scene_lighting, active_exp)

        elif pose_action_mode == "🎲 Dynamic Random Pose":

            all_poses = (POSES_POOL_SFW or ["standing confidently"]) + (POSES_POOL_NSFW or [])

            all_exps = (EXPRESSIONS_POOL_SFW or ["focused intense gaze"]) + (EXPRESSIONS_POOL_NSFW or [])

            chosen_pose = rng.choice(all_poses)

            chosen_exp = rng.choice(all_exps)

            active_tier_tag = "dynamic_random"

            camera_framing = "cinematic 50mm framing"

            return (f"{chosen_pose}, {chosen_exp}", active_tier_tag, camera_framing, "", "")

        else:

            all_exps = (EXPRESSIONS_POOL_SFW or ["focused gaze"])

            chosen_exp = rng.choice(all_exps)

            active_tier_tag = clean_slug(pose_action_mode[:30])

            camera_framing = "cinematic framing with full headroom"

            return (f"{pose_action_mode}, {chosen_exp}", active_tier_tag, camera_framing, "", "")

