with open('tools/curation/curation_studio_webui.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i, line in enumerate(lines):
    if 'def synthesize_recipe' in line:
        for j in range(i, min(len(lines), i+80)):
            print(f"{j+1}: {lines[j]}", end='')
        break
