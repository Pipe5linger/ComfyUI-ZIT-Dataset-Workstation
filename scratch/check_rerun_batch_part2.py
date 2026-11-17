with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("def rerun_batch")
if idx != -1:
    print(text[idx+700:idx+1700])
