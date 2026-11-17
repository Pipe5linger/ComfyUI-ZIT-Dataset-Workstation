import json

with open("D:/AI/Projects/ComfyUI/user/default/workflows/ZIT_Phase1_Master.json", "r", encoding="utf-8") as f:
    wf = json.load(f)

print("Workflow nodes count:", len(wf.get("nodes", [])))
for node in wf.get("nodes", []):
    ctype = node.get("type")
    if "detailer" in ctype.lower() or "face" in ctype.lower():
        print(f"Node {node.get('id')}: {ctype}, mode={node.get('mode')}")
