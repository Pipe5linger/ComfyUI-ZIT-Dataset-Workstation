with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    text = f.read()

for line in text.splitlines()[:100]:
    if "DIR" in line or "PATH" in line:
        print(line)
