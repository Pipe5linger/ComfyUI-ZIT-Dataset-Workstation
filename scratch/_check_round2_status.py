import urllib.request
import json
import glob
import os

try:
    with urllib.request.urlopen('http://127.0.0.1:8188/queue', timeout=3) as resp:
        q = json.loads(resp.read().decode('utf-8'))
        print("Queue running:", len(q.get('queue_running', [])))
        print("Queue pending:", len(q.get('queue_pending', [])))
except Exception as e:
    print("Comfy Err:", e)

ws = r"D:\AI\Projects\ComfyUI\output\ZIT_Phase1_Workspace"
metas = glob.glob(os.path.join(ws, "T1_S01_R17*.meta.json"))
print(f"R17* files: {len(metas)}")
for m in sorted(metas):
    with open(m, 'r') as f:
        d = json.load(f)
        fn = d.get('filename')
        pore = d.get('dermal_pore_score')
        status = d.get('culling_status')
        seed = d.get('seed')
        age = d.get('active_lora_stack', [{}])[1].get('strength_model') if len(d.get('active_lora_stack', [])) > 1 else 'N/A'
        print(f"  {fn} (Seed {seed}): Age={age}, Pore={pore}, Status={status}")
