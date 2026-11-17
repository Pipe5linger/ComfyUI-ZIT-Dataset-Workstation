import os
import re
import json
from pathlib import Path
from PIL import Image
import numpy as np

past_renders = Path(r"D:\AI\Projects\ComfyUI\output\Past Renders")

categories = {
    'front': [r'Direct_Frontal', r'Frontal_Portrait', r'Standing_Frontal'],
    'left': [r'Three_Quarter.*Left', r'Profile_Left', r'Profile.*Left'],
    'right': [r'Three_Quarter.*Right', r'Profile_Right', r'Profile.*Right'],
    'back': [r'Back_View', r'Rear_Arch', r'Back_View_Ringlet']
}

def analyze_image(p: Path):
    try:
        with Image.open(p) as img:
            w, h = img.size
            if w < 512 or h < 512:
                return None
            
            # Check prompt metadata if available
            info = img.info or {}
            prompt_str = str(info.get('prompt', ''))
            
            # Center crop
            cx, cy = w // 2, int(h * 0.38)
            crop_sz = min(512, min(w, h))
            half = crop_sz // 2
            x0 = max(0, min(w - crop_sz, cx - half))
            y0 = max(0, min(h - crop_sz, cy - half))
            crop = img.crop((x0, y0, x0 + crop_sz, y0 + crop_sz))
            
            # Gray variance (dermal texture / pore acutance)
            gray = np.array(crop.convert('L'), dtype=np.float32)
            dx = np.diff(gray, axis=1)
            dy = np.diff(gray, axis=0)
            pore_score = float(dx.var() + dy.var())
            
            # RG ratio (olive undertone check: ideal 1.25 - 1.38)
            rgb = np.array(crop.convert('RGB'), dtype=np.float32)
            r = rgb[:, :, 0].mean()
            g = rgb[:, :, 1].mean()
            rg_ratio = float(r / (g + 1e-5))
            
            # Composite rank: pore clarity with olive undertone guard
            rg_penalty = abs(rg_ratio - 1.32) * 500.0
            composite_rank = pore_score - rg_penalty
            
            return {
                'path': str(p),
                'filename': p.name,
                'width': w,
                'height': h,
                'pore_score': round(pore_score, 1),
                'rg_ratio': round(rg_ratio, 2),
                'composite_rank': round(composite_rank, 1),
                'has_prompt': bool(prompt_str),
                'mtime': p.stat().st_mtime
            }
    except Exception:
        return None

results = {c: [] for c in categories}

for p in past_renders.rglob('*.png'):
    name = p.name
    for cat, pats in categories.items():
        if any(re.search(pat, name, re.IGNORECASE) for pat in pats):
            data = analyze_image(p)
            if data and 1.15 <= data['rg_ratio'] <= 1.48:
                results[cat].append(data)
            break

output = {}
for cat, items in results.items():
    sorted_items = sorted(items, key=lambda x: x['composite_rank'], reverse=True)
    top_5 = sorted_items[:5]
    output[cat] = top_5
    print(f"=== TOP 5 FOR [{cat.upper()}] (out of {len(items)} screened) ===")
    for rank, it in enumerate(top_5, 1):
        fname = it['filename']
        pores = it['pore_score']
        rg = it['rg_ratio']
        crank = it['composite_rank']
        print(f" #{rank}: {fname} | Pores: {pores} | RG: {rg} | Rank: {crank}")

report_path = Path("data/canonical_reference_candidates.json")
with open(report_path, "w", encoding="utf-8") as f:
    json.dump(output, f, indent=2)

print(f"\nReport saved to {report_path}")
