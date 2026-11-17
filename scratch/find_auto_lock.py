with open("tools/curation/curation_studio_webui.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if "auto_lock_val =" in l:
        print(f"Line {i+1}: {l}")
        for j in range(max(0, i-5), min(len(lines), i+15)):
            print(f"{j+1}: {lines[j]}", end="")
