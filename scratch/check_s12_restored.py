from pathlib import Path
import json

WORKSPACE_DIR = Path("D:/AI/Projects/ComfyUI/output/ZIT_Phase1_Workspace")
for f in sorted(WORKSPACE_DIR.glob("*S12*"), key=lambda x: x.stat().st_mtime, reverse=True):
    print(f.name, f.stat().st_size)
