with open('realism_ranker_webui.py', 'r', encoding='utf-8') as f:
    for line in f:
        if 'OUTPUT' in line or 'dir' in line.lower() or 'path' in line.lower():
            if '=' in line:
                print(line.strip())
