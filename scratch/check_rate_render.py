with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("def rate_render")
if idx != -1:
    print(text[idx:idx+1800])
