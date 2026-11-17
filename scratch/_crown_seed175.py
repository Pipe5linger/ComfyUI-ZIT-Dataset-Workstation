import urllib.request
import json

req_crown = urllib.request.Request(
    'http://127.0.0.1:8885/api/crown_slot',
    data=json.dumps({
        'filename': 'T1_S01_R176.png',
        'slot_id': 0
    }).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req_crown, timeout=5) as r:
    print("Crown response:", r.read().decode('utf-8'))
