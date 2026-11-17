import urllib.request
import json

with urllib.request.urlopen("http://127.0.0.1:8885/api/renders") as resp:
    data = json.loads(resp.read().decode("utf-8"))

print("Type:", type(data))
if isinstance(data, dict):
    print("Keys:", data.keys())
    renders = data.get("renders", [])
    print("Renders count:", len(renders))
    for r in renders[-4:]:
        print(f"File: {r.get('filename')}, Slot: {r.get('slot_id')}, Set: {r.get('set_id')}, Score: {r.get('dermal_pore_score')}")
