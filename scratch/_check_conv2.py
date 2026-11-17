with open('tools/curation/curation_studio_webui.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i, line in enumerate(lines):
    if 'def tier_convergence' in line:
        for j in range(i, min(len(lines), i+40)):
            print(f"{j+1}: {lines[j]}", end='')
        break
