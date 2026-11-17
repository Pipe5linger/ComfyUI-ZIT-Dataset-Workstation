import urllib.request
import json

# 1. Interrupt running Comfy execution and clear queue
try:
    req_int = urllib.request.Request('http://127.0.0.1:8188/interrupt', data=b'', headers={'User-Agent': 'Vespera'})
    urllib.request.urlopen(req_int, timeout=3)
    print("Comfy execution interrupted.")
except Exception as e:
    print("Interrupt err:", e)

try:
    req_clr = urllib.request.Request('http://127.0.0.1:8188/queue', data=json.dumps({'clear': True}).encode('utf-8'), headers={'Content-Type': 'application/json'})
    urllib.request.urlopen(req_clr, timeout=3)
    print("Comfy queue cleared.")
except Exception as e:
    print("Queue clear err:", e)

# 2. Clear Curation Studio workspace
try:
    req_cw = urllib.request.Request('http://127.0.0.1:8885/api/clear_workspace', data=json.dumps({'force': True}).encode('utf-8'), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req_cw, timeout=5) as r:
        print("Workspace cleared:", r.read().decode('utf-8'))
except Exception as e:
    print("Workspace clear err:", e)

# 3. Fire targeted 3-take shoot for Slot 0 (T1_S01)
try:
    req_batch = urllib.request.Request(
        'http://127.0.0.1:8885/api/rerun_batch',
        data=json.dumps({
            'batch_count': 3,
            'active_tier': 'T1',
            'targeted_slots': [0],
            'force_clear': True
        }).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req_batch, timeout=10) as r:
        print("Rerun batch response:", r.read().decode('utf-8'))
except Exception as e:
    print("Batch err:", e)
