with open('tools/curation/curation_studio_webui.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(1130, 1145):
    print(f"{i+1}: {lines[i]}", end='')
