with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("INSERT OR REPLACE INTO golden_champions")
if idx != -1:
    print(text[max(0, idx-1200):idx+600])
