import urllib.request
import json

# 1. Clear workspace
req_clear = urllib.request.Request(
    'http://127.0.0.1:8885/api/clear_workspace',
    data=json.dumps({'force': True}).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req_clear, timeout=10) as r:
    print("Clear workspace:", r.read().decode('utf-8'))

# 2. Trigger fresh batch
req_batch = urllib.request.Request(
    'http://127.0.0.1:8885/api/rerun_batch',
    data=json.dumps({'batch_count': 15, 'active_tier': 'T1', 'force_clear': True}).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req_batch, timeout=30) as r:
    print("Rerun batch:", r.read().decode('utf-8'))
