with open('tools/curation/curation_studio_webui.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(2135, 2180):
    if i < len(lines):
        print(f"{i+1}: {lines[i]}", end='')
