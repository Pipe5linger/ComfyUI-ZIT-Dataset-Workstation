"""
Curation Phase Selector (ComfyUI-Vespera-ZIT)
=============================================
Selects the dataset-curation phase (1, 2 or 3) and emits a PHASE_CONFIG that
downstream suite nodes read, plus sampler / resolution values to wire directly.

Phase 1: baseline, no identity LoRA.
Phase 2: identity LoRA baked from Phase 1 @ 1.0.
Phase 3: identity LoRA baked from Phase 2 @ 1.0.
"""

import json
from pathlib import Path

import folder_paths

PHASES = ["Phase 1", "Phase 2", "Phase 3"]
_PRESET_PATH = Path(__file__).resolve().parent / "data" / "phase_presets.json"


def load_presets() -> dict:
    try:
        with open(_PRESET_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[!] PhaseSelector: failed reading phase_presets.json: {e}")
        return {}


def recipe_path_for_phase(phase: str) -> Path:
    preset = load_presets().get(phase, {})
    name = preset.get("recipe_file", "tier_lora_recipes.json")
    return Path(__file__).resolve().parent / "data" / name


class CurationPhaseSelector:
    @classmethod
    def INPUT_TYPES(cls):
        try:
            loras = sorted(folder_paths.get_filename_list("loras"), key=lambda x: x.lower())
        except Exception:
            loras = []
        return {
            "required": {
                "phase": (PHASES, {"default": "Phase 3"}),
                "identity_lora": (["(None)"] + loras, {"default": "(None)"}),
            },
            "optional": {
                "steps_override": ("INT", {"default": 0, "min": 0, "max": 200}),
                "cfg_override": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 30.0, "step": 0.1}),
            },
        }

    RETURN_TYPES = ("PHASE_CONFIG", "INT", "FLOAT", "INT", "INT", "STRING")
    RETURN_NAMES = ("phase_config", "steps", "cfg", "width", "height", "phase_report")
    FUNCTION = "select"
    CATEGORY = "ZIT Dataset Workstation/Phase Control"
    CATEGORY = "Dataset Workstation/Phase Control"

    @classmethod
    def IS_CHANGED(cls, phase="Phase 3", identity_lora="(None)", steps_override=0, cfg_override=0.0):
        return f"{phase}|{identity_lora}|{steps_override}|{cfg_override}"

    def select(self, phase, identity_lora, steps_override=0, cfg_override=0.0):
        preset = dict(load_presets().get(phase, {}))
        steps = int(steps_override) if steps_override and steps_override > 0 else int(preset.get("steps", 12))
        cfg = float(cfg_override) if cfg_override and cfg_override > 0 else float(preset.get("cfg", 1.0))
        width = int(preset.get("width", 768))
        height = int(preset.get("height", 1024))

        identity_enabled = bool(preset.get("identity_enabled", True)) and identity_lora != "(None)"
        if phase == "Phase 1":
            identity_enabled = False

        config = {
            "phase": phase,
            "phase_index": PHASES.index(phase) + 1,
            "recipe_file": preset.get("recipe_file", "tier_lora_recipes.json"),
            "identity_enabled": identity_enabled,
            "identity_lora": identity_lora if identity_enabled else "",
            "identity_weight": float(preset.get("identity_weight", 1.0)),
            "steps": steps,
            "cfg": cfg,
            "width": width,
            "height": height,
        }
        report = (
            f"Curation Phase Selector :: {preset.get('label', phase)}\n"
            f"  Recipe file : {config['recipe_file']}\n"
            f"  Identity    : {config['identity_lora'] or 'NONE'} @ {config['identity_weight']:.2f}\n"
            f"  Sampler     : steps={steps}, cfg={cfg:.2f}\n"
            f"  Resolution  : {width}x{height}"
        )
        print(f"[CurationPhaseSelector] {report}")
        return (config, steps, cfg, width, height, report)
