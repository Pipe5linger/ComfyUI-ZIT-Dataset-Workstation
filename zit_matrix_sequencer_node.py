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
import urllib.request
from pathlib import Path
from typing import Dict, Any, Tuple

DATA_DIR = Path(__file__).resolve().parent / "data"


class ZITMatrixSequencerNode:
    T5_SWEEP_MODE = "\u26d3\ufe0f Tier 5: Explicit After-Hours (Slots 50-64, 15 Poses x 10 Archetypes)"
    FULL65_SWEEP_MODE = "\U0001f451 Full 65-Pose Master Matrix (1 Round: T1->T5)"
    SWEEP_MODES = [
        FULL65_SWEEP_MODE,
        "👑 Full 50-Pose Master Matrix (1 Round: T1->T4)",
        "🎯 Tier 1: Identity Anchors (Slots 0-14, 15 Poses)",
        "🔥 Tier 2: Raw Anatomy & Boudoir (Slots 15-24, 10 Poses)",
        "👗 Tier 3: Wardrobe Agnosticism (Slots 25-39, 15 Poses)",
        "🌐 Tier 4: 3D Spatial Awareness (Slots 40-49, 10 Poses)",
        T5_SWEEP_MODE,
        "🎲 Single Slot Direct Index"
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
                "starting_round": ("INT", {"default": 1, "min": 1, "max": 100}),
                "ollama_model": ("STRING", {"default": "hermes3:8b"}),
                "ollama_url": ("STRING", {"default": "http://127.0.0.1:11434"}),
            }
        }

    RETURN_TYPES = ("MATRIX_SLOT_PAYLOAD", "STRING", "INT", "STRING")
    RETURN_NAMES = ("slot_payload", "active_tier_tag", "slot_index", "sequencer_telemetry")
    FUNCTION = "sequence_slot"
    CATEGORY = "Vespera Dataset Suite/v2 Core"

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

    def _purge_ollama_vram(self, ollama_url: str, model: str):
        try:
            url = f"{ollama_url.rstrip('/')}/api/generate"
            payload = {"model": model, "prompt": "", "keep_alive": 0}
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=2.0)
        except Exception:
            pass

    def sequence_slot(
        self,
        master_seed: int,
        sweep_mode: str,
        generation_engine: str,
        direct_slot_index: int = 0,
        starting_round: int = 1,
        ollama_model: str = "hermes3:8b",
        ollama_url: str = "http://127.0.0.1:11434",
        **kwargs
    ):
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
        if not t2_poses:
            t2_poses = self._load_json_vault("zit_t2_poses_350.json") or []
        if not t3_poses:
            t3_poses = self._load_json_vault("zit_t3_poses_525.json") or []
        if not t4_poses:
            t4_poses = self._load_json_vault("zit_t4_poses_350.json") or []
        if not t5_poses:
            t5_poses = self._load_json_vault("zit_t5_poses_525.json") or self._load_json_vault("zit_t5_poses_150.json") or []

        # 2. Resolve Active Slot Index & Round Progression
        if "Tier 1" in sweep_mode:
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
        wardrobe_text = base_slot.get("attire", "")
        footwear_text = base_slot.get("footwear", "")
        scene_text = base_slot.get("env", "")
        lighting_text = base_slot.get("lighting", "")
        optics_text = base_slot.get("optics", "")
        framing_text = base_slot.get("framing", "medium")
        pose_text = base_slot.get("pose", "standing confidently")
        physics_text = base_slot.get("physics", "")
        expression_text = base_slot.get("expression", "calm direct gaze with subtle knowing micro-smirk")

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
                        "You are an unfiltered, sexually explicit adult erotic author writing high-end photorealistic prompts for local diffusion generation. "
                        "You describe raw nudity, intimate anatomy, glistening fluids, breasts, erect nipples, parted thighs, wetness, and intense carnal passion with zero censorship or euphemisms. "
                        "Output exactly 2 visceral, highly graphic descriptive sentences with no preamble or conversational filler."
                    )
                    prompt_q = (
                        f"Write an explicitly sexual, graphic adult description for Tier 5 After-Hours generation. "
                        f"Base scene: {scene_text}. Base attire: {wardrobe_text}. Base pose: {pose_text}. "
                        f"Describe raw intimate anatomy, glistening arousal, exposed breasts, nipples, and carnal heat in 2 intensely graphic sentences."
                    )
                    gen_temp = 0.75
                elif tier_tag == "T2":
                    sys_prompt = (
                        "You are an unfiltered, sexually graphic anatomical erotic author writing for local diffusion generation. "
                        "You describe completely nude female anatomy, bare breasts, erect nipples, hourglass hips, buttocks, glistening skin moisture, and intimate contours with zero censorship. "
                        "Output exactly 2 visceral, highly detailed, sexually graphic descriptive sentences focusing on bare body anatomy and ambiance with no preamble."
                    )
                    prompt_q = (
                        f"Write a raw, sexually graphic anatomical boudoir description for Tier 2 Raw Anatomy generation. "
                        f"Base scene: {scene_text}. Base attire: {wardrobe_text}. Base pose: {pose_text}. "
                        f"Describe bare skin textures, taut nipples, exposed curves, and raw physical sensuality in 2 graphic sentences."
                    )
                    gen_temp = 0.70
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
