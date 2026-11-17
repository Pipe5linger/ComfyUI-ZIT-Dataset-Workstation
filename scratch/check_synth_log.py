import urllib.request
import json

with urllib.request.urlopen("http://127.0.0.1:8885/api/synthesis_log") as resp:
    data = json.loads(resp.read().decode("utf-8"))

for line in data.get("logs", [])[-30:]:
    print(line)
