"""
Realism Evaluator Results Analysis Engine
Extracts 512x512 face crops, computes Laplacian variance, detects plastic smoothing,
generates side-by-side comparison contact sheets, and produces a ranked metric leaderboard.
"""

import os
import glob
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import convolve2d

OUTPUT_DIR = r"D:\AI\Projects\ComfyUI\output\EvalSweep"
SCRATCH_DIR = r"C:\Users\boben\.gemini\antigravity\brain\481b5a9f-efac-4110-b423-450cab8bc841\scratch"

# Standard 3x3 Laplacian Kernel for texture high-frequency energy
LAPLACIAN_KERNEL = np.array([
    [0,  1, 0],
    [1, -4, 1],
    [0,  1, 0]
], dtype=np.float32)


def compute_texture_metrics(img_crop: Image.Image) -> dict:
    """Compute high-frequency texture metrics on a face crop."""
    gray = img_crop.convert("L")
    arr = np.array(gray, dtype=np.float32)

    # 1. Laplacian Variance (edge / micro-pore high frequency intensity)
    resp = convolve2d(arr, LAPLACIAN_KERNEL, mode='valid')
    lap_var = float(resp.var())

    # 2. Local standard deviation (mid-frequency dermal texture variation)
    std_dev = float(arr.std())

    # 3. Saturation index (to flag orange / bronzer burn)
    rgb = np.array(img_crop.convert("RGB"), dtype=np.float32)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    # Red-to-green ratio on cheek / skin
    rg_ratio = float(r.mean() / (g.mean() + 1e-5))

    return {
        "laplacian_var": round(lap_var, 2),
        "std_dev": round(std_dev, 2),
        "rg_ratio": round(rg_ratio, 2)
    }


def find_face_crop(img: Image.Image) -> Image.Image:
    """Crop 512x512 centered on the facial region for 1024x1024 portraits."""
    w, h = img.size
    # In 1024x1024 portrait crops, face is typically centered horizontally and between 15% and 65% vertically
    cx = w // 2
    cy = int(h * 0.38)
    crop_size = 512
    half = crop_size // 2

    x0 = max(0, min(w - crop_size, cx - half))
    y0 = max(0, min(h - crop_size, cy - half))
    return img.crop((x0, y0, x0 + crop_size, y0 + crop_size))


def analyze_sweep():
    os.makedirs(SCRATCH_DIR, exist_ok=True)
    pattern = os.path.join(OUTPUT_DIR, "**", "*.png")
    image_paths = glob.glob(pattern, recursive=True)

    if not image_paths:
        print(f"No sweep images found in {OUTPUT_DIR}")
        return

    print(f"Analyzing {len(image_paths)} sweep images...")
    results = []

    for p in image_paths:
        fname = os.path.basename(p)
        rel_dir = os.path.basename(os.path.dirname(p))
        try:
            img = Image.open(p)
            crop = find_face_crop(img)
            metrics = compute_texture_metrics(crop)

            # Parse config from filename
            # e.g. Baseline_s0_daylight_candid_00001_.png or ACS_0.4_daylight_candid_00001_.png
            clean_name = fname.replace("_00001_.png", "").replace(".png", "")
            parts = clean_name.split("_")
            candidate = parts[0]
            strength = parts[1] if len(parts) > 1 and parts[1] not in ["daylight", "studio"] else "0.0"
            prompt_type = "daylight" if "daylight" in clean_name else "studio"

            crop_save_name = f"crop_{rel_dir}_{clean_name}.png"
            crop_save_path = os.path.join(SCRATCH_DIR, crop_save_name)
            crop.save(crop_save_path)

            results.append({
                "file": fname,
                "scheduler": rel_dir,
                "candidate": candidate,
                "strength": strength,
                "prompt": prompt_type,
                "metrics": metrics,
                "crop_path": crop_save_path
            })
        except Exception as e:
            print(f"Error processing {p}: {e}")

    # Sort results by prompt, then candidate, then strength
    results.sort(key=lambda x: (x["prompt"], x["scheduler"], -x["metrics"]["laplacian_var"]))

    # Output Leaderboard Table
    print("\n" + "=" * 80)
    print("REALISM & DERMAL TEXTURE EVALUATION LEADERBOARD (1024x1024)")
    print("=" * 80)
    print(f"{'Candidate':<15} {'Strength':<10} {'Scheduler':<15} {'Prompt':<10} {'Laplacian Var':<15} {'Std Dev':<10} {'R/G Ratio':<10}")
    print("-" * 80)
    for r in results:
        m = r["metrics"]
        print(f"{r['candidate']:<15} {r['strength']:<10} {r['scheduler']:<15} {r['prompt']:<10} {m['laplacian_var']:<15} {m['std_dev']:<10} {m['rg_ratio']:<10}")

    # Generate a comparative contact sheet for visual inspection
    assemble_contact_sheet(results)


def assemble_contact_sheet(results: list):
    """Combine crops into side-by-side comparison grid."""
    if not results:
        return

    # Group by prompt
    for prompt_type in ["daylight", "studio"]:
        prompt_results = [r for r in results if r["prompt"] == prompt_type]
        if not prompt_results:
            continue

        thumb_size = 384
        n = len(prompt_results)
        cols = min(5, n)
        rows = (n + cols - 1) // cols

        sheet_w = cols * thumb_size
        sheet_h = rows * (thumb_size + 50)
        sheet = Image.new("RGB", (sheet_w, sheet_h), color=(20, 20, 20))
        draw = ImageDraw.Draw(sheet)

        for idx, r in enumerate(prompt_results):
            col = idx % cols
            row = idx // cols
            x = col * thumb_size
            y = row * (thumb_size + 40)

            crop_img = Image.open(r["crop_path"]).resize((thumb_size, thumb_size), Image.Resampling.LANCZOS)
            sheet.paste(crop_img, (x, y))

            label = f"{r['candidate']} ({r['strength']})\nVar: {r['metrics']['laplacian_var']}"
            draw.text((x + 6, y + thumb_size + 6), label, fill=(230, 230, 230))

        sheet_path = os.path.join(SCRATCH_DIR, f"eval_contact_sheet_{prompt_type}.png")
        sheet.save(sheet_path)
        print(f"\nSaved contact sheet for {prompt_type} to: {sheet_path}")


if __name__ == "__main__":
    analyze_sweep()

