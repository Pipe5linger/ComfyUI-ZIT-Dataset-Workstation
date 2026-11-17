import urllib.request
import json

with urllib.request.urlopen("http://127.0.0.1:8885/api/renders") as resp:
    data = json.loads(resp.read().decode("utf-8"))

renders = data.get("renders", [])
for r in renders:
    print(r.get("filename"), r.get("slot_id"))
