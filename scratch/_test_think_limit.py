import urllib.request, json
body = {
    "model": "deepseek-r1-abliterated:llama8b",
    "prompt": "Describe a carnal kneeling bondage arch pose. Be explicit. Output the final sentence directly.",
    "stream": False,
    "options": {"num_predict": 1200}
}
req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=45) as resp:
    res = json.loads(resp.read().decode("utf-8"))
    txt = res.get("response", "")
    print("HAS THINK:", "<think>" in txt, "HAS ENDTHINK:", "</think>" in txt)
    print("TOTAL LEN:", len(txt))
    if "</think>" in txt:
        print("AFTER THINK:\n", txt.split("</think>")[-1][:300])
