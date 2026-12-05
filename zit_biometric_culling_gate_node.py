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
from typing import Dict, Any, Optional, Tuple

try:
    from scipy.signal import convolve2d
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

try:
    import folder_paths
except ModuleNotFoundError:
    folder_paths = None

try:
    from .zit_paths import get_comfy_output_dir
except ImportError:
    from zit_paths import get_comfy_output_dir

try:
    import cv2
    from insightface.app import FaceAnalysis
    HAS_INSIGHTFACE = True
except Exception:
    cv2 = None
    FaceAnalysis = None
    HAS_INSIGHTFACE = False

_FACE_APP = None
_CENTROID_CACHE: Dict[str, Tuple[tuple, np.ndarray]] = {}


def _get_face_app():
    """Lazy-initializes InsightFace buffalo_l on CPU so RTX 4070 VRAM stays 100% free for ComfyUI."""
    global _FACE_APP
    if _FACE_APP is None and HAS_INSIGHTFACE:
        app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
        app.prepare(ctx_id=-1, det_size=(640, 640))
        _FACE_APP = app
    return _FACE_APP


def _extract_primary_embedding(bgr_img: np.ndarray) -> Optional[np.ndarray]:
    app = _get_face_app()
    if app is None or bgr_img is None:
        return None
    faces = app.get(bgr_img)
    if not faces:
        return None
    face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
    emb = face.normed_embedding
    if emb is None:
        return None
    norm = float(np.linalg.norm(emb))
    return emb / (norm + 1e-12)


def _get_golden_centroid(anchor_dir: Path) -> Optional[np.ndarray]:
    """Computes and caches the L2-normalized buffalo_l centroid for a Golden Reference directory."""
    if not HAS_INSIGHTFACE or not anchor_dir.exists() or not anchor_dir.is_dir():
        return None
    pngs = sorted(anchor_dir.glob("*.png"))
    if not pngs:
        return None
    sig = tuple((p.name, p.stat().st_mtime) for p in pngs)
    cache_key = str(anchor_dir.resolve())
    cached = _CENTROID_CACHE.get(cache_key)
    if cached and cached[0] == sig:
        return cached[1]

    embs = []
    for p in pngs:
        bgr = cv2.imdecode(np.fromfile(str(p), dtype=np.uint8), cv2.IMREAD_COLOR)
        emb = _extract_primary_embedding(bgr)
        if emb is not None:
            embs.append(emb)
    if not embs:
        return None
    centroid = np.vstack(embs).mean(axis=0)
    centroid = centroid / (float(np.linalg.norm(centroid)) + 1e-12)
    _CENTROID_CACHE[cache_key] = (sig, centroid)
    return centroid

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
                "max_rg_ratio_guard": ("FLOAT", {"default": 1.65, "min": 1.0, "max": 2.5, "step": 0.05}),
            },
            "optional": {
                "active_lora_stack": ("STRING", {"forceInput": True, "multiline": True}),
                "custom_output_dir": ("STRING", {"default": "", "multiline": False}),
                "golden_anchor_dir": ("STRING", {"default": "", "multiline": False}),
                "save_txt_caption": ("BOOLEAN", {"default": False}),
                "min_biometric_sim": ("FLOAT", {"default": 0.65, "min": 0.0, "max": 1.0, "step": 0.01}),
            }
        }

    RETURN_TYPES = ("IMAGE", "STRING", "FLOAT", "FLOAT", "STRING", "FLOAT")
    RETURN_NAMES = ("image", "culling_status", "dermal_pore_score", "rg_color_ratio", "telemetry_json", "biometric_sim")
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
        # Focus on the inner 50% of the crop and plausible skin pixels so warm backgrounds don't false-trigger.
        rgb = np.array(pil_crop.convert("RGB"), dtype=np.float32)
        ch, cw, _ = rgb.shape
        inner = rgb[ch // 4 : (3 * ch) // 4, cw // 4 : (3 * cw) // 4]
        r, g, b = inner[:, :, 0], inner[:, :, 1], inner[:, :, 2]
        skin_mask = (r > g) & (r > b) & (r > 40.0) & (r < 245.0) & (g > 25.0)
        if int(skin_mask.sum()) >= 200:
            rg_ratio = float(r[skin_mask].mean() / (g[skin_mask].mean() + 1e-5))
        else:
            rg_ratio = float(r.mean() / (g.mean() + 1e-5))

        return round(lap_var, 2), round(rg_ratio, 2)

    def evaluate_and_save(
        self,
        image: torch.Tensor,
        training_caption_txt: str,
        slot_payload: dict,
        enable_culling_gate: bool = True,
        min_dermal_pore_score: float = 85.0,
        max_rg_ratio_guard: float = 1.65,
        active_lora_stack: str = "[]",
        custom_output_dir: str = "",
        golden_anchor_dir: str = "",
        save_txt_caption: bool = False,
        min_biometric_sim: float = 0.65
    ):
        # Resolve output destination without any hardcoded project paths
        raw_out = (custom_output_dir or "").strip()
        base_out = folder_paths.get_output_directory() if (folder_paths and folder_paths.get_output_directory()) else None
        if raw_out:
            cand = Path(raw_out)
            if cand.is_absolute():
                target_dir = cand
            elif base_out:
                target_dir = Path(base_out) / raw_out.strip("/\\")
            else:
                target_dir = Path.cwd() / "output" / raw_out.strip("/\\")
        elif base_out:
            target_dir = Path(base_out)
        else:
            target_dir = Path.cwd() / "output"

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

        slot_in_tier = slot_payload.get("slot_in_tier", slot_id + 1)
        # Tier- & angle-aware biometric threshold (frontal T1/T2 stays strict; profiles & distant T3-T5 relax slightly)
        if tier in ("T1", "T2") and slot_in_tier in (5, 6):
            effective_min_bio = min(min_biometric_sim, 0.55)
        elif tier in ("T3", "T4", "T5"):
            effective_min_bio = min(min_biometric_sim, 0.58)
        else:
            effective_min_bio = min_biometric_sim

        # Optional InsightFace buffalo_l Golden Centroid check
        biometric_sim = -1.0
        passed_biometric = True
        raw_anchor = (golden_anchor_dir or "").strip()
        if raw_anchor:
            anchor_path = Path(raw_anchor)
            if not anchor_path.is_absolute() and not anchor_path.exists():
                anchor_path = get_comfy_output_dir() / anchor_path
            centroid = _get_golden_centroid(anchor_path)
            if centroid is not None and cv2 is not None:
                bgr_full = cv2.cvtColor(np.array(pil_img.convert("RGB")), cv2.COLOR_RGB2BGR)
                emb = _extract_primary_embedding(bgr_full)
                biometric_sim = round(float(emb @ centroid), 4) if emb is not None else 0.0
                passed_biometric = biometric_sim >= effective_min_bio

        # Quality Gate Check
        passed_pore = lap_score >= min_dermal_pore_score
        passed_color = rg_ratio <= max_rg_ratio_guard
        is_pass = (passed_pore and passed_color and passed_biometric) if enable_culling_gate else True

        if is_pass:
            status = "PASS (10/10)"
        elif not passed_biometric:
            status = "FAIL_BIOMETRIC_DRIFT"
        elif not passed_pore:
            status = "FAIL_PORES_PLASTIC"
        else:
            status = "FAIL_COLOR_BRONZER"

        # Save Image & Crop
        round_num = slot_payload.get("round_number", 1)
        fname_base = f"{tier}_S{slot_in_tier:02d}_R{round_num:02d}"
        img_path = target_dir / f"{fname_base}.png"
        crop_path = crops_dir / f"crop_{fname_base}.png"
        txt_path = target_dir / f"{fname_base}.txt"
        meta_path = target_dir / f"{fname_base}.meta.json"

        pil_img.save(img_path, format="PNG")
        face_crop.save(crop_path, format="PNG")
        if save_txt_caption and training_caption_txt and training_caption_txt.strip():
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
            "biometric_sim": biometric_sim,
            "min_biometric_sim": effective_min_bio,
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
        print(f"[ZITBiometricCullingGate] {fname_base} -> Status: {status} | Pore Var: {lap_score} | R/G: {rg_ratio} | BioSim: {biometric_sim}")

        return (image, status, lap_score, rg_ratio, telemetry_str, biometric_sim)

