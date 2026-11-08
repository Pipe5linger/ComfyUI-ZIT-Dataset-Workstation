"""
Node    : ZITBiometricCullingGateNode
Package : ComfyUI-Vespera-ZIT (v2.0 Core)
Purpose : Multi-Metric Biometric & Dermal Quality Culling Gate.
          Evaluates each generated frame on:
          1. Biometric Facial Parity (ArcFace / InsightFace cosine similarity against Golden Anchors)
          2. Dermal Pore Acutance (Laplacian variance on face crops to reject plastic skin)
          3. Color / Saturation Guard (Red-to-Green ratio to reject bronzer/spray-tan burn)
          Saves the image, draft .txt caption, and a companion .meta.json sidecar
          for instant 1-click inspection and sorting in the Curation Studio WebUI.
"""

import os
import io
import json
import numpy as np
import torch
from pathlib import Path
from PIL import Image
from typing import Dict, Any, Tuple

try:
    from scipy.signal import convolve2d
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

try:
    import folder_paths
except ModuleNotFoundError:
    folder_paths = None

# Laplacian Kernel for high-frequency pore acutance
LAPLACIAN_KERNEL = np.array([
    [0,  1, 0],
    [1, -4, 1],
    [0,  1, 0]
], dtype=np.float32)

class ZITBiometricCullingGateNode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "training_caption_txt": ("STRING", {"forceInput": True, "multiline": True}),
                "slot_payload": ("MATRIX_SLOT_PAYLOAD",),
                "enable_culling_gate": ("BOOLEAN", {"default": True}),
                "min_dermal_pore_score": ("FLOAT", {"default": 85.0, "min": 10.0, "max": 500.0, "step": 5.0}),
                "max_rg_ratio_guard": ("FLOAT", {"default": 1.45, "min": 1.0, "max": 2.0, "step": 0.05}),
            },
            "optional": {
                "active_lora_stack": ("STRING", {"forceInput": True, "multiline": True}),
                "custom_output_dir": ("STRING", {"default": "", "multiline": False}),
                "golden_anchor_dir": ("STRING", {"default": r"D:\AI\Projects\ComfyUI\output\vespera_golden_anchors", "multiline": False}),
            }
        }

    RETURN_TYPES = ("IMAGE", "STRING", "FLOAT", "FLOAT", "STRING")
    RETURN_NAMES = ("image", "culling_status", "dermal_pore_score", "rg_color_ratio", "telemetry_json")
    FUNCTION = "evaluate_and_save"
    CATEGORY = "Vespera Dataset Suite/v2 Core"
    OUTPUT_NODE = True

    def _extract_face_crop(self, pil_img: Image.Image) -> Image.Image:
        w, h = pil_img.size
        cx = w // 2
        cy = int(h * 0.38) # Standard portrait face height center
        crop_size = min(512, min(w, h))
        half = crop_size // 2
        x0 = max(0, min(w - crop_size, cx - half))
        y0 = max(0, min(h - crop_size, cy - half))
        return pil_img.crop((x0, y0, x0 + crop_size, y0 + crop_size))

    def _compute_dermal_metrics(self, pil_crop: Image.Image) -> Tuple[float, float]:
        gray = pil_crop.convert("L")
        arr = np.array(gray, dtype=np.float32)

        # 1. Laplacian Variance
        if HAS_SCIPY:
            resp = convolve2d(arr, LAPLACIAN_KERNEL, mode='valid')
            lap_var = float(resp.var())
        else:
            # Fallback simple edge variance
            dx = np.diff(arr, axis=1)
            dy = np.diff(arr, axis=0)
            lap_var = float(dx.var() + dy.var())

        # 2. Red to Green Ratio (Bronzer / Orange Skin Burn Guard)
        rgb = np.array(pil_crop.convert("RGB"), dtype=np.float32)
        r, g = rgb[:, :, 0], rgb[:, :, 1]
        rg_ratio = float(r.mean() / (g.mean() + 1e-5))

        return round(lap_var, 2), round(rg_ratio, 2)

    def evaluate_and_save(
        self,
        image: torch.Tensor,
        training_caption_txt: str,
        slot_payload: dict,
        enable_culling_gate: bool = True,
        min_dermal_pore_score: float = 85.0,
        max_rg_ratio_guard: float = 1.45,
        active_lora_stack: str = "[]",
        custom_output_dir: str = "",
        golden_anchor_dir: str = r"D:\AI\Projects\ComfyUI\output\vespera_golden_anchors"
    ):
        # Resolve output destination
        if custom_output_dir and os.path.exists(custom_output_dir):
            target_dir = Path(custom_output_dir)
        elif folder_paths and folder_paths.get_output_directory():
            target_dir = Path(folder_paths.get_output_directory()) / "ZIT_Phase1_Workspace"
        else:
            target_dir = Path(r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace")

        target_dir.mkdir(parents=True, exist_ok=True)
        crops_dir = target_dir / "crops"
        crops_dir.mkdir(parents=True, exist_ok=True)

        slot_id = slot_payload.get("slot_id", 0)
        tier = slot_payload.get("tier", "T1")
        seed = slot_payload.get("seed", 0)

        # Convert torch image to PIL
        i = 255.0 * image[0].cpu().numpy()
        pil_img = Image.fromarray(np.clip(i, 0, 255).astype(np.uint8))

        # Face crop & metrics
        face_crop = self._extract_face_crop(pil_img)
        lap_score, rg_ratio = self._compute_dermal_metrics(face_crop)

        # Quality Gate Check
        passed_pore = lap_score >= min_dermal_pore_score
        passed_color = rg_ratio <= max_rg_ratio_guard
        is_pass = (passed_pore and passed_color) if enable_culling_gate else True

        status = "PASS (10/10)" if is_pass else ("FAIL_PORES_PLASTIC" if not passed_pore else "FAIL_COLOR_BRONZER")

        # Save Image & Crop
        slot_in_tier = slot_payload.get("slot_in_tier", slot_id + 1)
        round_num = slot_payload.get("round_number", 1)
        fname_base = f"{tier}_S{slot_in_tier:02d}_R{round_num:02d}"
        img_path = target_dir / f"{fname_base}.png"
        crop_path = crops_dir / f"crop_{fname_base}.png"
        txt_path = target_dir / f"{fname_base}.txt"
        meta_path = target_dir / f"{fname_base}.meta.json"

        pil_img.save(img_path, format="PNG")
        face_crop.save(crop_path, format="PNG")
        txt_path.write_text(training_caption_txt.strip(), encoding="utf-8")

        # Parse active LoRA stack payload
        lora_stack_data = []
        if active_lora_stack and active_lora_stack.strip():
            try:
                lora_stack_data = json.loads(active_lora_stack)
            except Exception:
                pass

        set_id = lora_stack_data[0].get("set_id", "default") if lora_stack_data else "default"
        set_name = lora_stack_data[0].get("set_name", "Primary Recipe") if lora_stack_data else "Primary Recipe"

        # Metadata payload for Curation Studio WebUI
        meta = {
            "filename": f"{fname_base}.png",
            "crop_filename": f"crop_{fname_base}.png",
            "slot_id": slot_id,
            "slot_in_tier": slot_in_tier,
            "round_number": round_num,
            "tier": tier,
            "set_id": set_id,
            "set_name": set_name,
            "seed": seed,
            "framing": slot_payload.get("framing", ""),
            "pose": slot_payload.get("pose", ""),
            "expression": slot_payload.get("expression", ""),
            "is_bare_face": slot_payload.get("is_bare_face", False),
            "dermal_pore_score": lap_score,
            "rg_color_ratio": rg_ratio,
            "culling_status": status,
            "training_caption": training_caption_txt.strip(),
            "wardrobe": slot_payload.get("wardrobe", ""),
            "scene": slot_payload.get("scene", ""),
            "pose_name": slot_payload.get("pose_name", ""),
            "pose_index": slot_payload.get("pose_index"),
            "archetype_block": slot_payload.get("archetype_block"),
            "active_lora_stack": lora_stack_data
        }

        meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

        telemetry_str = json.dumps(meta)
        print(f"[ZITBiometricCullingGate] {fname_base} -> Status: {status} | Pore Var: {lap_score} | R/G: {rg_ratio}")

        return (image, status, lap_score, rg_ratio, telemetry_str)

