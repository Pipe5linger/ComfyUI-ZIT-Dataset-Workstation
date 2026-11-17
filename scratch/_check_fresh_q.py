import urllib.request
import json
with urllib.request.urlopen('http://127.0.0.1:8188/queue', timeout=3) as resp:
    q = json.loads(resp.read().decode('utf-8'))
    print("Comfy running:", len(q.get('queue_running', [])))
    print("Comfy pending:", len(q.get('queue_pending', [])))
