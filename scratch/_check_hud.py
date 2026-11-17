import urllib.request
import json
with urllib.request.urlopen('http://127.0.0.1:8885/api/hud', timeout=3) as resp:
    print(resp.read().decode('utf-8'))
