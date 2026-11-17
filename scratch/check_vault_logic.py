with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("golden_champions")
while idx != -1:
    print("="*60)
    print(text[max(0, idx-200):min(len(text), idx+600)])
    idx = text.find("golden_champions", idx + 400)
