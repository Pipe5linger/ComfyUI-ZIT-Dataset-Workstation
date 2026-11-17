with open('tools/curation/curation_studio_webui.py', 'r', encoding='utf-8') as f:
    for line in f:
        if '@app.' in line:
            print(line.strip())
