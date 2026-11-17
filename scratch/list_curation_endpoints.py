import re

with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    text = f.read()

endpoints = re.findall(r'@app\.(get|post)\([\'"]([^\'"]+)', text)
for method, route in endpoints:
    print(f"{method.upper():5} {route}")
