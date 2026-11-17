with open('tools/curation/curation_studio_webui.py', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'lora' in line.lower() or 'meta' in line.lower() or 'card' in line.lower() or 'dir' in line.lower():
            if '=' in line and len(line.strip()) < 100:
                print(f"{i+1}: {line.strip()}")
