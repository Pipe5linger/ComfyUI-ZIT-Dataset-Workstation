import urllib.request
import json

with urllib.request.urlopen("http://127.0.0.1:8885/api/tier_convergence?tier=T3") as resp:
    data = json.loads(resp.read().decode("utf-8"))

print(json.dumps(data, indent=2))
