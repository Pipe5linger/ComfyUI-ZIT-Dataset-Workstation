with open('tools/curation/curation_studio_webui.py', 'r', encoding='utf-8') as f:
    text = f.read()
import re
for m in re.finditer(r'def\s+([a-zA-Z0-9_]*synth[a-zA-Z0-9_]*)', text, re.I):
    print(m.group(0))
