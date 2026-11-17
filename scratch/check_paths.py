with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    text = f.read()

for line in text.splitlines():
    if "API_PROMPT_TEMPLATE_PATH" in line or "COMFY_URL" in line or "RECIPE_PATH" in line:
        print(line)
