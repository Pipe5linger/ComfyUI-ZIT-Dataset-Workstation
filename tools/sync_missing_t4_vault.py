import shutil
from pathlib import Path

src_t4 = Path(r"D:\AI\Projects\ai-toolkit\datasets\vespera_v2_phase1\T4")
dst_t4 = Path(r"D:\AI\Projects\ComfyUI-ZIT-Dataset-Workstation\Golden_Vault_Archive\T4")

for fn in ["T4_Slot41_s160994787997566.png", "T4_Slot42_s160994787997573.png"]:
    sp = src_t4 / fn
    dp = dst_t4 / fn
    if sp.exists():
        shutil.copy2(sp, dp)
        print(f"Copied {fn} to Golden_Vault_Archive/T4")
    else:
        print(f"Not found: {sp}")
