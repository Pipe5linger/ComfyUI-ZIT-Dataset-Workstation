import urllib.request
import json

url = "http://127.0.0.1:8885/api/rerun_batch"
payload = {
    "batch_count": 24,
    "active_tier": "T1",
    "targeted_slots": [9, 0, 3, 4, 7, 12],
    "force_clear": False
}

req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        print("Success:", data)
except Exception as e:
    print("Error:", e)
