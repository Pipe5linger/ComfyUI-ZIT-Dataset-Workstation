from pathlib import Path
import json

path = Path("data/comfy_api_prompt_template.json")
if path.exists():
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    print("Template exists, nodes count:", len(data))
    for k, v in data.items():
        if "matrix" in v.get("class_type", "").lower() or "compiler" in v.get("class_type", "").lower():
            print(k, v.get("class_type"), v.get("inputs"))
else:
    print("Template does not exist")
