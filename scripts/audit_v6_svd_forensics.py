"""
audit_v6_svd_forensics.py
=========================
Comprehensive Zero-VRAM CPU SVD Mathematical Forensic Audit for Vespera ZIT v6 Master.
Calculates Frobenius norm trajectories, reduced QR singular value spectra, effective rank,
step-to-step cosine alignment, and cross-generation alignment with v5 master.
Runs 100% on CPU with zero VRAM touch.
"""

import os
import sys
import time
import math
import json
from pathlib import Path

# Force CPU mode strictly to ensure zero VRAM allocation
os.environ["CUDA_VISIBLE_DEVICES"] = ""

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

import torch
from safetensors.torch import load_file

V6_DIR = Path(r"D:\AI\Projects\ai-toolkit\output\vespera_zit_v6_master\vespera_zit_v6_master")
V5_MASTER_PATH = Path(r"D:\AI\Projects\ComfyUI\models\loras\vespera_zit_v5_master.safetensors")
OUTPUT_JSON = V6_DIR / "vespera_zit_v6_svd_audit.json"

def compute_fast_low_rank_svd(up, down):
    """
    Computes exact singular values of up @ down via reduced QR decomposition
    on CPU in microseconds without forming dense outer product matrices.
    """
    try:
        Qb, Rb = torch.linalg.qr(up, mode="reduced")
        Qa, Ra = torch.linalg.qr(down.T, mode="reduced")
        M = torch.matmul(Rb, Ra.T) # shape (r, r)
        return torch.linalg.svdvals(M)
    except Exception:
        return None

def analyze_checkpoint(ckpt_path: Path):
    t0 = time.time()
    tensors = load_file(str(ckpt_path), device="cpu")
    
    total_params = 0
    total_sq_sum = 0.0
    abs_max = 0.0
    nan_count = 0
    inf_count = 0
    zero_count = 0
    
    lora_up_down_pairs = {}
    
    for k, v in tensors.items():
        v_float = v.to(torch.float32)
        total_params += v.numel()
        
        nan_count += torch.isnan(v_float).sum().item()
        inf_count += torch.isinf(v_float).sum().item()
        zero_count += (v_float == 0.0).sum().item()
        
        sq_sum = torch.sum(v_float ** 2).item()
        total_sq_sum += sq_sum
        cur_max = torch.max(torch.abs(v_float)).item()
        if cur_max > abs_max:
            abs_max = cur_max
            
        base_name = k.replace(".lora_down.weight", "").replace(".lora_up.weight", "") \
                     .replace(".lora_A.weight", "").replace(".lora_B.weight", "")
        if "down" in k or "lora_A" in k:
            lora_up_down_pairs.setdefault(base_name, {})["down"] = v_float
        elif "up" in k or "lora_B" in k:
            lora_up_down_pairs.setdefault(base_name, {})["up"] = v_float
            
    frobenius_norm = math.sqrt(total_sq_sum)
    mean_param_magnitude = frobenius_norm / math.sqrt(max(1, total_params))
    
    effective_ranks = []
    for base_name, pair in list(lora_up_down_pairs.items()):
        if "up" in pair and "down" in pair:
            up = pair["up"]
            down = pair["down"]
            s = compute_fast_low_rank_svd(up, down)
            if s is not None and len(s) > 0:
                s_sum = torch.sum(s).item()
                s_sq_sum = torch.sum(s ** 2).item()
                if s_sq_sum > 0:
                    erank = (s_sum ** 2) / s_sq_sum
                    effective_ranks.append(erank)
                    
    avg_effective_rank = (sum(effective_ranks) / len(effective_ranks)) if effective_ranks else 0.0
    dt = time.time() - t0
    
    return {
        "name": ckpt_path.name,
        "path": str(ckpt_path),
        "total_params": total_params,
        "frobenius_norm": frobenius_norm,
        "mean_magnitude": mean_param_magnitude,
        "abs_max": abs_max,
        "nan_count": nan_count,
        "inf_count": inf_count,
        "zero_fraction": (zero_count / total_params) if total_params > 0 else 0.0,
        "avg_effective_rank": avg_effective_rank,
        "calc_time_sec": round(dt, 2),
        "tensors": tensors
    }

def compare_tensors(tensors_a, norm_a, tensors_b, norm_b):
    dot_product = 0.0
    diff_sq_sum = 0.0
    common_keys = set(tensors_a.keys()).intersection(set(tensors_b.keys()))
    
    for k in common_keys:
        a = tensors_a[k].to(torch.float32)
        b = tensors_b[k].to(torch.float32)
        dot_product += torch.sum(a * b).item()
        diff_sq_sum += torch.sum((b - a) ** 2).item()
        
    cosine_sim = dot_product / (norm_a * norm_b) if (norm_a > 0 and norm_b > 0) else 0.0
    drift_distance = math.sqrt(diff_sq_sum)
    relative_drift = drift_distance / norm_a if norm_a > 0 else 0.0
    return cosine_sim, drift_distance, relative_drift

def main():
    start_time = time.time()
    print("=" * 75)
    print("🔬 VESPERA ZIT v6 ZERO-VRAM CPU SVD MATHEMATICAL FORENSIC AUDIT")
    print(f"Directory : {V6_DIR}")
    print(f"Device    : CPU STRICT (CUDA_VISIBLE_DEVICES='')")
    print("=" * 75)

    all_ckpts = sorted(list(V6_DIR.glob("*.safetensors")), key=lambda p: (
        int(p.stem.split("_")[-1]) if p.stem.split("_")[-1].isdigit() else 999999
    ))

    print(f"Found {len(all_ckpts)} checkpoints to analyze across the 3,000-step training trajectory.\n")

    results = []
    prev_data = None

    print(f"{'Step / Name':<38} | {'Frob Norm':<10} | {'Eff Rank':<9} | {'Cosine Algn':<11} | {'Drift %':<8} | {'CPU s':<5}")
    print("-" * 92)

    for ckpt in all_ckpts:
        data = analyze_checkpoint(ckpt)
        step_label = ckpt.stem.replace("vespera_zit_v6_master_", "Step ").replace("vespera_zit_v6_master", "Master Final (3000)")

        cos_sim_str = "Baseline"
        drift_str = "0.0%"
        cos_sim_val = 1.0
        drift_pct = 0.0

        if prev_data:
            cos_sim, drift_dist, rel_drift = compare_tensors(
                prev_data["tensors"], prev_data["frobenius_norm"],
                data["tensors"], data["frobenius_norm"]
            )
            cos_sim_val = cos_sim
            drift_pct = rel_drift * 100
            cos_sim_str = f"{cos_sim:.4f}"
            drift_str = f"{drift_pct:.1f}%"

        print(f"{step_label:<38} | {data['frobenius_norm']:<10.4f} | {data['avg_effective_rank']:<9.2f} | {cos_sim_str:<11} | {drift_str:<8} | {data['calc_time_sec']:<5.2f}")

        # Remove raw tensor dict before serializing to json to conserve memory
        tensors_cache = data.pop("tensors")
        data["cosine_alignment"] = cos_sim_val
        data["relative_drift_pct"] = drift_pct
        results.append(data)

        # Restore reference for next step comparison
        data["tensors"] = tensors_cache
        prev_data = data

    print("=" * 92)

    # Cross-Generation Alignment with v5 Master
    v5_comparison = {}
    if V5_MASTER_PATH.exists():
        print("\n" + "=" * 75)
        print("🧬 CROSS-GENERATIONAL PARITY: v5 Master (603 imgs) vs v6 Master (1,943 imgs)")
        print("=" * 75)
        v5_data = analyze_checkpoint(V5_MASTER_PATH)
        v6_final = results[-1]
        
        cos_sim, drift_dist, rel_drift = compare_tensors(
            v5_data["tensors"], v5_data["frobenius_norm"],
            v6_final["tensors"], v6_final["frobenius_norm"]
        )

        frob_ratio = v6_final["frobenius_norm"] / v5_data["frobenius_norm"]

        print(f"• v5 Master Frobenius Norm : {v5_data['frobenius_norm']:.4f} (Effective Rank: {v5_data['avg_effective_rank']:.2f})")
        print(f"• v6 Master Frobenius Norm : {v6_final['frobenius_norm']:.4f} (Effective Rank: {v6_final['avg_effective_rank']:.2f})")
        print(f"• Frobenius Energy Ratio   : {frob_ratio:.4f}x ({'+' if frob_ratio >= 1.0 else ''}{(frob_ratio - 1.0)*100:.1f}%)")
        print(f"• Cross-Model Cosine Sim   : {cos_sim:.4f} (Identity Vector Invariance)")
        print(f"• Representation Drift     : {rel_drift*100:.1f}% expansion over new visual modalities")

        v5_comparison = {
            "v5_frobenius_norm": v5_data["frobenius_norm"],
            "v5_effective_rank": v5_data["avg_effective_rank"],
            "v6_frobenius_norm": v6_final["frobenius_norm"],
            "v6_effective_rank": v6_final["avg_effective_rank"],
            "frobenius_energy_ratio": frob_ratio,
            "cross_generation_cosine_sim": cos_sim,
            "cross_generation_drift_pct": rel_drift * 100
        }
        print("=" * 75)

    # Clean tensor references before json dump
    for r in results:
        r.pop("tensors", None)

    audit_report = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "total_checkpoints_audited": len(results),
        "total_duration_sec": round(time.time() - start_time, 2),
        "checkpoints": results,
        "v5_vs_v6_comparison": v5_comparison
    }

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(audit_report, f, indent=2)

    print(f"\n[+] Audit Report saved to: {OUTPUT_JSON}")
    print(f"Finished in {time.time() - start_time:.2f} seconds.")

if __name__ == "__main__":
    main()
