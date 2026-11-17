import os
import glob
from pathlib import Path

vault_base = Path(r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\Golden_Vault_Archive")
export_base = Path(r"D:\AI\Projects\ai-toolkit\datasets\vespera_v2_phase1")

print("GOLDEN VAULT ARCHIVE:")
total_vault = 0
for t in ["T1", "T2", "T3", "T4", "T5"]:
    t_dir = vault_base / t
    pngs = list(t_dir.glob("*.png")) if t_dir.exists() else []
    total_vault += len(pngs)
    print(f"  {t}: {len(pngs)} images")
print(f"  Total Vault Images: {total_vault}")

print("\nAI-TOOLKIT DATASET EXPORT:")
total_export = 0
for t in ["T1", "T2", "T3", "T4", "T5"]:
    t_dir = export_base / t
    pngs = list(t_dir.glob("*.png")) if t_dir.exists() else []
    txts = list(t_dir.glob("*.txt")) if t_dir.exists() else []
    total_export += len(pngs)
    print(f"  {t}: {len(pngs)} images, {len(txts)} captions")
print(f"  Total Export Images: {total_export}")
