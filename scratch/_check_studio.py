import urllib.request
import json
try:
    with urllib.request.urlopen('http://127.0.0.1:8885/api/status', timeout=3) as resp:
        print("Curation Studio status:", resp.read().decode('utf-8')[:200])
except Exception as e:
    print("Status error:", e)
