import urllib.request, json
body = {
    "model": "deepseek-r1-abliterated:llama8b",
    "prompt": "Write a provocative, carnal physical pose description for Slot #5: Standing Wall Arch Restraint. Standing pinned against a dark stone wall, one leg hooked high, hips cocked, hands gripped high above head. Describe physical posture, spine arch, and leg placement. 1 descriptive sentence.",
    "stream": False,
    "options": {"temperature": 0.9, "num_predict": 1200}
}
req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=45) as resp:
    res = json.loads(resp.read().decode("utf-8"))
    txt = res.get("response", "")
    if "</think>" in txt:
        txt = txt.split("</think>")[-1].strip()
    print("Slot 5 fix:\n", txt)
