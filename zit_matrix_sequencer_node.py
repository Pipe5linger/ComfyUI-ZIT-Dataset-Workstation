"""
Node    : ZITMatrixSequencerNode
Package : ComfyUI-Vespera-ZIT (v2.0 Core)
Purpose : Multi-round 5-tier matrix sequencer (65 Golden Pose Slots x 35 Rounds = 2,275 Uniquely Authored Poses).
          Features:
          1. Deterministic round & tier-relative slot progression (T1_S01_R01 .. T5_S15_R35)
          2. Zero prompt or physical pose collisions across 2,000+ renders
          3. Optional 'starting_round' widget allowing seamless resumption at any point in the sweep
          4. Strict bare-face enforcement on T1/T2, full variable styling on T3/T4/T5
          5. Dual-engine generation: ⚡ Deterministic JSON Vaults (0 VRAM) vs 🧠 Hybrid Ollama Synthesis (Auto-Purging VRAM)
"""

import os
import re
import json
import hashlib
import urllib.request
from pathlib import Path
from typing import Dict, Any, Tuple

try:
    from .zit_content_packs import is_adult_pack_enabled, load_adult_pack_json
except ImportError:
    from zit_content_packs import is_adult_pack_enabled, load_adult_pack_json

DATA_DIR = Path(__file__).resolve().parent / "data"


class ZITMatrixSequencerNode:
    T5_SWEEP_MODE = "📸 Tier 5: Candid Lifestyle & Micro-Expressions (Slots 50-64, 15 Poses)"
    FULL65_SWEEP_MODE = "\U0001f451 Full 65-Pose Master Matrix (1 Round: T1->T5)"
    SMOKE_2X_MODE = "🧪 Smoke Test 2x: 2 Per Tier (10 Poses: T1->T5)"
    SMOKE_5X_MODE = "🧪 Smoke Test 5x: 5 Per Tier (25 Poses: T1->T5)"
    SMOKE_2X_SLOTS = [0, 7, 15, 20, 25, 32, 40, 45, 50, 57]
    SMOKE_5X_SLOTS = [
        0, 3, 6, 9, 12,
        15, 17, 19, 21, 23,
        25, 28, 31, 34, 37,
        40, 42, 44, 46, 48,
        50, 53, 56, 59, 62,
    ]
    COSPLAY_ALL_MODE = "🎭 Cosplay Studio: All 9 Universes Sweep"
    COSPLAY_UNIVERSE_MODES = {
        "🎭 Cosplay: Star Wars (OT Canon & Legends)": "star_wars",
        "🎭 Cosplay: Parisian Noir & Hosiery Boudoir": "parisian_noir",
        "🎭 Cosplay: Black No. 1 Gothic Horror & Vampire": "gothic_horror",
        "🎭 Cosplay: USMC Scarlet-Gold Glamour": "usmc_glamour",
        "🎭 Cosplay: Dark Comic & Action (Catwoman/Selene)": "dark_comic",
        "🎭 Cosplay: Imperial Regalia, Dune & Frazetta": "regalia_dune_frazetta",
        "🎭 Cosplay: Lovecraftian Cthulhu & R'lyeh": "cthulhu",
        "🎭 Cosplay: Cyberpunk 2099 & Android Noir": "cyberpunk",
        "🎭 Cosplay: Grand Crossover Mashups": "crossovers",
        "🎭 Cosplay: Velvet Bondage, Fishnets & Ill Repose": "lingerie_fishnet_bondage",
        "🎭 Cosplay: Custom Local JSON Vault": "custom_local_json",
    }
    COSPLAY_SPICE_LEVELS = [
        "All Spice Levels (Mixed)",
        "Sensual Couture & Glamour",
        "Boudoir & Hosiery Focus",
        "Implied-Nude Fine Art",
    ]
    SWEEP_MODES = [
        FULL65_SWEEP_MODE,
        "👑 Full 50-Pose Master Matrix (1 Round: T1->T4)",
        SMOKE_2X_MODE,
        SMOKE_5X_MODE,
        "🎯 Tier 1: Identity Anchors (Slots 0-14, 15 Poses)",
        "🔥 Tier 2: Raw Anatomy & Boudoir (Slots 15-24, 10 Poses)",
        "👗 Tier 3: Wardrobe Agnosticism (Slots 25-39, 15 Poses)",
        "🌐 Tier 4: 3D Spatial Awareness (Slots 40-49, 10 Poses)",
        T5_SWEEP_MODE,
        "🎲 Single Slot Direct Index",
        COSPLAY_ALL_MODE,
        *COSPLAY_UNIVERSE_MODES.keys(),
    ]

    GENERATION_ENGINES = [
        "⚡ Deterministic JSON Vaults (0 VRAM, 100% Reproducible)",
        "🧠 Hybrid Ollama Synthesis (VRAM Auto-Purge keep_alive=0)"
    ]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "master_seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
                "sweep_mode": (cls.SWEEP_MODES, {"default": cls.FULL65_SWEEP_MODE}),
                "generation_engine": (cls.GENERATION_ENGINES, {"default": "⚡ Deterministic JSON Vaults (0 VRAM, 100% Reproducible)"}),
            },
            "optional": {
                "direct_slot_index": ("INT", {"default": 0, "min": 0, "max": 64}),
                "starting_round": ("INT", {"default": 1, "min": 1, "max": 100000}),
                "ollama_model": ("STRING", {"default": "hermes3:8b"}),
                "ollama_url": ("STRING", {"default": "http://127.0.0.1:11434"}),
                "cosplay_spice_level": (cls.COSPLAY_SPICE_LEVELS, {"default": "All Spice Levels (Mixed)"}),
                "custom_cosplay_vault_path": ("STRING", {"default": "", "multiline": False}),
            }
        }

    RETURN_TYPES = ("MATRIX_SLOT_PAYLOAD", "STRING", "INT", "STRING")
    RETURN_NAMES = ("slot_payload", "active_tier_tag", "slot_index", "sequencer_telemetry")
    FUNCTION = "sequence_slot"
    CATEGORY = "Dataset Workstation/Core"

    _VAULT_CACHE: Dict[str, Any] = {}

    def _load_json_vault(self, filename: str) -> dict:
        if filename in self._VAULT_CACHE:
            return self._VAULT_CACHE[filename]
        p = DATA_DIR / filename
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self._VAULT_CACHE[filename] = data
                    return data
            except Exception as e:
                print(f"[ZITMatrixSequencer] Error loading {filename}: {e}")
        return {}

    def _pick_shuffled_wardrobe(
        self, tier_tag: str, master_seed: int, slot_idx: int, round_number: int, fallback: str
    ) -> str:
        """Deterministically shuffle outfits from wardrobe_vault.json for T1/T3/T4/T5."""
        if tier_tag == "T2":
            return fallback
        wv_base = self._load_json_vault("wardrobe_vault.json")
        if not isinstance(wv_base, dict) or not wv_base:
            return fallback

        wv = dict(wv_base)
        if is_adult_pack_enabled():
            boudoir_extra = load_adult_pack_json("wardrobe_boudoir.json", {})
            if isinstance(boudoir_extra, dict):
                wv.update(boudoir_extra)

        pool = []
        for cat, items in wv.items():
            if not isinstance(items, list):
                continue
            # Keep intimate boudoir out of T1/T4/T5 unless it's T3 (Wardrobe Agnosticism)
            if tier_tag != "T3" and "Boudoir" in cat:
                continue
            pool.extend([x for x in items if isinstance(x, str) and x.strip()])

        if not pool:
            return fallback
        digest = hashlib.sha256(f"{master_seed}:{slot_idx}:{round_number}".encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "big") % len(pool)
        return pool[idx]

    @staticmethod
    def _sanitize_t3_t4_fields(
        tier_tag: str, pose_text: str, scene_text: str, lighting_text: str
    ) -> Tuple[str, str, str]:
        """Keep T3/T4 prompts subtle and conflict-free (no 3D jargon, Round variation glue, or clashing studio rigs)."""
        if tier_tag not in ("T3", "T4"):
            return pose_text, scene_text, lighting_text

        # Strip conflicting "Round variation N: ..." second-scene/pose suffixes
        p = re.sub(r"\s*Round variation\s+\d+\s*:.*$", "", pose_text or "", flags=re.IGNORECASE).strip()
        # Strip proportion-warping 3D/fisheye/editorial boilerplate
        strip_patterns = [
            r"Full[\s-]body shot(?:\s+from)?\s+head[\s-]to[\s-]toe\s+capturing\s+complete\s+3D\s+spatial\s+perspective\.?\s*",
            r"Dynamic high-fashion editorial pose\.?\s*",
            r",?\s*creating spatial tension between foreground and background\.?",
            r"\s*into the 3D scene\b",
            r"\b120 degrees\s*",
        ]
        for pat in strip_patterns:
            p = re.sub(pat, " ", p, flags=re.IGNORECASE)
        p = re.sub(r"\s+", " ", p).strip(" ,.")

        # Strip awkward leading "situated " so compiler doesn't emit "in situated ..."
        s = re.sub(r"^\s*situated\s+", "", (scene_text or "").strip(), flags=re.IGNORECASE).strip()

        # Replace harsh clashing studio lighting rigs on T3/T4 with subtle scene-coherent ambient light
        l = (lighting_text or "").strip()
        if re.search(r"ringlight|rembrandt|chiaroscuro", l, flags=re.IGNORECASE):
            l = "soft natural ambient light matching the surrounding environment"

        return p or "standing casually in a natural relaxed posture", s, l

    def _purge_ollama_vram(self, ollama_url: str, model: str):
        try:
            url = f"{ollama_url.rstrip('/')}/api/generate"
            payload = {"model": model, "prompt": "", "keep_alive": 0}
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=2.0)
        except Exception:
            pass

    def _sequence_cosplay_slot(
        self,
        master_seed: int,
        sweep_mode: str,
        generation_engine: str,
        starting_round: int,
        ollama_model: str,
        ollama_url: str,
        cosplay_spice_level: str,
        custom_cosplay_vault_path: str = "",
    ):
        """Sequences a Cosplay Studio scene across curated universes or a user-supplied local JSON vault."""
        cosplay_vault = self._load_json_vault("cosplay_themes_vault.json")
        target_universe = self.COSPLAY_UNIVERSE_MODES.get(sweep_mode)

        pool = []
        if target_universe == "custom_local_json":
            raw_path = (custom_cosplay_vault_path or "").strip().strip('"').strip("'")
            if raw_path:
                cand = Path(raw_path)
                if not cand.is_absolute():
                    cand = DATA_DIR / cand
                if cand.exists() and cand.is_file():
                    try:
                        with open(cand, "r", encoding="utf-8") as f:
                            custom_data = json.load(f)
                        if isinstance(custom_data, list):
                            for item in custom_data:
                                if isinstance(item, dict):
                                    entry = dict(item)
                                    entry.setdefault("_universe", cand.stem)
                                    pool.append(entry)
                        elif isinstance(custom_data, dict):
                            for ukey, items in custom_data.items():
                                if isinstance(items, list):
                                    for item in items:
                                        if isinstance(item, dict):
                                            entry = dict(item)
                                            entry.setdefault("_universe", ukey)
                                            pool.append(entry)
                    except Exception as e:
                        print(f"[ZITMatrixSequencer] Error loading custom cosplay vault '{cand}': {e}")
                else:
                    print(f"[ZITMatrixSequencer] Custom cosplay vault not found: '{cand}'")
        elif target_universe == "lingerie_fishnet_bondage":
            lfb_vault = self._load_json_vault("bondage_lingerie_vault.json")
            for item in lfb_vault.get("lingerie_fishnet_bondage", []):
                entry = dict(item)
                entry.setdefault("_universe", target_universe)
                pool.append(entry)
        elif target_universe:
            for item in cosplay_vault.get(target_universe, []):
                entry = dict(item)
                entry.setdefault("_universe", target_universe)
                pool.append(entry)
        else:
            for ukey, items in cosplay_vault.items():
                if isinstance(items, list):
                    for item in items:
                        entry = dict(item)
                        entry.setdefault("_universe", ukey)
                        pool.append(entry)

        spice_filter = None
        if "Couture" in cosplay_spice_level:
            spice_filter = "couture"
        elif "Boudoir" in cosplay_spice_level:
            if is_adult_pack_enabled():
                spice_filter = "boudoir"
            else:
                print("[ZITMatrixSequencer] Adult pack disabled; mapping Boudoir cosplay filter to Couture/Editorial.")
                spice_filter = "couture"
        elif "Implied-Nude" in cosplay_spice_level:
            spice_filter = "implied_nude"

        if spice_filter:
            filtered = [x for x in pool if x.get("spice") == spice_filter]
            if filtered:
                pool = filtered

        if not pool:
            pool = [{
                "name": "Cosplay_Fallback",
                "_universe": "parisian_noir",
                "tier": "T5",
                "spice": "boudoir",
                "framing": "cinematic widescreen 16:9",
                "pose": "lounging in a confident hourglass silhouette",
                "expression": "captivating Parisian half-smirk",
                "wardrobe": "plunging black Chantilly lace corset and ultra-sheer glossy black pantyhose",
                "footwear": "red-sole patent stilettos",
                "env": "candlelit Parisian penthouse overlooking midnight rain",
                "lighting": "warm candlelit chiaroscuro",
                "optics": "50mm raw film photograph",
            }]

        total = len(pool)
        idx = (int(master_seed) + max(0, int(starting_round) - 1)) % total
        round_number = (int(master_seed) // total) + int(starting_round)
        base_slot = pool[idx]

        tier_tag = base_slot.get("tier", "T5")
        scene_text = base_slot.get("env", "")
        wardrobe_text = base_slot.get("wardrobe", "")
        footwear_text = base_slot.get("footwear", "")
        lighting_text = base_slot.get("lighting", "")
        optics_text = base_slot.get("optics", "35mm anamorphic raw film photograph")
        framing_text = base_slot.get("framing", "cinematic widescreen 16:9")
        pose_text = base_slot.get("pose", "standing in a poised hourglass silhouette")
        expression_text = base_slot.get("expression", "captivating subtle half-smirk")
        universe_tag = base_slot.get("_universe", "cosplay")

        ollama_status_log = "Cosplay Vault"
        if "Hybrid Ollama" in generation_engine:
            target_model = (ollama_model or "").strip()
            if not target_model or "http" in target_model or "127.0.0.1" in target_model:
                target_model = "hermes3:8b"
            clean_url = (ollama_url or "").strip()
            if not clean_url or not clean_url.startswith("http"):
                clean_url = "http://127.0.0.1:11434"
            try:
                print(f"\n[ZITMatrixSequencer] 🎭 Calling Ollama ({target_model}) for Cosplay [{universe_tag}:{base_slot.get('name')}]...")
                sys_prompt = (
                    "You are an acclaimed cinema art director crafting atmospheric, tasteful sensual fine-art cosplay photography descriptions. "
                    "Expand only environmental textures, mood, and practical lighting in 2 vivid descriptive sentences with no preamble."
                )
                prompt_q = (
                    f"Universe: {universe_tag}. Base scene: {scene_text}. Wardrobe: {wardrobe_text}. Lighting: {lighting_text}. "
                    "Add 2 rich sentences of atmospheric set dressing, reflections, and cinematic lighting detail."
                )
                req_payload = {
                    "model": target_model,
                    "system": sys_prompt,
                    "prompt": prompt_q,
                    "stream": False,
                    "options": {"num_predict": 220, "temperature": 0.55},
                }
                req = urllib.request.Request(
                    f"{clean_url.rstrip('/')}/api/generate",
                    data=json.dumps(req_payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=45.0) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    raw_synth = data.get("response", "").strip()
                    synth_resp = raw_synth.split("</think>")[-1].strip() if "</think>" in raw_synth else re.sub(r"<think>.*?</think>", "", raw_synth, flags=re.DOTALL).strip()
                    synth_resp = re.sub(r'^(Here (is|are)[^:]*:|Sure,?[^:]*:)\s*', '', synth_resp, flags=re.IGNORECASE).strip(' "\'\n\r')
                    if synth_resp:
                        scene_text = f"{scene_text}, {synth_resp}"
                        ollama_status_log = f"🧠 Ollama Cosplay ({target_model}) ✅"
            except Exception as e:
                ollama_status_log = f"⚠️ Ollama Fallback ({e})"
            finally:
                self._purge_ollama_vram(clean_url, target_model)

        payload = {
            "slot_id": idx,
            "slot_in_tier": idx + 1,
            "round_number": round_number,
            "tier": tier_tag,
            "framing": framing_text,
            "pose": pose_text,
            "expression": expression_text,
            "is_bare_face": False,
            "skip_wardrobe_guard": True,
            "wardrobe": wardrobe_text,
            "footwear": footwear_text,
            "scene": scene_text,
            "lighting": lighting_text,
            "optics": optics_text,
            "seed": master_seed,
            "pose_name": base_slot.get("name", f"Cosplay_{idx+1:02d}"),
            "pose_index": idx,
            "archetype_block": round_number - 1,
            "physics": "",
            "universe": universe_tag,
            "spice": base_slot.get("spice", "couture"),
        }

        telemetry = (
            f"🎭 {base_slot.get('name')} [{universe_tag} · {base_slot.get('spice')}] | "
            f"Slot {idx+1}/{total} | Tier: {tier_tag} | Engine: {ollama_status_log} | Seed: {master_seed}"
        )
        return (payload, tier_tag, idx, telemetry)

    def sequence_slot(
        self,
        master_seed: int,
        sweep_mode: str,
        generation_engine: str,
        direct_slot_index: int = 0,
        starting_round: int = 1,
        ollama_model: str = "hermes3:8b",
        ollama_url: str = "http://127.0.0.1:11434",
        cosplay_spice_level: str = "All Spice Levels (Mixed)",
        custom_cosplay_vault_path: str = "",
        **kwargs
    ):
        if sweep_mode == self.COSPLAY_ALL_MODE or sweep_mode in self.COSPLAY_UNIVERSE_MODES:
            return self._sequence_cosplay_slot(
                master_seed=master_seed,
                sweep_mode=sweep_mode,
                generation_engine=generation_engine,
                starting_round=starting_round,
                ollama_model=ollama_model,
                ollama_url=ollama_url,
                cosplay_spice_level=cosplay_spice_level,
                custom_cosplay_vault_path=custom_cosplay_vault_path,
            )

        # 1. Load Master 2,275 Pose Vault (35 rounds x 65 slots)
        matrix_vault = self._load_json_vault("zit_matrix_poses_2275.json")
        t1_poses = matrix_vault.get("tier1", [])
        t2_poses = matrix_vault.get("tier2", [])
        t3_poses = matrix_vault.get("tier3", [])
        t4_poses = matrix_vault.get("tier4", [])
        t5_poses = matrix_vault.get("tier5", [])

        # Fallback to granular files if monolithic file is not loaded
        if not t1_poses:
            t1_poses = self._load_json_vault("zit_t1_poses_525.json") or []
        if is_adult_pack_enabled():
            t2_poses = load_adult_pack_json("tier2_adult_poses_350.json") or t2_poses
        if not t2_poses:
            t2_poses = self._load_json_vault("zit_t2_poses_350.json") or []
        if not t3_poses:
            t3_poses = self._load_json_vault("zit_t3_poses_525.json") or []
        if not t4_poses:
            t4_poses = self._load_json_vault("zit_t4_poses_350.json") or []
        if not t5_poses:
            t5_poses = self._load_json_vault("zit_t5_poses_525.json") or (
                load_adult_pack_json("zit_t5_poses_150.json") if is_adult_pack_enabled() else []
            ) or []

        # 2. Resolve Active Slot Index & Round Progression
        if sweep_mode == self.SMOKE_2X_MODE or "Smoke Test 2x" in sweep_mode:
            active_slot_idx = self.SMOKE_2X_SLOTS[master_seed % len(self.SMOKE_2X_SLOTS)]
            round_number = (master_seed // len(self.SMOKE_2X_SLOTS)) + starting_round
        elif sweep_mode == self.SMOKE_5X_MODE or "Smoke Test 5x" in sweep_mode:
            active_slot_idx = self.SMOKE_5X_SLOTS[master_seed % len(self.SMOKE_5X_SLOTS)]
            round_number = (master_seed // len(self.SMOKE_5X_SLOTS)) + starting_round
        elif "Tier 1" in sweep_mode:
            active_slot_idx = master_seed % 15
            round_number = (master_seed // 15) + starting_round
        elif "Tier 2" in sweep_mode:
            active_slot_idx = 15 + (master_seed % 10)
            round_number = (master_seed // 10) + starting_round
        elif "Tier 3" in sweep_mode:
            active_slot_idx = 25 + (master_seed % 15)
            round_number = (master_seed // 15) + starting_round
        elif "Tier 4" in sweep_mode:
            active_slot_idx = 40 + (master_seed % 10)
            round_number = (master_seed // 10) + starting_round
        elif "Tier 5" in sweep_mode:
            active_slot_idx = 50 + (master_seed % 15)
            round_number = (master_seed // 15) + starting_round
        elif "65-Pose" in sweep_mode:
            active_slot_idx = master_seed % 65
            round_number = (master_seed // 65) + starting_round
        elif "Single Slot" in sweep_mode:
            active_slot_idx = direct_slot_index % 65
            round_number = master_seed + starting_round
        else: # Full 50-Pose Master Matrix
            active_slot_idx = master_seed % 50
            round_number = (master_seed // 50) + starting_round

        # 3. Resolve Tier and Tier-Relative Slot (1-indexed for human readability: S01..S15)
        if active_slot_idx < 15:
            tier_tag = "T1"
            slot_in_tier = active_slot_idx + 1
            tier_pool = t1_poses
            tier_slot_count = 15
        elif active_slot_idx < 25:
            tier_tag = "T2"
            slot_in_tier = (active_slot_idx - 15) + 1
            tier_pool = t2_poses
            tier_slot_count = 10
        elif active_slot_idx < 40:
            tier_tag = "T3"
            slot_in_tier = (active_slot_idx - 25) + 1
            tier_pool = t3_poses
            tier_slot_count = 15
        elif active_slot_idx < 50:
            tier_tag = "T4"
            slot_in_tier = (active_slot_idx - 40) + 1
            tier_pool = t4_poses
            tier_slot_count = 10
        else:
            tier_tag = "T5"
            slot_in_tier = (active_slot_idx - 50) + 1
            tier_pool = t5_poses
            tier_slot_count = 15

        # 4. Fetch the Round-Specific Pose from the 2,275 Matrix Vault
        block_idx = max(0, round_number - 1)
        base_slot = {}
        if tier_pool:
            pose_idx = (block_idx * tier_slot_count + (slot_in_tier - 1)) % len(tier_pool)
            base_slot = dict(tier_pool[pose_idx])
        else:
            # Emergency legacy fallback if vaults are completely missing
            legacy_slots = self._load_json_vault("zit_50_pose_slots.json")
            if isinstance(legacy_slots, dict) and "tier" + tier_tag[-1] in legacy_slots:
                arr = legacy_slots["tier" + tier_tag[-1]]
                base_slot = dict(arr[(slot_in_tier - 1) % len(arr)])
            else:
                base_slot = {"pose": f"pose_{active_slot_idx}", "framing": "medium"}

        # 5. Determine Bare-Face vs. Variable Rules by Tier
        is_bare_face = (tier_tag in ["T1", "T2"])

        # 6. Extract Wardrobe, Scene, Lighting & Optics
        raw_attire = base_slot.get("attire", "")
        wardrobe_text = self._pick_shuffled_wardrobe(
            tier_tag, master_seed, active_slot_idx, round_number, raw_attire
        )
        footwear_text = base_slot.get("footwear", "")
        scene_text = base_slot.get("env", "")
        lighting_text = base_slot.get("lighting", "")
        optics_text = base_slot.get("optics", "")
        framing_text = base_slot.get("framing", "medium")
        pose_text = base_slot.get("pose", "standing confidently")
        physics_text = base_slot.get("physics", "")
        expression_text = base_slot.get("expression", "calm direct gaze with subtle knowing micro-smirk")

        # 6b. Subtlety & de-confliction safeguard for T3 & T4 only (T1/T2/T5 untouched)
        pose_text, scene_text, lighting_text = self._sanitize_t3_t4_fields(
            tier_tag, pose_text, scene_text, lighting_text
        )

        # 7. Hybrid Ollama Synthesis (if requested)
        ollama_status_log = "Deterministic Vault"
        if "Hybrid Ollama" in generation_engine:
            target_model = (ollama_model or "").strip()
            # Guard against shifted front-end widgets or invalid inputs
            if not target_model or "http" in target_model or "127.0.0.1" in target_model or target_model in ("qwen2.5:7b-instruct", "deepseek-r1-abliterated:qwen8b"):
                target_model = "hermes3:8b"
            
            clean_url = (ollama_url or "").strip()
            if not clean_url or not clean_url.startswith("http"):
                clean_url = "http://127.0.0.1:11434"

            try:
                print(f"\n[ZITMatrixSequencer] 🧠 Calling Ollama ({target_model}) for {tier_tag}_S{slot_in_tier:02d}_R{round_number:02d}...")
                # Directives tailored for adult/explicit tiers vs standard tiers
                if tier_tag == "T5":
                    sys_prompt = (
                        "You are a candid documentary lifestyle photographer directing natural, unposed 35mm street and interior photography. "
                        "Output exactly 2 concise, grounded descriptive sentences capturing authentic natural light, subtle filmic ambience, and relaxed everyday realism with no preamble."
                    )
                    prompt_q = (
                        f"Refine this candid lifestyle scene for Tier 5 Candid Lifestyle & Micro-Expressions. "
                        f"Base scene: {scene_text}. Base attire: {wardrobe_text}. Base pose: {pose_text}. "
                        f"Describe natural ambient light, realistic dry-matte skin texture, and lived-in environmental details in 2 concise sentences."
                    )
                    gen_temp = 0.45
                elif tier_tag == "T2":
                    adult_directive = None
                    if is_adult_pack_enabled():
                        pools = load_adult_pack_json("zit_adult_pools.json", {}) or {}
                        adult_directive = pools.get("OLLAMA_T2_ADULT_DIRECTIVE")
                    if isinstance(adult_directive, dict) and adult_directive.get("sys_prompt") and adult_directive.get("prompt_q_template"):
                        sys_prompt = adult_directive["sys_prompt"]
                        prompt_q = adult_directive["prompt_q_template"].format(
                            scene_text=scene_text,
                            wardrobe_text=wardrobe_text,
                            pose_text=pose_text,
                        )
                    else:
                        sys_prompt = (
                            "You are an editorial studio figure-study director crafting grounded anatomical posture and studio lighting descriptions for local diffusion generation. "
                            "Output exactly 2 concise descriptive sentences focusing on posture geometry, fitted studio attire, natural skin micro-texture, and directional studio illumination with no preamble."
                        )
                        prompt_q = (
                            f"Write a clean editorial figure-study description for Tier 2 Form & Posture generation. "
                            f"Base scene: {scene_text}. Base attire: {wardrobe_text}. Base pose: {pose_text}. "
                            f"Describe balanced anatomical lines, subtle fabric tension, and natural studio key lighting in 2 concise sentences."
                        )
                    gen_temp = 0.70 if is_adult_pack_enabled() else 0.45
                else:
                    sys_prompt = (
                        "You are an evocative, cinematic fashion and environment director for photorealistic character generation. "
                        "Output exactly 2 concise, cinematic descriptive sentences describing lighting, textures, optics, and ambient environment with no preamble."
                    )
                    prompt_q = (
                        f"Refine this scene and wardrobe for Tier {tier_tag} ({'bare natural facial portrait' if is_bare_face else 'high-fashion sensual styling'}). "
                        f"Base scene: {scene_text}. Base attire: {wardrobe_text}. "
                        f"Output exactly 2 concise, cinematic sentences describing lighting and background environment."
                    )
                    gen_temp = 0.40

                req_payload = {
                    "model": target_model,
                    "system": sys_prompt,
                    "prompt": prompt_q,
                    "stream": False,
                    "options": {"num_predict": 250, "temperature": gen_temp}
                }
                req = urllib.request.Request(
                    f"{clean_url.rstrip('/')}/api/generate",
                    data=json.dumps(req_payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req, timeout=45.0) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    raw_synth = data.get("response", "").strip()
                    
                    # Extract content after </think> if present, or strip <think>...</think>
                    if "</think>" in raw_synth:
                        synth_resp = raw_synth.split("</think>")[-1].strip()
                    else:
                        synth_resp = re.sub(r"<think>.*?</think>", "", raw_synth, flags=re.DOTALL).strip()
                    
                    # Clean conversational cruft
                    synth_resp = re.sub(r'^(Here (is|are) (the )?(\w+ )?sentences?:?|Sure,? here are:?|Okay,?:?)\s*', '', synth_resp, flags=re.IGNORECASE).strip(' "\'\n\r')
                    
                    if synth_resp:
                        scene_text = f"{scene_text}. {synth_resp}"
                        ollama_status_log = f"🧠 Ollama ({target_model}) ✅"
                        print(f"[ZITMatrixSequencer] ✅ Ollama Synthesized: {synth_resp[:100]}...")
                    else:
                        print(f"[ZITMatrixSequencer] ⚠️ Ollama returned empty response, keeping base vault scene")
            except Exception as e:
                print(f"[ZITMatrixSequencer] ⚠️ Ollama synthesis fallback: {e}")
                ollama_status_log = f"⚠️ Ollama Fallback ({e})"
            finally:
                # Immediate PyTorch CUDA / Ollama memory release
                self._purge_ollama_vram(clean_url, target_model)

        # 8. Assemble Full Standardized Payload
        payload = {
            "slot_id": active_slot_idx,
            "slot_in_tier": slot_in_tier,
            "round_number": round_number,
            "tier": tier_tag,
            "framing": framing_text,
            "pose": pose_text,
            "expression": expression_text,
            "is_bare_face": is_bare_face,
            "wardrobe": wardrobe_text,
            "footwear": footwear_text,
            "scene": scene_text,
            "lighting": lighting_text,
            "optics": optics_text,
            "seed": master_seed,
            "pose_name": base_slot.get("name", f"{tier_tag}_S{slot_in_tier:02d}_R{round_number:02d}"),
            "pose_index": base_slot.get("pose_index", active_slot_idx),
            "archetype_block": block_idx,
            "physics": physics_text
        }

        telemetry = (
            f"🎬 {tier_tag}_S{slot_in_tier:02d}_R{round_number:02d} (Global #{active_slot_idx:02d}) | "
            f"Framing: {framing_text} | Engine: {ollama_status_log} | "
            f"Round: {round_number} | Seed: {master_seed}"
        )

        return (payload, tier_tag, active_slot_idx, telemetry)
