import urllib.request
import json

with open("scratch/r408_exact_graph.json", "r", encoding="utf-8") as f:
    graph = json.load(f)

payload = {"prompt": graph}
req = urllib.request.Request(
    "http://127.0.0.1:8188/prompt",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST"
)
with urllib.request.urlopen(req) as resp:
    print("Re-queued exact R408 graph:", resp.read().decode("utf-8"))
