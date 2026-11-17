import shutil
import os

src_dir = r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace"
vault_dir = os.path.join(src_dir, "Golden_Vault_Archive", "T1")
export_dir = r"D:\AI\Projects\ai-toolkit\datasets\vespera_v2_phase1\T1"

os.makedirs(vault_dir, exist_ok=True)
os.makedirs(export_dir, exist_ok=True)

stem = "T1_S01_R176"
for ext in [".png", ".meta.json", ".txt"]:
    f = stem + ext
    src = os.path.join(src_dir, f)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(vault_dir, f))
        shutil.copy2(src, os.path.join(export_dir, f))
        print(f"Copied {f} to Golden Vault and ai-toolkit dataset.")
