import urllib.request, json
body = {
    "model": "deepseek-r1-abliterated:llama8b",
    "prompt": "List 2 outfits in a json array",
    "format": "json",
    "stream": False
}
req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        print("Response:", resp.read().decode("utf-8")[:300])
except Exception as e:
    print("Err with format=json:", e)
