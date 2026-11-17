with open('tools/curation/curation_studio_webui.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i, line in enumerate(lines):
    if 'def clear_workspace' in line or 'def rerun_batch' in line:
        for j in range(max(0, i-2), min(len(lines), i+30)):
            print(f"{j+1}: {lines[j]}", end='')
        print('\n' + '='*40 + '\n')
