with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("CREATE TABLE IF NOT EXISTS slot_locks")
if idx != -1:
    print(text[idx:idx+1200])
