import sqlite3
import urllib.request
import json

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()
cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='golden_champions'")
print("golden_champions SQL:", cur.fetchone()[0])
conn.close()

with urllib.request.urlopen("http://127.0.0.1:8188/queue") as resp:
    q = json.loads(resp.read().decode("utf-8"))
    print("Queue running:", len(q.get("queue_running", [])), "pending:", len(q.get("queue_pending", [])))
