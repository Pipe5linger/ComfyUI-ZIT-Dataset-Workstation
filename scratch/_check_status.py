import urllib.request
import json
import glob
import os

try:
    with urllib.request.urlopen('http://127.0.0.1:8188/queue', timeout=3) as resp:
        q = json.loads(resp.read().decode('utf-8'))
        print("Comfy Queue running:", len(q.get('queue_running', [])))
        print("Comfy Queue pending:", len(q.get('queue_pending', [])))
except Exception as e:
    print("Comfy Err:", e)

ws = r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace"
metas = glob.glob(os.path.join(ws, "*.meta.json"))
print(f"Meta count in workspace: {len(metas)}")
for m in sorted(metas)[:5]:
    with open(m, 'r') as f:
        d = json.load(f)
        fn = d.get('filename')
        stack = [(l.get('name', '').replace('.safetensors', '').replace('Body-', '').replace('Skin-', '').replace('Details-', ''), l.get('strength_model')) for l in d.get('active_lora_stack', [])]
        print(f"  {fn}: {stack}")
