"""
ZIT Hyper LoRA Loader (Forge) - ComfyUI-Vespera-ZIT
==================================================
Unified High-Performance LoRA Engine for Z-Image Turbo workflows:
- Interactive On-Canvas Tabbed UI with T1 (Portraits), T2 (Boudoir), T3 (Couture), T4 (Spatial)
- Full Live Synchronization with Recipe JSONs (Phase 1, Phase 2, Phase 3)
- Dedicated Master Identity Lock with independent strength control
- Automatic Safetensors Metadata Trigger-Word Harvesting
- ZIT Anti-Burn Dynamic Weight Limiter (Protects 4-step Turbo latents from blowout)
- Native ComfyUI Model/CLIP Patching with In-Memory Tensor Caching (_LORA_WEIGHTS_CACHE)
- Outputs: MODEL, CLIP, stack_report, trigger_tags
"""

import os
import sys
import json
import struct
import copy
import re
from pathlib import Path

import comfy.sd
import comfy.utils
import folder_paths

try:
    from aiohttp import web
    from server import PromptServer
    _HAS_PROMPT_SERVER = True
except Exception:
    _HAS_PROMPT_SERVER = False

DATA_DIR = Path(__file__).resolve().parent / "data"
DEFAULT_PHASE = "Phase 1"

# In-memory caches to prevent repeated disk I/O
_LORA_WEIGHTS_CACHE = {}
_TRIGGER_CACHE = {}
_RECIPE_CACHE = {}
_LIVE_STAGED = {}
_UNSAVED = {}
_STAGED_REVISION = 0


def _get_available_loras():
    try:
        return folder_paths.get_filename_list("loras")
    except Exception:
        return []


def _norm_phase(phase) -> str:
    p = str(phase or DEFAULT_PHASE).strip()
    if p in ("1", "2", "3"):
        p = f"Phase {p}"
    return p if p in ("Phase 1", "Phase 2", "Phase 3") else DEFAULT_PHASE


def _phase_recipe_path(phase: str) -> Path:
    p_clean = _norm_phase(phase).replace(" ", "").lower()
    candidate = DATA_DIR / f"tier_lora_recipes_{p_clean}.json"
    if candidate.exists():
        return candidate
    candidate_phase1 = DATA_DIR / "tier_lora_recipes_phase1.json"
    if candidate_phase1.exists():
        return candidate_phase1
    return DATA_DIR / "tier_lora_recipes.json"


def _resolve_recipe_path(custom_path: str = "", phase: str = DEFAULT_PHASE) -> Path:
    """Resolve explicit custom recipe path first, falling back to phase-specific JSON."""
    if custom_path and str(custom_path).strip():
        cp = Path(str(custom_path).strip())
        if cp.is_absolute():
            return cp
        rel_repo = Path(__file__).resolve().parent / cp
        if rel_repo.exists() or ("/" in str(cp) or "\\" in str(cp)):
            return rel_repo
        rel_data = DATA_DIR / cp.name
        if rel_data.exists():
            return rel_data
        if folder_paths:
            rel_comfy = Path(folder_paths.base_path) / cp
            if rel_comfy.exists():
                return rel_comfy
        return rel_data
    return _phase_recipe_path(phase)


if _HAS_PROMPT_SERVER and getattr(PromptServer, "instance", None) is not None:

    @PromptServer.instance.routes.get("/vespera/tier_recipes")
    async def api_get_tier_recipes(request):
        ph = _norm_phase(request.query.get("phase", "Phase 1"))
        custom_path = str(request.query.get("custom_path", "") or "").strip()
        target_path = _resolve_recipe_path(custom_path, ph)
        cache_key = str(target_path)
        disk_data = _load_recipe_json(custom_path, ph, "")
        active = copy.deepcopy(_LIVE_STAGED[cache_key]) if cache_key in _LIVE_STAGED else copy.deepcopy(disk_data)
        return web.json_response({
            "status": "ok",
            "phase": ph,
            "recipe_file": target_path.name,
            "recipe": active,
            "saved_recipe": disk_data,
            "has_unsaved_changes": bool(_UNSAVED.get(cache_key, False)),
            "revision": _STAGED_REVISION,
            "available_loras": _get_available_loras()
        })

    @PromptServer.instance.routes.post("/vespera/tier_recipes/stage")
    async def api_stage_tier_recipes(request):
        global _STAGED_REVISION
        try:
            body = await request.json()
            ph = _norm_phase(body.get("phase", "Phase 1"))
            custom_path = str(body.get("custom_path", "") or "").strip()
            target_path = _resolve_recipe_path(custom_path, ph)
            cache_key = str(target_path)
            recipe_payload = body.get("recipe")
            if not isinstance(recipe_payload, dict) or "tiers" not in recipe_payload:
                return web.json_response({"status": "error", "message": "Invalid recipe payload structure"}, status=400)
            _LIVE_STAGED[cache_key] = copy.deepcopy(recipe_payload)
            _UNSAVED[cache_key] = True
            _STAGED_REVISION += 1
            return web.json_response({
                "status": "ok",
                "phase": ph,
                "recipe_file": target_path.name,
                "has_unsaved_changes": True,
                "revision": _STAGED_REVISION,
            })
        except Exception as e:
            return web.json_response({"status": "error", "message": str(e)}, status=500)

    @PromptServer.instance.routes.post("/vespera/tier_recipes/save")
    async def api_save_tier_recipes(request):
        global _STAGED_REVISION
        try:
            body = await request.json()
            ph = _norm_phase(body.get("phase", "Phase 1"))
            custom_path = str(body.get("custom_path", "") or "").strip()
            target_path = _resolve_recipe_path(custom_path, ph)
            cache_key = str(target_path)
            recipe_payload = body.get("recipe")
            if not isinstance(recipe_payload, dict) or "tiers" not in recipe_payload:
                if cache_key in _LIVE_STAGED:
                    recipe_payload = _LIVE_STAGED[cache_key]
                else:
                    return web.json_response({"status": "error", "message": "No valid recipe payload to save"}, status=400)

            target_path.parent.mkdir(parents=True, exist_ok=True)
            with open(target_path, "w", encoding="utf-8") as f:
                json.dump(recipe_payload, f, indent=2, ensure_ascii=False)

            _RECIPE_CACHE[cache_key] = {"mtime": os.path.getmtime(target_path), "data": copy.deepcopy(recipe_payload)}
            _LIVE_STAGED[cache_key] = copy.deepcopy(recipe_payload)
            _UNSAVED[cache_key] = False
            _STAGED_REVISION += 1
            print(f"[ZIT HyperLoader] Saved {ph} recipes to disk: {target_path}")
            return web.json_response({
                "status": "ok", "phase": ph, "recipe_file": target_path.name, "has_unsaved_changes": False,
                "revision": _STAGED_REVISION, "recipe": recipe_payload,
                "message": f"Saved permanently to {target_path.name}"
            })
        except Exception as e:
            return web.json_response({"status": "error", "message": str(e)}, status=500)

    @PromptServer.instance.routes.post("/vespera/tier_recipes/revert")
    async def api_revert_tier_recipes(request):
        global _STAGED_REVISION
        try:
            try:
                body = await request.json()
            except Exception:
                body = {}
            ph = _norm_phase(body.get("phase", "Phase 1"))
            custom_path = str(body.get("custom_path", "") or "").strip()
            target_path = _resolve_recipe_path(custom_path, ph)
            cache_key = str(target_path)
            _RECIPE_CACHE.pop(cache_key, None)
            disk_data = _load_recipe_json(custom_path, ph, "")
            _LIVE_STAGED.pop(cache_key, None)
            _UNSAVED[cache_key] = False
            _STAGED_REVISION += 1
            return web.json_response({"status": "ok", "phase": ph, "recipe_file": target_path.name, "has_unsaved_changes": False,
                                      "revision": _STAGED_REVISION, "recipe": disk_data})
        except Exception as e:
            return web.json_response({"status": "error", "message": str(e)}, status=500)


def _load_recipe_json(custom_path: str = "", phase_config=None, live_json: str = "") -> dict:
    """Loads recipe JSON prioritizing live_json -> custom_path -> phase_config -> default."""
    if live_json and live_json.strip():
        try:
            return json.loads(live_json)
        except Exception as e:
            print(f"[ZIT HyperLoader] Error parsing live_recipe_json: {e}")

    phase = DEFAULT_PHASE
    if isinstance(phase_config, dict):
        phase = phase_config.get("phase", DEFAULT_PHASE)
    elif isinstance(phase_config, str) and phase_config.strip():
        phase = phase_config.strip()

    target_path = _resolve_recipe_path(custom_path, phase)
    if not target_path.exists():
        target_path = _phase_recipe_path(phase)

    if not target_path.exists():
        print(f"[!] Warning: Recipe JSON not found at: {target_path}")
        return {}

    try:
        mtime = os.path.getmtime(target_path)
        cached = _RECIPE_CACHE.get(str(target_path))
        if cached and cached["mtime"] == mtime:
            return copy.deepcopy(cached["data"])

        data = json.loads(target_path.read_text(encoding="utf-8"))
        _RECIPE_CACHE[str(target_path)] = {"mtime": mtime, "data": data}
        return copy.deepcopy(data)
    except Exception as e:
        print(f"[ZIT HyperLoader] Failed reading recipe JSON ({target_path}): {e}")
        return {}


def extract_lora_triggers(lora_path_str: str) -> list:
    """Extracts trained trigger words directly from safetensors metadata header."""
    if not lora_path_str:
        return []
    if lora_path_str in _TRIGGER_CACHE:
        return _TRIGGER_CACHE[lora_path_str]

    path = Path(lora_path_str)
    if not path.is_file():
        return []

    triggers = []
    try:
        with open(path, "rb") as f:
            raw_len = f.read(8)
            if len(raw_len) < 8:
                return []
            header_len = struct.unpack("<Q", raw_len)[0]
            header = json.loads(f.read(header_len).decode("utf-8"))
            meta = header.get("__metadata__", {})

            # 1. Official modelspec trigger phrase
            tp = meta.get("modelspec.trigger_phrase")
            if tp and isinstance(tp, str):
                t_str = tp.strip()
                if t_str and t_str not in triggers:
                    triggers.append(t_str)

            # 2. Tag frequency dictionary (ss_tag_frequency)
            tf_str = meta.get("ss_tag_frequency")
            if tf_str:
                tf = json.loads(tf_str) if isinstance(tf_str, str) else tf_str
                if isinstance(tf, dict):
                    for _, tag_dict in tf.items():
                        if isinstance(tag_dict, dict):
                            sorted_tags = sorted(tag_dict.items(), key=lambda x: x[1], reverse=True)
                            for tag, _ in sorted_tags[:3]:
                                t_clean = str(tag).strip()
                                if t_clean.lower() not in {"1girl", "solo", "female", "woman", "person", ""} and t_clean not in triggers:
                                    triggers.append(t_clean)

            # 3. Trained words list
            tw = meta.get("trained_words")
            if tw and isinstance(tw, str):
                for w in tw.split(","):
                    w_clean = w.strip()
                    if w_clean and w_clean not in triggers:
                        triggers.append(w_clean)
    except Exception:
        pass

    _TRIGGER_CACHE[lora_path_str] = triggers
    return triggers


class ZITHyperLoRALoaderNode:
    """
    Unified LoRA Power Loader with Interactive Tabbed UI for Tiers 1-4,
    Auto-Trigger Harvesting, and Anti-Burn Latent Protection.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": ("MODEL",),
                "clip": ("CLIP",),
                "active_tier_tag": ("STRING", {
                    "default": "T1",
                    "multiline": False
                }),
                "tier_override": ([
                    "Auto (From Tag)",
                    "Tier 1: Portraits",
                    "Tier 2: Anatomy",
                    "Tier 3: Couture",
                    "Tier 4: Spatial",
                    "Tier 5: Explicit",
                    "Bypass (Raw Model)"
                ], {
                    "default": "Auto (From Tag)"
                }),
                "set_exploration_mode": ([
                    "Auto-Cycle Sets (Modulo Seed)",
                    "Locked Active Set",
                    "Force Set A (Analog Naturalist)",
                    "Force Set B (Raw Sculptor)",
                    "Force Set C (Editorial Photolab)",
                    "Bypass Sets (Use Raw Tier Recipe)"
                ], {
                    "default": "Auto-Cycle Sets (Modulo Seed)"
                }),
                "weight_jitter_bracket": ("FLOAT", {
                    "default": 0.0,
                    "min": 0.0,
                    "max": 0.20,
                    "step": 0.01,
                    "display": "slider"
                }),
                "master_identity_weight": ("FLOAT", {
                    "default": 1.0,
                    "min": 0.0,
                    "max": 2.0,
                    "step": 0.05,
                    "display": "slider"
                }),
                "tier_stack_multiplier": ("FLOAT", {
                    "default": 1.0,
                    "min": 0.0,
                    "max": 2.0,
                    "step": 0.05,
                    "display": "slider"
                }),
                "anti_burn_limiter": ([
                    "Auto Normalization (2.0 max)",
                    "Auto Normalization (1.8 max)",
                    "Auto Normalization (1.5 max)",
                    "Strict Limiter (1.2 max)",
                    "High Headroom (2.5 max)",
                    "Off"
                ], {
                    "default": "Auto Normalization (2.0 max)"
                }),
            },
            "optional": {
                "seed": ("INT", {"forceInput": True}),
                "slot_payload": ("MATRIX_SLOT_PAYLOAD",),
                "custom_recipe_path": ("STRING", {
                    "default": "",
                    "multiline": False
                }),
                "live_recipe_json": ("STRING", {
                    "default": "",
                    "multiline": True
                }),
                "phase_config": ("PHASE_CONFIG",)
            }
        }

    RETURN_TYPES = ("MODEL", "CLIP", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("MODEL", "CLIP", "stack_report", "trigger_tags", "active_lora_stack")
    FUNCTION = "route_and_apply_loras"
    CATEGORY = "ZIT Dataset Workstation/LoRA"

    @classmethod
    def IS_CHANGED(cls, custom_recipe_path: str = "", live_recipe_json: str = "", phase_config=None, **kwargs):
        try:
            import hashlib
            h = hashlib.md5()
            if live_recipe_json and str(live_recipe_json).strip():
                h.update(str(live_recipe_json).encode("utf-8"))
                return h.hexdigest()
            p = _resolve_recipe_path(custom_recipe_path, phase_config.get("phase") if isinstance(phase_config, dict) else DEFAULT_PHASE)
            mtime = os.path.getmtime(p) if p.exists() else 0
            h.update(f"{p}|{mtime}".encode("utf-8"))
            return h.hexdigest()
        except Exception:
            pass
        return float("nan")

    def route_and_apply_loras(
        self,
        model,
        clip,
        active_tier_tag: str,
        tier_override: str,
        set_exploration_mode: str = "Auto-Cycle Sets (Modulo Seed)",
        weight_jitter_bracket: float = 0.0,
        master_identity_weight: float = 1.0,
        tier_stack_multiplier: float = 1.0,
        anti_burn_limiter: str = "Auto Normalization (2.0 max)",
        seed: int = 0,
        slot_payload: dict = None,
        custom_recipe_path: str = "",
        live_recipe_json: str = "",
        phase_config=None,
        **kwargs
    ):
        # Guard against widget positional shifts
        try:
            master_identity_weight = float(master_identity_weight)
        except (ValueError, TypeError):
            master_identity_weight = 1.0

        try:
            tier_stack_multiplier = float(tier_stack_multiplier)
        except (ValueError, TypeError):
            tier_stack_multiplier = 1.0

        try:
            weight_jitter_bracket = float(weight_jitter_bracket)
            if weight_jitter_bracket > 1.0 or weight_jitter_bracket < 0.0:
                weight_jitter_bracket = 0.0
        except (ValueError, TypeError):
            weight_jitter_bracket = 0.0

        if not isinstance(anti_burn_limiter, str) or "{" in str(anti_burn_limiter):
            anti_burn_limiter = "Auto Normalization (2.0 max)"

        if not isinstance(set_exploration_mode, str) or str(set_exploration_mode) in ("0", "1", "0.0", "1.0"):
            set_exploration_mode = "Auto-Cycle Sets (Modulo Seed)"

        if tier_override == "Bypass (Raw Model)":
            return (model, clip, "### ⚡ ZIT Hyper LoRA Loader: [BYPASSED]\nRaw model and CLIP passed untouched.", "", "[]")

        recipe_data = _load_recipe_json(custom_recipe_path, phase_config, live_recipe_json)
        if not recipe_data:
            return (model, clip, "### ⚠️ Warning: Empty or missing recipe JSON. Raw model returned.", "", "[]")

        # Resolve effective seed from slot_payload if present, or seed input
        effective_seed = 0
        if isinstance(slot_payload, dict):
            effective_seed = slot_payload.get("seed", 0)
        elif seed is not None:
            try:
                effective_seed = int(seed)
            except (ValueError, TypeError):
                effective_seed = 0

        # 1. Resolve Tier
        if tier_override and tier_override != "Auto (From Tag)":
            if "Tier 1" in tier_override or "T1" in tier_override:
                resolved_tier = "T1"
            elif "Tier 2" in tier_override or "T2" in tier_override:
                resolved_tier = "T2"
            elif "Tier 3" in tier_override or "T3" in tier_override:
                resolved_tier = "T3"
            elif "Tier 4" in tier_override or "T4" in tier_override:
                resolved_tier = "T4"
            elif "Tier 5" in tier_override or "T5" in tier_override:
                resolved_tier = "T5"
            else:
                resolved_tier = "T1"
        else:
            payload_tier = str(slot_payload.get("tier", "")).strip() if isinstance(slot_payload, dict) else ""
            tag_source = payload_tier if payload_tier else str(active_tier_tag)
            tag_upper = tag_source.upper()
            if "T1" in tag_upper:
                resolved_tier = "T1"
            elif "T2" in tag_upper:
                resolved_tier = "T2"
            elif "T3" in tag_upper:
                resolved_tier = "T3"
            elif "T4" in tag_upper:
                resolved_tier = "T4"
            elif "T5" in tag_upper or "EXPLICIT" in tag_upper:
                resolved_tier = "T5"
            else:
                resolved_tier = "T1"

        separate_tier_stacks = recipe_data.get("separate_tier_stacks", True)
        unified_source_tier = str(recipe_data.get("unified_source_tier", "T1") or "T1")
        if separate_tier_stacks:
            tier_config = recipe_data.get("tiers", {}).get(resolved_tier, {})
        else:
            tier_config = recipe_data.get("tiers", {}).get(unified_source_tier, {})
        tier_name = recipe_data.get("tiers", {}).get(resolved_tier, {}).get("name", f"Tier {resolved_tier}")

        # Resolve LoRA Set Archetype for this Tier
        sets_dict = tier_config.get("sets", {})
        chosen_set_id = "default"
        chosen_set_name = "Primary Recipe"
        target_loras = tier_config.get("loras", [])

        if sets_dict and set_exploration_mode != "Bypass Sets (Use Raw Tier Recipe)":
            set_keys = [k for k in ["set_a", "set_b", "set_c"] if k in sets_dict]
            if not set_keys:
                set_keys = list(sets_dict.keys())

            if set_exploration_mode == "Auto-Cycle Sets (Modulo Seed)":
                set_idx = int(effective_seed) % len(set_keys)
                chosen_set_id = set_keys[set_idx]
            elif set_exploration_mode == "Locked Active Set":
                chosen_set_id = tier_config.get("active_set", set_keys[0])
            elif "Set A" in set_exploration_mode:
                chosen_set_id = "set_a" if "set_a" in sets_dict else set_keys[0]
            elif "Set B" in set_exploration_mode:
                chosen_set_id = "set_b" if "set_b" in sets_dict else set_keys[min(1, len(set_keys) - 1)]
            elif "Set C" in set_exploration_mode:
                chosen_set_id = "set_c" if "set_c" in sets_dict else set_keys[min(2, len(set_keys) - 1)]

            selected_set = sets_dict.get(chosen_set_id, {})
            chosen_set_name = selected_set.get("name", chosen_set_id)
            target_loras = selected_set.get("loras", target_loras)

        active_slots = []

        # 2. Master Identity LoRA (Blocked ONLY when explicitly attached to a Phase 1 curation run)
        phase_str = _norm_phase(phase_config.get("phase") if isinstance(phase_config, dict) else DEFAULT_PHASE)
        is_phase_1_curation = (phase_config is not None) and (phase_str == "Phase 1")

        master_identity = recipe_data.get("master_identity", {})
        if not is_phase_1_curation and master_identity.get("enabled", False) and master_identity_weight > 0.0:
            m_lora = master_identity.get("lora", "")
            if m_lora and m_lora != "None":
                m_path = folder_paths.get_full_path("loras", m_lora)
                if not m_path and not m_lora.endswith(".safetensors"):
                    m_path = folder_paths.get_full_path("loras", f"{m_lora}.safetensors")
                if m_path and os.path.exists(m_path):
                    sm = float(master_identity.get("default_strength_model", 1.0)) * master_identity_weight
                    sc = float(master_identity.get("default_strength_clip", 1.0)) * master_identity_weight
                    active_slots.append({
                        "name": m_lora,
                        "path": m_path,
                        "model": sm,
                        "clip": sc,
                        "role": "Master Identity Anchor",
                        "tier": resolved_tier,
                        "set_id": chosen_set_id,
                        "set_name": chosen_set_name,
                        "triggers": extract_lora_triggers(m_path)
                    })

        # 3. Tier LoRAs (from selected set or baseline)
        for idx, lentry in enumerate(target_loras):
            if not lentry.get("enabled", True):
                continue
            lora_name = lentry.get("lora", "")
            if not lora_name or lora_name == "None":
                continue

            path = folder_paths.get_full_path("loras", lora_name)
            if not path and not lora_name.endswith(".safetensors"):
                path = folder_paths.get_full_path("loras", f"{lora_name}.safetensors")

            if not path or not os.path.exists(path):
                print(f"[!] ZIT HyperLoader: LoRA '{lora_name}' not found. Bypassed.")
                continue

            base_sm = float(lentry.get("strength_model", 1.0)) * tier_stack_multiplier
            base_sc = float(lentry.get("strength_clip", 1.0)) * tier_stack_multiplier

            # Deterministic weight jitter based on (effective_seed, lora_name, idx)
            if weight_jitter_bracket > 0.0:
                h = abs(hash(f"{effective_seed}_{lora_name}_{idx}"))
                jitter = (((h % 2001) / 1000.0) - 1.0) * weight_jitter_bracket
                sm = max(0.0, round(base_sm + jitter, 2))
                sc = max(0.0, round(base_sc + (jitter * 0.5), 2))
            else:
                sm = round(base_sm, 2)
                sc = round(base_sc, 2)

            role = lentry.get("role", "Tier Modifier")

            active_slots.append({
                "name": lora_name,
                "path": path,
                "model": sm,
                "clip": sc,
                "role": role,
                "tier": resolved_tier,
                "set_id": chosen_set_id,
                "set_name": chosen_set_name,
                "triggers": extract_lora_triggers(path)
            })

        # 4. Anti-Burn Dynamic Limiter
        if active_slots and anti_burn_limiter and anti_burn_limiter != "Off":
            if isinstance(anti_burn_limiter, (int, float)):
                limit = float(anti_burn_limiter)
            else:
                m = re.search(r'([0-9]+(?:\.[0-9]+)?)', str(anti_burn_limiter))
                limit = float(m.group(1)) if m else 2.0

            total_model_weight = sum(abs(s["model"]) for s in active_slots)
            if total_model_weight > limit:
                scale = limit / total_model_weight
                for s in active_slots:
                    s["model"] *= scale
                    s["clip"] *= scale
                anti_burn_note = f" (⚠️ Anti-Burn scaled total from {total_model_weight:.2f} to {limit:.2f})"
            else:
                anti_burn_note = f" (Cumulative model weight: {total_model_weight:.2f} within limit {limit:.2f})"
        else:
            anti_burn_note = ""

        # 5. Native In-Memory Patching
        patched_model = model
        patched_clip = clip
        applied_lines = []
        all_triggers = []

        for s in active_slots:
            p = s["path"]
            sm = s["model"]
            sc = s["clip"]
            try:
                if p in _LORA_WEIGHTS_CACHE:
                    lora_data, lora_meta = _LORA_WEIGHTS_CACHE[p]
                else:
                    lora_data, lora_meta = comfy.utils.load_torch_file(p, safe_load=True, return_metadata=True)
                    _LORA_WEIGHTS_CACHE[p] = (lora_data, lora_meta)

                patched_model, patched_clip = comfy.sd.load_lora_for_models(
                    patched_model, patched_clip, lora_data, sm, sc, lora_metadata=lora_meta
                )

                trig_str = ", ".join(s["triggers"]) if s["triggers"] else "None"
                applied_lines.append(
                    f"- **{s['name']}** [{s['role']}] -> Model: `{sm:.2f}`, CLIP: `{sc:.2f}` | *Triggers: {trig_str}*"
                )
                for t in s["triggers"]:
                    if t and t not in all_triggers:
                        all_triggers.append(t)
            except Exception as e:
                applied_lines.append(f"- **{s['name']}** -> ❌ FAILED: {e}")

        # 6. Outputs
        trigger_tags_out = ", ".join(all_triggers)
        report_md = f"### ⚡ ZIT Hyper LoRA Loader Report\n"
        report_md += f"**Active Tier**: `{tier_name}` [{resolved_tier}]\n"
        stack_mode_str = "Per-Tier (Separate)" if separate_tier_stacks else f"Unified (All Tiers → {unified_source_tier})"
        report_md += f"**Stack Mode**: `{stack_mode_str}`\n"
        report_md += f"**Active Set**: `[{chosen_set_id.upper()}: {chosen_set_name}]` (Mode: `{set_exploration_mode}`)\n"
        report_md += f"**Master Identity**: `{master_identity_weight:.2f}` | **Tier Multiplier**: `{tier_stack_multiplier:.2f}`{anti_burn_note}\n\n"
        if applied_lines:
            report_md += "\n".join(applied_lines) + "\n\n"
            report_md += f"**Harvested Trigger Words**: `{trigger_tags_out}`" if trigger_tags_out else "**Harvested Trigger Words**: *None required*"
        else:
            report_md += "*No active LoRAs loaded.*"

        active_stack = [
            {
                "name": s["name"],
                "strength_model": round(float(s["model"]), 3),
                "strength_clip": round(float(s["clip"]), 3),
                "role": s.get("role", ""),
                "tier": s.get("tier", resolved_tier),
                "set_id": s.get("set_id", chosen_set_id),
                "set_name": s.get("set_name", chosen_set_name)
            }
            for s in active_slots
        ]
        active_lora_stack_json = json.dumps(active_stack)
        return (patched_model, patched_clip, report_md, trigger_tags_out, active_lora_stack_json)
