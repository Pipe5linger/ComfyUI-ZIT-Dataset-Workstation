from pathlib import Path

p = Path("tools/curation/curation_studio_webui.py")
lines = p.read_text(encoding="utf-8").splitlines()

# Lines 41 to 49 are the stray lines
cleaned = lines[:43] + lines[49:]
p.write_text("\n".join(cleaned), encoding="utf-8")
print("Cleaned up lines 43-49!")
