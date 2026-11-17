with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("unlink")
while idx != -1:
    print("="*60)
    print(text[max(0, idx-300):min(len(text), idx+300)])
    idx = text.find("unlink", idx + 200)
