with open('tools/curation/curation_studio_webui.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i, line in enumerate(lines):
    if 'TIER_SWEEP_MODES =' in line:
        for j in range(i, min(len(lines), i+15)):
            print(lines[j], end='')
        break
