"""
File    : pose_action_node_refactor.py
Purpose : Standalone Refactored Pose & Action Node with full 4-tier matrix sweeps and explicit cinematic poses.
v2     : independent seeded pools (pose_pools.json), Varied/Natural/Legacy Glam presets, fixed 6-output arity.
"""

import json
import os
import random
import re

try:
    from .zit_data import (
        LORA_TIER1_ANCHORS,
        LORA_TIER2_ANATOMY,
        LORA_TIER3_WARDROBE,
        LORA_TIER4_SPATIAL,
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
        DIRECTOR_RIG_CONFIGS = {}
        POSES_POOL_NSFW = []
        POSES_POOL_SFW = []
        EXPRESSIONS_POOL_NSFW = []
        EXPRESSIONS_POOL_SFW = []


_POOLS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pose_pools.json")
_DEFAULT_POOLS = {
    "expressions_natural": ["neutral expression, lips closed, relaxed face"],
    "expressions_varied": ["calm direct gaze, lips closed"],
    "lighting_natural": ["flat overcast daylight, no strong shadows"],
    "lighting_varied": ["soft diffused window light, natural colour"],
    "env_natural": ["in a plain apartment living room"],
    "env_varied": ["in a sunlit loft with large windows"],
    "camera_close": ["shot on 85mm f/1.8 lens, shallow depth of field"],
    "camera_mid": ["shot on 50mm f/2 lens, natural perspective"],
    "camera_wide": ["shot on 28mm f/4 lens, full-body framing"],
}
_POOL_CACHE = {"mtime": None, "data": _DEFAULT_POOLS}


def load_pools():
    """Load pose_pools.json (hot-reloaded on change); fall back to built-in defaults per key."""
    try:
        mtime = os.path.getmtime(_POOLS_PATH)
    except OSError:
        return _DEFAULT_POOLS
    if _POOL_CACHE["mtime"] != mtime:
        data = dict(_DEFAULT_POOLS)
        try:
            with open(_POOLS_PATH, encoding="utf-8") as fh:
                loaded = json.load(fh)
            for k, v in loaded.items():
                if k in _DEFAULT_POOLS and isinstance(v, list) and v:
                    data[k] = v
        except Exception as exc:
            print(f"[PoseAction] could not read pose_pools.json: {exc}")
        _POOL_CACHE.update(mtime=mtime, data=data)
    return _POOL_CACHE["data"]


class RefactoredPoseActionNode:
    """Refactored Pose & Action Node: Deterministic modulo sweeps (Tier 1-4) and explicit cinematic poses."""

    POSE_MODES = [
        "🔄 Full Master Sweep (1 Round: Tier 1 to Tier 4 - 50 Poses)",
        "🔁 Mega Dataset Sweep (5 Rounds - 250 Batch)",
        "🔁 Foundation Sweep (10 Rounds - 500 Batch)",
        "🔁 Enterprise Sweep (20 Rounds - 1000 Batch)",
        "🔁 Odyssey Sweep (30 Rounds - 1500 Batch)",
        "🔁 Matrix Sweep (40 Rounds - 2000 Batch)",
        "🎯 Tier 1: Sequential Sweep (15 Identity Anchors)",
        "💪 Tier 2: Sequential Sweep (10 Anatomy Ratios)",
        "👗 Tier 3: Sequential Sweep (15 Wardrobe Slots)",
        "🌐 Tier 4: Sequential Sweep (10 Spatial Environments)",
        "🎯 Tier 1: Identity Anchors (Close-Ups & 3D Head Angles)",
        "🔥 Tier 2: Raw Anatomy (Body Proportions, Mid/Full-Body & Realskin)",
        "👗 Tier 3: Wardrobe Agnosticism (Cowboy & Haute Couture/Casual/Business Mix)",
        "🌐 Tier 4: 3D Spatial Awareness (Full-Body, Back Views & Dynamic Action)",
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

    STYLE_PRESETS = ["Varied", "Natural", "Legacy Glam"]
    RATINGS = ["Mixed (legacy)", "SFW", "NSFW"]
    DYNAMIC_MODE_INDEX = 14

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "master_seed": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFFFFF}),
                "pose_action_mode": (cls.POSE_MODES, {"default": cls.POSE_MODES[6]}),
            },
            "optional": {
                "custom_pose_override": ("STRING", {"multiline": True, "default": "", "forceInput": True}),
                "style_preset": (cls.STYLE_PRESETS, {"default": "Varied"}),
                "content_rating": (cls.RATINGS, {"default": "Mixed (legacy)"}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("pose_prompt", "active_tier_tag", "camera_framing", "wardrobe_prompt", "scene_lighting_prompt", "expression_prompt")
    FUNCTION = "run"
    CATEGORY = "ZIT/Dataset Workstation"

    # Original 5 look-sets. Used only by the "Legacy Glam" preset so past datasets stay reproducible.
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

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _slug(text):
        return re.sub(r"_+", "_", re.sub(r"[^a-zA-Z0-9]", "_", text)).strip("_")

    def _cfg_slug(self, cfg):
        name = cfg.get("name", "")
        m = re.search(r"\((.*?)\)", name)
        return self._slug(m.group(1)) if m else self._slug(name)

    @classmethod
    def _tiers(cls):
        return {"T1": LORA_TIER1_ANCHORS, "T2": LORA_TIER2_ANATOMY,
                "T3": LORA_TIER3_WARDROBE, "T4": LORA_TIER4_SPATIAL}

    @classmethod
    def _sweep_rounds(cls):
        return {cls.POSE_MODES[i]: r for i, r in enumerate([1, 5, 10, 20, 30, 40])}

    def _resolve_slot(self, mode, seed):
        """Return (code, sub_idx, cfg, round_num, tag) for tier/sweep modes, else None."""
        tiers = self._tiers()
        sweeps = self._sweep_rounds()
        if mode in sweeps:
            max_rounds = sweeps[mode]
            all_slots = [(c, i, cfg) for c in ("T1", "T2", "T3", "T4") for i, cfg in enumerate(tiers[c])]
            if not all_slots:
                return None
            total = len(all_slots)
            round_num = ((seed // total) % max_rounds) + 1
            slot_idx = (seed + round_num * 17) % total if round_num > 5 else seed % total
            code, sub, cfg = all_slots[slot_idx]
            slug = self._cfg_slug(cfg)
            tag = f"R{round_num}_{code}_{sub+1:02d}_{slug}" if max_rounds > 1 else f"{code}_{sub+1:02d}_{slug}"
            return code, sub, cfg, round_num, tag
        m = re.search(r"Tier ([1-4])", mode)
        if m:
            code = f"T{m.group(1)}"
            lst = tiers[code]
            if not lst:
                return None
            total = len(lst)
            round_num = ((seed // total) % 5) + 1
            slot_idx = seed % total
            cfg = lst[slot_idx]
            prefix = f"R{round_num}_" if round_num > 1 else ""
            tag = f"{prefix}{code}_{slot_idx+1:02d}_{self._cfg_slug(cfg)}"
            return code, slot_idx, cfg, round_num, tag
        return None

    @staticmethod
    def _pick_camera(pools, kind, rng):
        return rng.choice(pools[f"camera_{kind}"])

    @staticmethod
    def _camera_kind_for_text(text):
        t = text.lower()
        if any(k in t for k in ("close up", "close-up", "macro", "portrait", "face")):
            return "close"
        if any(k in t for k in ("full body", "walking", "standing", "head to toe", "crouch")):
            return "wide"
        return "mid"

    # ------------------------------------------------------------------ composers
    def _compose_tier(self, preset, rng, pools, code, cfg, round_num):
        pose = cfg.get("pose", "").strip()
        physics = cfg.get("physics", "").strip()
        attire = cfg.get("attire", "")

        if preset == "Legacy Glam":
            mod = self.ROUND_MODULATIONS[((round_num - 1) % 5) + 1]
            if round_num > 5:
                mod = dict(mod)
                mod["env_tone"] = self.ROUND_MODULATIONS[((round_num * 3) % 5) + 1]["env_tone"]
            camera = mod["camera_85"] if code == "T1" else mod["camera_50"]
            base_exp = cfg.get("expression", "").strip()
            if round_num == 1 or not base_exp:
                exp = base_exp if base_exp else mod["exp_nuance"]
            else:
                exp = f"{base_exp}, {mod['exp_nuance']}"
            base_env = cfg.get("env", "").strip()
            lighting = f"{base_env or mod['env_tone']}, {mod['lighting']}"
            pose_prompt = ", ".join(p for p in [pose, exp, physics] if p)
            return pose_prompt, camera, attire, lighting, exp

        key = "natural" if preset == "Natural" else "varied"
        exp = rng.choice(pools[f"expressions_{key}"])
        light = rng.choice(pools[f"lighting_{key}"])
        cfg_env = cfg.get("env", "").strip()
        if key == "natural":
            env = rng.choice(pools["env_natural"])
        else:
            env = rng.choice([cfg_env, rng.choice(pools["env_varied"])]) if cfg_env else rng.choice(pools["env_varied"])
        kind = {"T1": "close", "T4": "wide"}.get(code, "mid")
        camera = self._pick_camera(pools, kind, rng)
        pose_prompt = ", ".join(p for p in [pose, physics] if p)
        return pose_prompt, camera, attire, f"{env}, {light}", exp

    def _compose_free(self, preset, rng, pools, mode, rating):
        sfw_p, nsfw_p = POSES_POOL_SFW, POSES_POOL_NSFW
        sfw_e, nsfw_e = EXPRESSIONS_POOL_SFW, EXPRESSIONS_POOL_NSFW
        is_dynamic = mode == self.POSE_MODES[self.DYNAMIC_MODE_INDEX]

        if is_dynamic:
            if rating == "SFW":
                poses = sfw_p
            elif rating == "NSFW":
                poses = nsfw_p
            else:
                poses = (sfw_p or []) + (nsfw_p or [])
            pose = rng.choice(poses or ["standing confidently"])
            tag = "dynamic_random"
        else:
            pose = mode
            tag = self._slug(mode[:30])

        if preset == "Legacy Glam":
            if rating == "SFW":
                exps = sfw_e
            elif rating == "NSFW":
                exps = nsfw_e
            else:
                exps = (sfw_e or []) + (nsfw_e or [])
            exp = rng.choice(exps or ["focused intense gaze"])
            camera = "cinematic 50mm framing" if is_dynamic else "cinematic framing with full headroom"
            return f"{pose}, {exp}", tag, camera, "", "", exp

        key = "natural" if preset == "Natural" else "varied"
        exp = rng.choice(pools[f"expressions_{key}"])
        env = rng.choice(pools["env_natural"] if key == "natural" else pools["env_varied"])
        light = rng.choice(pools[f"lighting_{key}"])
        camera = self._pick_camera(pools, self._camera_kind_for_text(pose), rng)
        return pose, tag, camera, "", f"{env}, {light}", exp

    # ------------------------------------------------------------------ entry
    def run(self, master_seed: int, pose_action_mode: str, custom_pose_override: str = "",
            style_preset: str = "Varied", content_rating: str = "Mixed (legacy)", **kwargs):
        if custom_pose_override and custom_pose_override.strip():
            return (custom_pose_override.strip(), "custom_override", "custom framing", "", "", "")

        if style_preset not in self.STYLE_PRESETS:
            style_preset = "Varied"
        rng = random.Random(master_seed)
        pools = load_pools()

        slot = self._resolve_slot(pose_action_mode, master_seed)
        if slot:
            code, _sub, cfg, round_num, tag = slot
            pose_prompt, camera, attire, lighting, exp = self._compose_tier(
                style_preset, rng, pools, code, cfg, round_num)
            return (pose_prompt, tag, camera, attire, lighting, exp)

        pose_prompt, tag, camera, attire, lighting, exp = self._compose_free(
            style_preset, rng, pools, pose_action_mode, content_rating)
        return (pose_prompt, tag, camera, attire, lighting, exp)
