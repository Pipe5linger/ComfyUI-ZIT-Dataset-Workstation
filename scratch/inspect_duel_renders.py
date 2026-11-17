import json
from pathlib import Path

p = Path("D:/AI/Projects/ComfyUI/output/ZIT_Phase1_Workspace")
fnames = ["T3_S08_R405", "T3_S12_R406", "T3_S08_R407", "T3_S12_R408"]

print("="*70)
print("REFACTORED DUEL RENDERS (METRICS & TELEMETRY)")
print("="*70)

for fn in fnames:
    img_path = p / f"{fn}.png"
    meta_path = p / f"{fn}.meta.json"
    crop_path = p / "crops" / f"crop_{fn}.png"

    print(f"\nTarget: {fn}.png")
    print(f"  Image exists: {img_path.exists()} ({img_path.stat().st_size if img_path.exists() else 0} bytes)")
    print(f"  Crop exists:  {crop_path.exists()} ({crop_path.stat().st_size if crop_path.exists() else 0} bytes)")

    if meta_path.exists():
        with open(meta_path, "r", encoding="utf-8") as f:
            m = json.load(f)
        print(f"  Slot ID:       {m.get('slot_id')} (Tier: {m.get('tier')})")
        print(f"  Set ID:        {m.get('set_id')} ({m.get('set_name')})")
        print(f"  Pores Score:   {m.get('dermal_pore_score')}")
        print(f"  RG Ratio:      {m.get('rg_color_ratio')}")
        print(f"  Culling Status:{m.get('culling_status')}")
        caption = m.get('training_caption', '')
        print(f"  Training Caption snippet: {caption[:120]}...")
