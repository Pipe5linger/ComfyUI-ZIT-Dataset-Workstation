import sqlite3
import json

conn = sqlite3.connect("data/curation_manifest.db")
cur = conn.cursor()
cur.execute("SELECT payload_json FROM curation_bridge_requests WHERE id = 38")
row = cur.fetchone()
if row:
    data = json.loads(row[0])
    for item in data.get("all_items", []):
        if item.get("filename") == "T3_S12_R408.png":
            print("FOUND T3_S12_R408.png in bridge request 38:")
            print(json.dumps(item, indent=2))
conn.close()
