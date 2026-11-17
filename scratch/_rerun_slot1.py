import urllib.request
import json

req_batch = urllib.request.Request(
    'http://127.0.0.1:8885/api/rerun_batch',
    data=json.dumps({
        'batch_count': 3,
        'active_tier': 'T1',
        'targeted_slots': [0],
        'force_clear': False
    }).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req_batch, timeout=10) as r:
    print("Rerun batch response:", r.read().decode('utf-8'))
