import os
import re

ws_dir = r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace"
files = [f for f in os.listdir(ws_dir) if f.startswith("T1_") and f.endswith(".png")]

recent = []
for f in files:
    m = re.search(r"R(\d+)\.png", f)
    if m and int(m.group(1)) >= 240:
        recent.append((int(m.group(1)), f))

recent.sort()
print(f"Total renders with R >= 240 in workspace: {len(recent)}")
for r, fn in recent:
    print(f"  Seed/Round {r}: {fn}")

# Check all files in workspace
print(f"\nTotal files in workspace: {len(files)}")
print("Sample files:", files[:10])
