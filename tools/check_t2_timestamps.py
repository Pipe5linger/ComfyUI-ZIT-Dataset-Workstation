import os
import glob
import time

ws_dir = r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace"
t2_files = glob.glob(os.path.join(ws_dir, "T2_*.png"))
print(f"Total T2 files in workspace: {len(t2_files)}")

# Sort by modification time
t2_files.sort(key=os.path.getmtime, reverse=True)
for f in t2_files[:15]:
    mtime = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getmtime(f)))
    print(f"  {os.path.basename(f)} | Modified: {mtime} | Size: {os.path.getsize(f)} bytes")
