import urllib.request
import json

data = json.loads(urllib.request.urlopen("http://127.0.0.1:8188/queue").read())
print("Running count:", len(data.get("queue_running", [])))
print("Pending count:", len(data.get("queue_pending", [])))

# Let's inspect the first running item prompt id
if data.get("queue_running"):
    item = data["queue_running"][0]
    print("Running ID:", item[1])
