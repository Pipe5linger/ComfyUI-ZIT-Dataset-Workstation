import os
p = r"data\vespera_turnaround_reference.png"
print(f"vespera_turnaround_reference.png exists: {os.path.exists(p)}")
if os.path.exists(p):
    print(f"Size: {os.path.getsize(p)} bytes")

with open('tools/curation/vision_synthesis.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(240, 280):
    if i < len(lines):
        print(f"{i+1}: {lines[i]}", end='')
