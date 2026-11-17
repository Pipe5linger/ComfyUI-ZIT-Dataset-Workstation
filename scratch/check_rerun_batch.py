with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("def rerun_batch")
if idx != -1:
    print(text[idx-100:idx+800])
