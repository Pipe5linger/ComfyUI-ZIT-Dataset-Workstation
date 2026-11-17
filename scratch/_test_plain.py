import urllib.request, json
body = {
    "model": "deepseek-r1-abliterated:llama8b",
    "prompt": "List 10 different complete erotic outfits starting with 'wearing'. One per line. No thinking, no markdown.",
    "stream": False,
    "options": {"num_predict": 1000}
}
req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=45) as resp:
    res = json.loads(resp.read().decode("utf-8"))
    txt = res.get("response", "")
    if "</think>" in txt:
        txt = txt.split("</think>")[-1].strip()
    print("OUTPUT LINES:\n", txt)
