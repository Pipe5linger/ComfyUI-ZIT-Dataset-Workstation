import json

with open("D:/AI/Projects/ComfyUI/user/default/workflows/Vespera_v2_Phase1_HyperStudio.json", "r", encoding="utf-8") as f:
    wf = json.load(f)

print("Nodes count:", len(wf.get("nodes", [])))
for node in wf.get("nodes", []):
    t = node.get("type", "")
    title = node.get("title", "")
    if any(k in t.lower() or k in title.lower() for k in ["detailer", "face", "compiler", "sampler", "save"]):
        print(f"Node {node.get('id')}: {t} | Title: {title} | Mode: {node.get('mode')}")
