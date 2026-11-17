import urllib.request
import json

with urllib.request.urlopen("http://127.0.0.1:8885/api/renders") as resp:
    data = json.loads(resp.read().decode("utf-8"))

for r in data.get("renders", []):
    print(f"Slot {r.get('slot_id')} | {r.get('filename')} | Tier: [{r.get('rpg_tier')}] | Locked: {r.get('is_locked')} | Note: {r.get('director_note')}")
