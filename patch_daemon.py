import re
import os

path = r'D:\AI\Projects\ComfyUI-Vespera-OSS\audit_daemon.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Update the daemon to look for any image prefix instead of just the Phase 1 sweep prefix
content = content.replace('prefix: str = "Ves_V4_Dynamic_Sweep_Renders"', 'prefix: str = "Vespera_Phase2"')
content = content.replace('DEFAULT_OUTPUT_DIR.glob("Ves_V4_Dynamic_Sweep_Renders_*.png")', 'DEFAULT_OUTPUT_DIR.glob("*.png")')

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

# Restart the daemon
os.system("taskkill /F /IM python.exe /FI \"WINDOWTITLE eq audit_daemon*\"")
