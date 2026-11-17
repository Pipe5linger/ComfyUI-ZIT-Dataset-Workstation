with open('tools/curation/curation_studio_webui.py', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'tier_convergence' in line:
            print(f"{i+1}: {line.strip()}")
